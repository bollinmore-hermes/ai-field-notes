"""Owned INT4 teaching laboratory; not an ONNX/OpenVINO quantizer or NPU benchmark.
Python 3.9+, standard library. NumPy, when already installed, is an independent
matrix oracle only. No model downloads, network calls, installs or settings changes.
"""
from pathlib import Path
import json
import math
import struct
import sys
import unittest

ROOT = Path(__file__).resolve().parent


def f32(value):
    return struct.unpack('<f', struct.pack('<f', value))[0]


def finite_values(values):
    values = list(values)
    if not values or not all(math.isfinite(v) for v in values):
        raise ValueError('nonempty finite values required')
    return values


def positive_scale(scale):
    if not math.isfinite(scale) or scale <= 0:
        raise ValueError('finite positive scale required')


def quantize(values, scale, zero_point=0, qmin=-8, qmax=7):
    values = finite_values(values)
    positive_scale(scale)
    if not isinstance(zero_point, int) or not qmin <= zero_point <= qmax:
        raise ValueError('invalid zero point')
    return [max(qmin, min(qmax, int(round(v/scale)) + zero_point)) for v in values]


def dequantize(codes, scale, zero_point=0):
    positive_scale(scale)
    return [(q-zero_point)*scale for q in codes]


def symmetric_demo(values):
    """This lab explicitly uses [-7,7], leaving -8 unused; not every tool does."""
    values = finite_values(values)
    maximum = max(abs(v) for v in values)
    scale = maximum/7 if maximum else 1.0
    codes = quantize(values, scale, qmin=-7, qmax=7)
    return {'scale':scale, 'zero_point':0, 'codes':codes, 'restored':dequantize(codes,scale)}


def asymmetric_demo(values):
    values = finite_values(values)
    low, high = min(0.0,min(values)), max(0.0,max(values))
    scale = (high-low)/15 if high != low else 1.0
    zp = max(0,min(15,int(round(-low/scale))))
    codes = quantize(values,scale,zp,0,15)
    return {'scale':scale,'zero_point':zp,'codes':codes,'restored':dequantize(codes,scale,zp)}


def grouped_demo(values, group_size):
    values = finite_values(values)
    if not isinstance(group_size,int) or group_size <= 0:
        raise ValueError('positive integer group size required')
    results = [symmetric_demo(values[i:i+group_size]) for i in range(0,len(values),group_size)]
    return {'restored':[v for r in results for v in r['restored']], 'scales':[r['scale'] for r in results]}


def mse(a,b):
    if len(a)!=len(b) or not a:
        raise ValueError('equal nonempty vectors required')
    return sum((x-y)**2 for x,y in zip(a,b))/len(a)


def pack_u4(codes):
    values = list(codes)
    if not all(isinstance(q,int) and not isinstance(q,bool) and 0<=q<=15 for q in values):
        raise ValueError('integer nibbles required')
    raw = bytearray((len(values)+1)//2)
    for i,q in enumerate(values):
        raw[i//2] |= q << (4*(i%2))
    return bytes(raw)


def unpack_u4(raw,count):
    if not isinstance(count,int) or count<0 or len(raw)!=(count+1)//2:
        raise ValueError('logical count and byte length mismatch')
    return [(raw[i//2] >> (4*(i%2))) & 15 for i in range(count)]


def pack_signed(codes):
    values=list(codes)
    if not all(isinstance(q,int) and not isinstance(q,bool) and -8<=q<=7 for q in values):
        raise ValueError('signed INT4 codes required')
    return pack_u4([q&15 for q in values])


def unpack_signed(raw,count):
    return [q if q<8 else q-16 for q in unpack_u4(raw,count)]


def pack_biased(codes):
    values=list(codes)
    if not all(isinstance(q,int) and not isinstance(q,bool) and -8<=q<=7 for q in values):
        raise ValueError('signed logical codes required')
    return pack_u4([q+8 for q in values])


def unpack_biased(raw,count):
    return [q-8 for q in unpack_u4(raw,count)]


def matmulnbits_teaching_layout(logical_codes,k,n,block_size):
    """Owned repacking demonstration of documented N-major K blocks, zero=8.
    Returns quantized codes only; not a serialized model or runtime operator.
    """
    if k<=0 or n<=0 or len(logical_codes)!=k*n or block_size<16 or block_size&(block_size-1):
        raise ValueError('shape/block mismatch')
    # Validate codes independently of the input representation.
    pack_signed(logical_codes)
    blocks=(k+block_size-1)//block_size
    n_major=[]
    for col in range(n):
        for block in range(blocks):
            for j in range(block_size):
                row=block*block_size+j
                n_major.append(logical_codes[row*n+col] if row<k else 0)
    return pack_biased(n_major)


def unpack_teaching_layout(raw,k,n,block_size):
    blocks=(k+block_size-1)//block_size
    codes=unpack_biased(raw,n*blocks*block_size)
    return [codes[col*blocks*block_size+row] for row in range(k) for col in range(n)]


def storage_model(count,group_size,scale_bytes=4):
    if min(count,group_size,scale_bytes)<=0:
        raise ValueError('positive storage dimensions required')
    packed=(count+1)//2
    scales=((count+group_size-1)//group_size)*scale_bytes
    return {'weights':count,'group_size':group_size,'packed_weight_bytes':packed,
            'scale_bytes':scales,'total_weight_and_scale_bytes':packed+scales,
            'fp16_weight_bytes':2*count,'fp16_to_packed_ratio':2*count/(packed+scales),
            'excludes':'zero-point tensors, graph metadata, alignment, activations, KV cache and runtime buffers'}


def gpu_fixtures():
    result=[]
    for seed,group in [(0,16),(1,16),(2,32)]:
        m,k,n=4,32,8
        a=[f32(((i*3+seed)%19-9)/8) for i in range(m*k)]
        q=[((row*3+col*5+seed)%16)-8 for row in range(k) for col in range(n)]
        scales=[f32((g+1)*(col+1)*(0.015625 if seed==0 else 0.03))
                for g in range((k+group-1)//group) for col in range(n)]
        raw=pack_signed(q)
        words=[int.from_bytes(raw[i:i+4].ljust(4,b'\0'),'little') for i in range(0,len(raw),4)]
        expected=[]
        for row in range(m):
            for col in range(n):
                expected.append(sum(a[row*k+kk]*q[kk*n+col]*scales[(kk//group)*n+col] for kk in range(k)))
        result.append({'seed':seed,'m':m,'k':k,'n':n,'group':group,'a':a,
                       'packedWords':words,'scales':scales,'expected':expected,
                       'packedWeightBytes':len(raw),'scaleBytes':len(scales)*4,
                       'layout':'Custom row-major KxN signed nibbles, not native MatMulNBits B layout'})
    return result


class QuantizationTests(unittest.TestCase):
    def test_ties_to_even_and_saturation(self):
        self.assertEqual(quantize([0.5,1.5,2.5,-0.5,-1.5,100,-100],1),[0,2,2,0,-2,7,-8])
    def test_zero_is_exact(self):
        for zp,qmin,qmax in [(0,-8,7),(8,0,15)]:
            self.assertEqual(dequantize(quantize([0],0.25,zp,qmin,qmax),0.25,zp),[0])
    def test_zero_tensor(self):
        self.assertEqual(symmetric_demo([0]*8)['restored'],[0]*8)
    def test_nonfinite_and_invalid_scale(self):
        for value in (float('nan'),float('inf')):
            with self.assertRaises(ValueError):symmetric_demo([value])
        for scale in (0,-1,float('nan')):
            with self.assertRaises(ValueError):quantize([1],scale)
    def test_one_sided_fixture_favors_asymmetric(self):
        x=[i/10 for i in range(16)]
        self.assertLess(mse(x,asymmetric_demo(x)['restored']),mse(x,symmetric_demo(x)['restored']))
    def test_grouped_outlier_fixture(self):
        x=[((i%9)-4)/100 for i in range(63)]+[8.0]
        self.assertLess(mse(x,grouped_demo(x,16)['restored']),mse(x,grouped_demo(x,64)['restored']))
    def test_invalid_groups(self):
        for size in (0,-1):
            with self.assertRaises(ValueError):grouped_demo([1],size)


class PackingTests(unittest.TestCase):
    def test_all_sixteen_signed_codes(self):
        x=list(range(-8,8));self.assertEqual(unpack_signed(pack_signed(x),len(x)),x)
    def test_first_value_uses_low_nibble(self):
        self.assertEqual(pack_signed([-1,1]),bytes([0x1f]))
    def test_biased_and_twos_are_different_but_equivalent_when_correctly_decoded(self):
        x=[-1,1]
        self.assertEqual(pack_biased(x),bytes([0x97]))
        self.assertEqual(unpack_biased(pack_biased(x),2),x)
        self.assertNotEqual(unpack_biased(pack_signed(x),2),x)
    def test_wrong_decoder_has_large_error(self):
        self.assertEqual(unpack_biased(pack_signed([-1,1]),2),[7,-7])
    def test_odd_logical_count_ignores_unused_high_nibble(self):
        x=[-8,7,-1];raw=bytearray(pack_signed(x));raw[-1]|=0xf0
        self.assertEqual(unpack_signed(raw,3),x)
    def test_invalid_codes_and_count(self):
        for x in ([8],[-9],[1.5],[True]):
            with self.assertRaises(ValueError):pack_signed(x)
        with self.assertRaises(ValueError):unpack_signed(b'\x00',3)
    def test_native_layout_is_not_flat_row_major(self):
        x=[1,2,3,4,5,6];raw=matmulnbits_teaching_layout(x,3,2,16)
        self.assertEqual(unpack_teaching_layout(raw,3,2,16),x)
        self.assertNotEqual(raw[:3],pack_biased(x))
    def test_padding_can_outweigh_weight_reduction_for_tiny_shapes(self):
        raw=matmulnbits_teaching_layout([1,2,3,4,5,6],3,2,16)
        total=len(raw)+2*4
        self.assertEqual(total,24);self.assertGreater(total,6*2)
    def test_block_limits(self):
        for block in (0,8,24):
            with self.assertRaises(ValueError):matmulnbits_teaching_layout([1,2],1,2,block)


class StorageAndOracleTests(unittest.TestCase):
    def test_scale_metadata_changes_theoretical_fourfold_ratio(self):
        r=storage_model(1024,32)
        self.assertEqual(r['total_weight_and_scale_bytes'],640)
        self.assertEqual(r['fp16_to_packed_ratio'],3.2)
    def test_smaller_groups_need_more_metadata(self):
        self.assertGreater(storage_model(1024,16)['total_weight_and_scale_bytes'],storage_model(1024,128)['total_weight_and_scale_bytes'])
    def test_fixtures_have_distinct_data_and_complete_outputs(self):
        cases=gpu_fixtures();self.assertEqual(len(cases),3)
        self.assertEqual(len({tuple(c['a']) for c in cases}),3)
        self.assertTrue(all(len(c['expected'])==c['m']*c['n'] for c in cases))
    def test_optional_installed_numpy_oracle(self):
        try:import numpy as np
        except ImportError:self.skipTest('NumPy not installed; not installing it')
        for c in gpu_fixtures():
            q=unpack_signed(b''.join(w.to_bytes(4,'little') for w in c['packedWords']),c['k']*c['n'])
            w=np.asarray([[q[kk*c['n']+col]*c['scales'][(kk//c['group'])*c['n']+col]
                           for col in range(c['n'])] for kk in range(c['k'])],dtype=np.float64)
            got=np.asarray(c['a'],dtype=np.float64).reshape(c['m'],c['k'])@w
            self.assertTrue(np.allclose(got.reshape(-1),c['expected'],rtol=0,atol=1e-12))


if __name__=='__main__':
    targets=[ROOT/'numeric-results.json',ROOT/'gpu-fixtures.json']
    if any(p.exists() for p in targets):raise SystemExit('Refusing to overwrite an old receipt; run in a new directory')
    result=unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.loadTestsFromModule(sys.modules[__name__]))
    one_sided=[i/10 for i in range(16)];outlier=[((i%9)-4)/100 for i in range(63)]+[8.0]
    evidence={'tests':{'run':result.testsRun,'failures':len(result.failures),'errors':len(result.errors),'skipped':len(result.skipped),'passed':result.wasSuccessful()},
      'scope':'Synthetic arithmetic/layout and independent matrix oracle; not a model-quality, runtime-quantizer or NPU benchmark',
      'symmetric_demo_contract':'maxabs/7; codes [-7,7]; Python ties-to-even; not claimed identical to all vendors',
      'one_sided_fixture':{'symmetric_mse':mse(one_sided,symmetric_demo(one_sided)['restored']),'asymmetric_mse':mse(one_sided,asymmetric_demo(one_sided)['restored'])},
      'outlier_fixture':{'group64_mse':mse(outlier,grouped_demo(outlier,64)['restored']),'group16_mse':mse(outlier,grouped_demo(outlier,16)['restored'])},
      'packing':{'logical':[-1,1],'twos_complement_hex':pack_signed([-1,1]).hex(),'biased_unsigned_hex':pack_biased([-1,1]).hex(),'wrong_biased_decode_of_twos':unpack_biased(pack_signed([-1,1]),2)},
      'storage':storage_model(1024,32),
      'tiny_native_layout':{'k':3,'n':2,'block_size':16,'packed_weight_bytes':16,'fp32_scales_bytes':8,'total_weight_scale_bytes':24,'original_fp16_weights_bytes':12},
      'network_calls':0,'model_downloads':0,'npu_execution':False}
    targets[0].write_text(json.dumps(evidence,ensure_ascii=False,indent=2));targets[1].write_text(json.dumps(gpu_fixtures(),ensure_ascii=False,indent=2))
    print(json.dumps(evidence,ensure_ascii=False,indent=2))
    raise SystemExit(0 if result.wasSuccessful() else 1)
