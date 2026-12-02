"""Owned bounded probes. NOT Lean, Stripe integration, Authenticode or firmware tests.
Run: python3 probe_phase2.py. Private RSA fixture stays in private-fixtures/.
Only stdlib and the installed /usr/bin/openssl. No network or production writes.
"""
from pathlib import Path
import subprocess, json, hashlib, struct, sqlite3, hmac, time, os
from datetime import datetime, timezone
ROOT=Path(__file__).parent
OUT=ROOT/'probe-results'; OUT.mkdir(exist_ok=True)
PRIVATE=ROOT/'private-fixtures'; PRIVATE.mkdir(mode=0o700,exist_ok=True); PRIVATE.chmod(0o700)
commands=[]
def run(args):
 p=subprocess.run(['/usr/bin/openssl']+args,capture_output=True,text=True,timeout=30)
 commands.append({'args':args,'returncode':p.returncode,'stdout':p.stdout,'stderr':p.stderr})
 return p

def der(b,p=0):
 start=p; tag=b[p]; p+=1; n=b[p]; p+=1
 if n&128:
  k=n&127
  if not k or k>4: raise ValueError('not bounded DER length')
  n=int.from_bytes(b[p:p+k],'big'); p+=k
 end=p+n
 if end>len(b): raise ValueError('truncated')
 return {'tag':tag,'start':start,'value':p,'end':end,'raw':b[start:end],'body':b[p:end]}
def children(node):
 b=node['body']; out=[]; p=0
 while p<len(b):
  q=der(b,p); out.append(q); p=q['end']
 return out

def cms_probe():
 key=PRIVATE/'rsa-key.pem'; cert=OUT/'synthetic-cert.pem'
 if not key.exists():
  old=os.umask(0o077)
  try:
   p=run(['req','-x509','-newkey','rsa:2048','-nodes','-keyout',str(key),'-out',str(cert),'-days','2','-subj','/CN=synthetic-probe-not-trusted'])
   if p.returncode: raise RuntimeError('req failed; see commands')
  finally: os.umask(old)
 key.chmod(0o600)
 content=b'owned synthetic content\x00\xff\n'
 (OUT/'content.bin').write_bytes(content)
 p=run(['cms','-sign','-binary','-nodetach','-md','sha256','-in',str(OUT/'content.bin'),'-signer',str(cert),'-inkey',str(key),'-outform','DER','-out',str(OUT/'signed.der')])
 if p.returncode: raise RuntimeError('CMS signing failed')
 b=(OUT/'signed.der').read_bytes()
 sd=children(children(der(b))[1])[0]; fields=children(sd)
 enc=children(fields[2]); embedded=children(enc[1])[0]
 si=children(children(fields[-1])[0]); attrs=si[3]
 assert attrs['tag']==0xa0 and embedded['tag']==4
 md_attrs=[]
 for a in children(attrs):
  af=children(a)
  if af[0]['body']==bytes.fromhex('2a864886f70d010904'):
   md_attrs.append(children(af[1])[0]['body'])
 assert len(md_attrs)==1
 signed_input=bytes([0x31])+attrs['raw'][1:]
 (OUT/'attrs-set.der').write_bytes(signed_input)
 (OUT/'attrs-context.der').write_bytes(attrs['raw'])
 (OUT/'signature.bin').write_bytes(si[5]['body'])
 p=run(['x509','-in',str(cert),'-pubkey','-noout']); (OUT/'public.pem').write_text(p.stdout)
 good=run(['dgst','-sha256','-verify',str(OUT/'public.pem'),'-signature',str(OUT/'signature.bin'),str(OUT/'attrs-set.der')])
 bad=run(['dgst','-sha256','-verify',str(OUT/'public.pem'),'-signature',str(OUT/'signature.bin'),str(OUT/'attrs-context.der')])
 valid=run(['cms','-verify','-binary','-inform','DER','-in',str(OUT/'signed.der'),'-noverify','-out',str(OUT/'verified-content.bin')])
 untrusted=run(['cms','-verify','-binary','-inform','DER','-in',str(OUT/'signed.der'),'-out',str(OUT/'untrusted-content.bin')])
 mutated=bytearray(b); loc=b.find(content); assert loc>=0; mutated[loc]^=1
 (OUT/'mutated.der').write_bytes(mutated)
 tampered=run(['cms','-verify','-binary','-inform','DER','-in',str(OUT/'mutated.der'),'-noverify','-out',str(OUT/'tampered-output.bin')])
 assert good.returncode==0 and bad.returncode!=0 and valid.returncode==0 and untrusted.returncode!=0 and tampered.returncode!=0
 assert embedded['body']==content and md_attrs[0]==hashlib.sha256(content).digest()
 attrs_raw=[a['raw'] for a in children(attrs)]
 result={'kind':'generic_CMS_id_data_only','tool':run(['version']).stdout.strip(),'embedded_content_hex':content.hex(),'content_sha256':hashlib.sha256(content).hexdigest(),'messageDigest_hex':md_attrs[0].hex(),'wire_attrs_tag':'a0','signature_input_tag':'31','attrs_der_lexicographically_sorted':attrs_raw==sorted(attrs_raw),'signature_over_SET_pass':good.returncode==0,'signature_over_context_tag_rejected':bad.returncode!=0,'cms_noverify_pass':valid.returncode==0,'untrusted_self_signed_rejected':untrusted.returncode!=0,'content_mutation_rejected':tampered.returncode!=0,'digestAlgorithm_der':si[2]['raw'].hex(),'signatureAlgorithm_der':si[4]['raw'].hex(),'limitations':['not historical PKCS7 SpcIndirectDataContent','not WinVerifyTrust','not UEFI','self-signed certificate, no revocation/timestamp tests']}
 return result

def make_pe(plus):
 b=bytearray(1568); b[:2]=b'MZ'; struct.pack_into('<I',b,0x3c,128); b[128:132]=b'PE\0\0'
 optional_size=240 if plus else 224; o=152; dd=o+(112 if plus else 96); sec=dd+32
 struct.pack_into('<HHIIIHH',b,132,0x8664 if plus else 0x14c,2,0,0,0,optional_size,0x2022)
 struct.pack_into('<H',b,o,0x20b if plus else 0x10b); struct.pack_into('<I',b,o+60,512)
 struct.pack_into('<I',b,o+(108 if plus else 92),16); struct.pack_into('<II',b,sec,1552,16)
 for i,(off,ch) in enumerate([(1024,b'B'),(512,b'A')]):
  h=o+optional_size+40*i; b[h:h+8]=b'.probe'+bytes([48+i])+b'\0'; struct.pack_into('<II',b,h+16,512,off); b[off:off+512]=ch*512
 b[1536:1552]=b'OVERLAY-16-BYTES'; struct.pack_into('<IHH',b,1552,16,0x200,2); b[1560:1568]=b'NOT-PKCS'
 return b

def narrow_pe_hash(b):
 if b[:2]!=b'MZ' or len(b)<64: raise ValueError('DOS')
 p=struct.unpack_from('<I',b,60)[0]
 if p+24>len(b) or b[p:p+4]!=b'PE\0\0': raise ValueError('PE header')
 o=p+24; magic=struct.unpack_from('<H',b,o)[0]
 if magic not in (0x10b,0x20b): raise ValueError('magic')
 dd=o+(96 if magic==0x10b else 112); cs=o+64; ds=dd+32
 n=struct.unpack_from('<H',b,p+6)[0]; opts=struct.unpack_from('<H',b,p+20)[0]
 hdr=struct.unpack_from('<I',b,o+60)[0]; cert,size=struct.unpack_from('<II',b,ds)
 if ds+8>o+opts or o+opts+40*n>hdr or hdr>len(b): raise ValueError('headers')
 if cert%8 or cert+size!=len(b) or size<8 or size%8: raise ValueError('only aligned EOF cert supported')
 pos=cert
 while pos<cert+size:
  length,rev,typ=struct.unpack_from('<IHH',b,pos)
  if length<8 or pos+length>cert+size: raise ValueError('WIN_CERTIFICATE bounds')
  pos+=(length+7)&~7
 if pos!=cert+size: raise ValueError('cert alignment')
 sections=[]
 for i in range(n):
  sz,off=struct.unpack_from('<II',b,o+opts+40*i+16)
  if sz: sections.append((off,sz))
 sections.sort(); end=hdr; ranges=[(0,cs),(cs+4,ds),(ds+8,hdr)]
 for off,sz in sections:
  if off!=end or off+sz>cert: raise ValueError('strict contiguous non-overlap subset only')
  ranges.append((off,off+sz)); end=off+sz
 ranges.append((end,cert)); data=b''.join(bytes(b[a:z]) for a,z in ranges)
 return hashlib.sha256(data).hexdigest(),ranges,{'optional_header':o,'checksum':cs,'security_directory':ds,'certificate':cert}

def pe_probe():
 results=[]
 for plus in (False,True):
  b=make_pe(plus); digest,ranges,offsets=narrow_pe_hash(b); cases={}
  for label,offset,expect_same in [('checksum',offsets['checksum'],True),('certificate_payload',1560,True),('section',512,False),('overlay',1536,False)]:
   c=bytearray(b); c[offset]^=1; d,_,_=narrow_pe_hash(c); same=d==digest
   assert same==expect_same; cases[label]={'digest_unchanged':same,'whole_file_changed':hashlib.sha256(c).digest()!=hashlib.sha256(b).digest()}
  malformed=bytearray(b); struct.pack_into('<I',malformed,1552,7)
  try: narrow_pe_hash(malformed); raise AssertionError('malformed accepted')
  except ValueError as e: cases['short_certificate_rejected']=str(e)
  malformed=bytearray(b); o=152; opts=240 if plus else 224; struct.pack_into('<I',malformed,o+opts+40+20,1024)
  try: narrow_pe_hash(malformed); raise AssertionError('overlap accepted')
  except ValueError as e: cases['overlap_rejected']=str(e)
  (OUT/('synthetic-pe64.bin' if plus else 'synthetic-pe32.bin')).write_bytes(b)
  results.append({'format':'PE32+' if plus else 'PE32','offsets':offsets,'hash_ranges':ranges,'image_sha256':digest,'whole_file_sha256':hashlib.sha256(b).hexdigest(),'cases':cases})
 return {'kind':'constructed_contiguous_PE_hash_model','fixtures':results,'limitations':['synthetic, not executable or loader-valid assurance','only contiguous sections and EOF certificate subset','overlay handling models P02 steps, conflicts with broad P01 prose','no Windows/UEFI verification']}

def billing_probe():
 db=sqlite3.connect(':memory:')
 db.executescript('CREATE TABLE inbox(account TEXT, live INTEGER, id TEXT, state TEXT NOT NULL, PRIMARY KEY(account,live,id));CREATE TABLE subscription(id TEXT PRIMARY KEY,state TEXT NOT NULL);INSERT INTO subscription VALUES("sub_synthetic","none");CREATE TABLE effects(op TEXT PRIMARY KEY, credits INTEGER);')
 raw=b'{"id":"evt_synthetic", "state":"active"}'; secret=b'owned-fixture-only'; timestamp=int(time.time())
 def signature(payload,t): return hmac.new(secret,str(t).encode()+b'.'+payload,hashlib.sha256).hexdigest()
 sig=signature(raw,timestamp)
 def verify(payload,t,s): return abs(timestamp-t)<=300 and hmac.compare_digest(signature(payload,t),s)
 assert verify(raw,timestamp,sig) and not verify(json.dumps(json.loads(raw)).encode(),timestamp,sig) and not verify(raw,timestamp-301,signature(raw,timestamp-301))
 def accept(e):
  with db: db.execute('INSERT OR IGNORE INTO inbox VALUES(?,?,?,?)',('acct_synthetic',0,e,'pending'))
 def process(e,canonical,crash=False):
  with db:
   state=db.execute('SELECT state FROM inbox WHERE id=?',(e,)).fetchone()[0]
   if state=='done': return
   db.execute('UPDATE subscription SET state=? WHERE id=?',(canonical,'sub_synthetic'))
   db.execute('INSERT OR IGNORE INTO effects VALUES(?,?)',('invoice_synthetic:grant:period_1',100))
   if crash: raise RuntimeError('injected failure before done')
   db.execute('UPDATE inbox SET state="done" WHERE id=?',(e,))
 accept('evt_new'); accept('evt_new')
 try: process('evt_new','active',True)
 except RuntimeError: pass
 after_failure={'subscription':db.execute('SELECT state FROM subscription').fetchone()[0],'inbox':db.execute('SELECT state FROM inbox').fetchone()[0],'effect_rows':db.execute('SELECT COUNT(*) FROM effects').fetchone()[0]}
 assert after_failure=={'subscription':'none','inbox':'pending','effect_rows':0}
 process('evt_new','active'); process('evt_new','active')
 accept('evt_old'); process('evt_old','active') # old snapshot said canceled; canonical model says active
 final={'subscription':db.execute('SELECT state FROM subscription').fetchone()[0],'inbox_rows':db.execute('SELECT COUNT(*) FROM inbox').fetchone()[0],'effect_rows':db.execute('SELECT COUNT(*) FROM effects').fetchone()[0],'credit_sum':db.execute('SELECT SUM(credits) FROM effects').fetchone()[0]}
 assert final=={'subscription':'active','inbox_rows':2,'effect_rows':1,'credit_sum':100}
 return {'kind':'synthetic_HMAC_SQLite_transaction_and_reconciliation_model','raw_body_valid':True,'reserialized_body_rejected':True,'stale_timestamp_rejected':True,'after_injected_failure':after_failure,'final':final,'limitations':['not Stripe SDK protocol conformance','not Vercel/Supabase/PostHog integration','in-memory SQLite, no power loss durability test','serial simulated canonical state, no concurrent API race test','no Postgres RLS test']}

def main():
 started=datetime.now(timezone.utc).isoformat(); results={}
 for name,fn in [('cms',cms_probe),('pe',pe_probe),('billing',billing_probe)]:
  try: results[name]={'status':'pass','result':fn()}
  except Exception as e: results[name]={'status':'error','error':repr(e)}
 result={'started_at':started,'finished_at':datetime.now(timezone.utc).isoformat(),'probes':results,'commands':commands}
 (ROOT/'probe-results.json').write_text(json.dumps(result,indent=2,ensure_ascii=False))
 print(json.dumps({k:{'status':v['status'],'result':v.get('result'),'error':v.get('error')} for k,v in results.items()},ensure_ascii=False,indent=2))
 if any(x['status']!='pass' for x in results.values()): raise SystemExit(1)
if __name__=='__main__': main()
