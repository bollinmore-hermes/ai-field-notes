"""Small research probes; never a model benchmark or complete CMS verifier.
All CMS inputs are synthetic. MLX tests execute only the inspected upstream
conversion function with fake layers, not MLX or model tensors. The one TLS
probe is a verified public HTTPS handshake, not an application request.
"""
import ast
from collections import Counter
from datetime import datetime
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys
from types import SimpleNamespace
import unittest
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parent
RESULTS = {}
CT = bytes.fromhex('2a864886f70d010903')
MD = bytes.fromhex('2a864886f70d010904')
DATA = bytes.fromhex('2a864886f70d010701')
SPC = bytes.fromhex('2b060104018237020104')
PAYLOAD = b'SYNTHETIC CMS CONTENT; NOT A PE FILE'


def tlv(tag, body):
    n = len(body)
    size = bytes([n]) if n < 128 else bytes([0x80 | ((n.bit_length()+7)//8)]) + n.to_bytes((n.bit_length()+7)//8, 'big')
    return bytes([tag]) + size + body


def read_tlv(data, start=0):
    if start + 2 > len(data):
        raise ValueError('truncated header')
    tag, n = data[start], data[start + 1]
    pos = start + 2
    if n & 0x80:
        count = n & 0x7f
        if count == 0 or count > 3 or pos + count > len(data):
            raise ValueError('indefinite/oversized/truncated length')
        if data[pos] == 0:
            raise ValueError('non-minimal length')
        n = int.from_bytes(data[pos:pos+count], 'big')
        pos += count
        if n < 128:
            raise ValueError('non-minimal length')
    end = pos + n
    if end > len(data):
        raise ValueError('truncated body')
    return tag, data[pos:end], end


def members(body):
    pos, values = 0, []
    while pos < len(body):
        _, _, end = read_tlv(body, pos)
        values.append(body[pos:end])
        pos = end
    return values


def attribute(oid, values):
    return tlv(0x30, tlv(0x06, oid) + tlv(0x31, b''.join(sorted(values))))


def attrs(items, sort=True):
    return tlv(0xa0, b''.join(sorted(items) if sort else items))


def valid_items():
    return [attribute(CT, [tlv(0x06, SPC)]), attribute(MD, [tlv(0x04, sha256(PAYLOAD).digest())])]


def inspect_synthetic_attrs(encoded, content=PAYLOAD, content_type=SPC):
    """Restricted fixture validator, NOT an ASN.1/CMS/Authenticode implementation."""
    if encoded is None:
        if content_type != DATA:
            raise ValueError('signedAttrs required for non-data content')
        return content
    tag, body, end = read_tlv(encoded)
    if tag != 0xa0 or end != len(encoded):
        raise ValueError('wrong tag or trailing bytes')
    items = members(body)
    if items != sorted(items):
        raise ValueError('SET OF is not DER ordered')
    parsed = {}
    for item in items:
        tag, fields, end = read_tlv(item)
        if tag != 0x30 or end != len(item):
            raise ValueError('not Attribute SEQUENCE')
        tag, oid, at = read_tlv(fields)
        if tag != 0x06:
            raise ValueError('not an OID')
        tag, vals, end = read_tlv(fields, at)
        if tag != 0x31 or end != len(fields):
            raise ValueError('not one attribute value SET')
        parsed.setdefault(oid, []).append(members(vals))
    for oid in (CT, MD):
        if len(parsed.get(oid, [])) != 1 or len(parsed[oid][0]) != 1:
            raise ValueError('required attribute missing, duplicated, or multivalued')
    if parsed[CT][0][0] != tlv(0x06, content_type):
        raise ValueError('content-type does not bind the actual content type')
    if parsed[MD][0][0] != tlv(0x04, sha256(content).digest()):
        raise ValueError('message-digest mismatch')
    return b'\x31' + encoded[1:]


def load_inspected_conversion_function():
    p = ROOT / 'sources/M03.txt'
    source = p.read_text()
    tree = ast.parse(source)
    nodes: list[ast.stmt] = [n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == 'linear_to_lora_layers']
    if len(nodes) != 1:
        raise ValueError('expected exactly one inspected conversion function')
    # No imports or other upstream module bodies execute.
    namespace = {'nn': SimpleNamespace(Module=object), 'Dict': dict,
                 'tree_unflatten': lambda pairs: dict(pairs)}
    exec(compile(ast.Module(body=nodes, type_ignores=[]), '<isolated-inspected-MLX-function>', 'exec'), namespace)
    return namespace['linear_to_lora_layers'], sha256(p.read_bytes()).hexdigest()


def call_conversion(config):
    calls = []
    class Layer:
        def to_lora(self, **kw):
            calls.append(kw)
            return self
    class Block:
        def named_modules(self):
            return [('q_proj', Layer())]
        def update_modules(self, values):
            self.values = values
    model = SimpleNamespace(layers=[Block()], named_modules=lambda: [])
    fn, source_hash = load_inspected_conversion_function()
    fn(model, 1, {**config, 'keys': ['q_proj']})
    return calls, source_hash


class CMSFixtureTests(unittest.TestCase):
    def test_valid_fixture(self):
        wire = attrs(valid_items())
        signed = inspect_synthetic_attrs(wire)
        self.assertEqual(signed[0], 0x31)
        self.assertNotEqual(sha256(wire).digest(), sha256(signed).digest())
        RESULTS['cms_fixture'] = {'wire_tag': 'a0', 'signature_input_tag': '31',
            'different_digests': True, 'scope': 'DER/attribute mechanics only; no key/certificate/PE/platform validation'}

    def test_changed_content_rejected(self):
        with self.assertRaises(ValueError):
            inspect_synthetic_attrs(attrs(valid_items()), content=PAYLOAD+b'changed')

    def test_duplicate_message_digest_rejected(self):
        items = valid_items()
        with self.assertRaises(ValueError):
            inspect_synthetic_attrs(attrs(items + [items[1]]))

    def test_duplicate_content_type_rejected(self):
        items = valid_items()
        with self.assertRaises(ValueError):
            inspect_synthetic_attrs(attrs(items + [items[0]]))

    def test_multivalued_digest_rejected(self):
        items = [valid_items()[0], attribute(MD, [tlv(4, sha256(PAYLOAD).digest()), tlv(4, b'wrong')])]
        with self.assertRaises(ValueError):
            inspect_synthetic_attrs(attrs(items))

    def test_missing_required_attributes_rejected(self):
        for item in valid_items():
            with self.subTest(item=item.hex()):
                with self.assertRaises(ValueError):
                    inspect_synthetic_attrs(attrs([item]))

    def test_wrong_content_type_rejected(self):
        with self.assertRaises(ValueError):
            inspect_synthetic_attrs(attrs(valid_items()), content_type=DATA)

    def test_non_data_without_signed_attributes_rejected(self):
        with self.assertRaises(ValueError):
            inspect_synthetic_attrs(None)
        self.assertEqual(inspect_synthetic_attrs(None, content_type=DATA), PAYLOAD)

    def test_unsorted_der_rejected(self):
        with self.assertRaises(ValueError):
            inspect_synthetic_attrs(attrs(sorted(valid_items(), reverse=True), sort=False))

    def test_trailing_or_indefinite_length_rejected(self):
        for broken in (attrs(valid_items()) + b'X', b'\xa0\x80\x00\x00'):
            with self.subTest(value=broken.hex()):
                with self.assertRaises(ValueError):
                    inspect_synthetic_attrs(broken)


class MLXSourceBranchTests(unittest.TestCase):
    def test_scale_is_the_explicit_forwarded_parameter(self):
        calls, source_hash = call_conversion({'rank': 8, 'dropout': 0.05, 'alpha': 16, 'scale': 2.0})
        self.assertEqual(calls, [{'r': 8, 'scale': 2.0, 'dropout': 0.05}])
        RESULTS['mlx_source_branch'] = {'forwarded': calls, 'source_sha256': source_hash,
            'scope': 'Only inspected function plus fake layers; no MLX import, tensors, training, or benchmark'}

    def test_changing_only_alpha_does_not_change_forwarded_scale(self):
        a, _ = call_conversion({'rank': 8, 'dropout': 0.05, 'alpha': 16, 'scale': 2.0})
        b, _ = call_conversion({'rank': 8, 'dropout': 0.05, 'alpha': 1600, 'scale': 2.0})
        self.assertEqual(a, b)

    def test_alpha_without_scale_is_rejected(self):
        with self.assertRaisesRegex(KeyError, 'scale'):
            call_conversion({'rank': 8, 'dropout': 0.05, 'alpha': 16})


class DecisionAndAnalyticsTests(unittest.TestCase):
    def test_confidence_is_not_a_fixed_top_probability_across_option_counts(self):
        rows = [{'options': n, 'confidence': 0.5, 'top_probability': (0.5 * (n-1)+1)/n} for n in (2,3,10)]
        self.assertEqual(rows[0]['top_probability'], 0.75)
        self.assertAlmostEqual(rows[1]['top_probability'], 2/3)
        self.assertEqual(rows[2]['top_probability'], 0.55)
        RESULTS['choice_formula_only'] = {'rows': rows, 'jev_api_calls': 0, 'not_a_calibration_benchmark': True}

    def test_equal_conversion_rate_can_hide_wrong_people(self):
        paid = {f'u{i:03}' for i in range(1,11)}
        events = [f'u{i:03}' for i in range(1,9)] + ['u001','u002','u011','u012']
        observed = set(events)
        record = {'registered_people': 20, 'backend_paid': len(paid), 'analytics_raw_events': len(events),
                  'analytics_unique_people': len(observed), 'false_positive_people': len(observed-paid),
                  'missing_paid_people': len(paid-observed), 'backend_conversion': len(paid)/20,
                  'raw_event_conversion': len(events)/20, 'unique_person_conversion': len(observed)/20}
        self.assertEqual(record['backend_conversion'], record['unique_person_conversion'])
        self.assertNotEqual(paid, observed)
        self.assertEqual(record['false_positive_people'], 2)
        self.assertEqual(record['missing_paid_people'], 2)
        RESULTS['synthetic_funnel'] = {**record, 'not_a_PostHog_SDK_test': True}


class HybridLayoutTests(unittest.TestCase):
    def test_client_share_layout(self):
        mlkem = bytes([0x4b]) * 1184
        x25519 = bytes([0x58]) * 32
        wire = mlkem + x25519
        self.assertEqual(len(wire), 1216)
        self.assertEqual(wire[:1184], mlkem)
        self.assertEqual(wire[1184:], x25519)

    def test_server_share_layout(self):
        wire = bytes([0x43])*1088 + bytes([0x58])*32
        self.assertEqual(len(wire), 1120)

    def test_shared_secret_layout(self):
        secret = bytes([0x4b])*32 + bytes([0x58])*32
        self.assertEqual(len(secret), 64)
        RESULTS['hybrid_layout'] = {'client_bytes': 1216, 'server_bytes': 1120, 'secret_bytes': 64,
            'order': 'ML-KEM then X25519', 'synthetic_layout_only': True, 'not_KEM_cryptographic_vectors': True}


def live_tls_probe():
    openssl = Path('/opt/homebrew/opt/openssl@3/bin/openssl')
    if not openssl.is_file():
        return {'attempted': False, 'verified': False, 'reason': 'No suitable installed OpenSSL binary; nothing installed.'}
    command = [str(openssl), 's_client', '-connect', 'www.cloudflare.com:443', '-servername', 'www.cloudflare.com',
               '-groups', 'X25519MLKEM768', '-tls1_3', '-brief', '-verify_return_error', '-verify_hostname', 'www.cloudflare.com']
    stamp = datetime.now(ZoneInfo('Asia/Taipei')).isoformat()
    try:
        done = subprocess.run(command, input='', text=True, capture_output=True, timeout=18)
        output = done.stdout + done.stderr
        verified = done.returncode == 0 and 'X25519MLKEM768' in output and 'Verification: OK' in output and 'TLSv1.3' in output
        return {'attempted': True, 'command': command, 'at': stamp, 'exit_code': done.returncode,
                'verified': verified, 'output': output,
                'scope': 'One OpenSSL-to-public-server handshake. Not a Safari/Chrome/firmware or all-network test; not post-quantum certificate authentication.'}
    except subprocess.TimeoutExpired:
        return {'attempted': True, 'at': stamp, 'verified': False, 'reason': '18-second timeout; no retry or fallback claimed'}


if __name__ == '__main__':
    suite = unittest.defaultTestLoader.loadTestsFromModule(sys.modules[__name__])
    result = unittest.TextTestRunner(verbosity=2).run(suite)
    RESULTS['tests'] = {'run': result.testsRun, 'failures': len(result.failures), 'errors': len(result.errors),
                        'skipped': len(result.skipped), 'passed': result.wasSuccessful()}
    # A failed TLS attempt is an observation, not a synthetic unit-test pass.
    RESULTS['live_tls'] = live_tls_probe()
    RESULTS['no_model_training_or_hosted_model_inference'] = True
    target = ROOT / 'probe-results.json'
    if target.exists():
        raise SystemExit('Refusing to overwrite an earlier probe receipt; choose a new isolated run.')
    target.write_text(json.dumps(RESULTS, ensure_ascii=False, indent=2))
    print(json.dumps(RESULTS, ensure_ascii=False, indent=2))
    raise SystemExit(0 if result.wasSuccessful() else 1)
