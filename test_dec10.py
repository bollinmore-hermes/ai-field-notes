"""Publication/content contracts only; never runs model or cryptographic probes."""
from pathlib import Path
from urllib.parse import urlsplit,unquote
import hashlib,json,re,subprocess,sys,unittest
from test_site import Document
ROOT=Path(__file__).resolve().parent
D=ROOT/'issues/2026-12-10'
ARCHIVES={'issues/2026-12-03/beginner.md': '7b5e5732f696cb5208f3ef1da493eef462d271597b875d9c4ef1db4e5781b7e7', 'issues/2026-12-03/index.html': 'fcc67e1206cd87ea5959daca90bfbeb0b34387ac350d58489cd79c4edc9ed449', 'issues/2026-12-03/lean-exact-tested.lean': '57d6b3f5d7b70b39ef83d1da48cb7da6bc2ef1aa0f794f32f62b3b3fbf988e69', 'issues/2026-12-03/probe_phase2.py': '165a5d1b5d52d67ce8aeac5f4e7e090d312cad67f7411c172c31d830d4d81317', 'issues/2026-12-03/reading-sources.json': '6c26557996fcde66f381909acc95bad61afd9c8062899a3684879da0e3d56f9d', 'issues/2026-12-03/report.md': 'ad2dd43b261f5773fe75afdd3346b2b3aa904e353dda64503dccbfa712533f5b', 'issues/2026-12-03/results.json': 'a80ea0273c3aa2a0950a7eeececc94607a856eabe177e60a5f6dc232681367c8', 'issues/2026-12-03/sources.json': '04ecbc9db81c18cfcf4b4dea065172d7775ee4ac376192c8c4c181dd238eb806', 'issues/2026-12-03/technical.html': '4db5c7204d812823d15aa4f6ee8d32adadeb21b69d2ff63e54e9c96b8dbf7b8c', 'issues/2026-12-07/beginner.md': '903fa14de957251592de959049e289e6c5499b0bddf282f3eb41b4daf5d34c14', 'issues/2026-12-07/experiments.json': '3c26f6798f34115840d06c55d96cdf9bbe65feebeaae137c510bd1edb898c74f', 'issues/2026-12-07/index.html': 'eb79a5c745bef7f30dfadc540e29198df5708c6d9777de498a0bbe479c83211b', 'issues/2026-12-07/probe_research.py': '47b82d3119a6b71118036502ca74ef51caa5aa7ee4fe249fa8ee4c72e8fd0dde', 'issues/2026-12-07/reading-sources.json': 'cd4db828657a0ffcd3b00d5671a007178a42b3a7ebb0ae57de1ae711b95b2655', 'issues/2026-12-07/reproduce.md': '7c6fdcfb4331039cb9f55f164454318158adbdd68dd56c1437232f8392e8d37a', 'issues/2026-12-07/technical.html': '2f239d8375742ceb6c943fcc9c3b627a0841e1a19f2f037a9e9d691ac1677883', 'issues/2026-12-07/technical.md': '57ee5b1ce6e15690e675399d0d9a78a933f9931a76a188f047a492e486d9e19c', 'issues/2026-12-08/activation-counterexample.json': 'a5ba5ef5a405814e7ce7ad51a73c71a9b72c3304aacb27f75bd443b9aa701abd', 'issues/2026-12-08/beginner.md': '7d51f22c8ee71dd30667a63bf650919b364cfd75ab50167da747c1e01bb133d8', 'issues/2026-12-08/browser-capabilities.json': 'cecfaeafacbcbc887fbe71a5a62a81906344c32d1d00776a5e840dc1245dce6e', 'issues/2026-12-08/gpu-demo-ui.js': 'd12cd0cc6611a4a66334ed05be90e24713f12b97c94645f95fb7e2810ca26f96', 'issues/2026-12-08/gpu-demo.html': '00a95482e0fce28a91ec29ef6e77f194ba6071925ad9c387cc23d45d593019db', 'issues/2026-12-08/gpu-fixtures.json': 'c2d7bbdf357fcfb0981c46a18b928920d7c296ebd1259d3002449f710c122057', 'issues/2026-12-08/gpu-results-attempt1.json': '5a9fa1bbfd0b609f80840f511330138f7f5a02a1af6f6412c157e532f5207882', 'issues/2026-12-08/gpu_int4_lab.js': '444eef1858c5da12136491c17cb113a2e40dde1ce3eb42215a277003000d6560', 'issues/2026-12-08/index.html': 'fbbd771c90a2ba6b4a011e256653c9acbb732084a68dcae4f0a24967785f8b0f', 'issues/2026-12-08/int4_lab.py': 'b1d2e730e1f8f560cd83e7b49d75a089b028d980c0f79ee3725494c08081b474', 'issues/2026-12-08/numeric-results.json': '96ccedd686fa82b4350690713af7ab067dbe6633c2b195e6710162766b0d774e', 'issues/2026-12-08/reading-sources.json': 'cbf25bf0f88c467e6bf05a70086d0afb860e07ac74636471c4c5817b2fe523a8', 'issues/2026-12-08/reproduce.md': '75f75a30fa07e8b8222a7a672dab67d61582225264085509dfbc419378444782', 'issues/2026-12-08/source-analysis.json': '6b0559d394cc441ed52095b4ba7d1f0119453731c36fd7f2eee80f3c271506ad', 'issues/2026-12-08/technical.html': '9d8a8c417a0492fb1523274544cf28f64cb59830ac669087eb74cdbde7276117', 'issues/2026-12-08/technical.md': '9f85f6e6bb15acc1eee491d55d85d905849b5665812152b6f1c32b535ba1e706'}
EXPECTED={'beginner.md','technical.md','index.html','technical.html','reading-sources.json','evidence-summary.json','methods.md'}
class Dec10Tests(unittest.TestCase):
 def test_current_issue_and_home(self):
  m=json.loads((ROOT/'latest-issue.json').read_text());self.assertEqual(m['path'],'issues/'+m['date']+'/');self.assertTrue((ROOT/m['path']/'index.html').is_file())
  text=(ROOT/'index.html').read_text();d=Document(text)
  for term in ['WebGPU','WebNN','ONNX Runtime','OpenVINO GenAI','X25519','ML-KEM','ML-DSA']:self.assertIn(term,text)
  for href in ['issues/2026-12-10/','issues/2026-12-10/technical.html','issues/2026-12-08/','issues/2026-12-07/','issues/2026-12-03/','deep-research.html','intro.html']:self.assertIn(href,d.links)
  self.assertLess(text.index('aria-label="最新早報"'),text.index('歷期文章'))
 def test_exact_public_files(self):self.assertEqual({p.name for p in D.iterdir()},EXPECTED)
 def test_sources_and_complete_citation_coverage(self):
  refs=json.loads((D/'reading-sources.json').read_text());ids={s['id'] for s in refs};self.assertEqual(len(refs),20);self.assertEqual(len(ids),20)
  self.assertEqual(set(re.findall(r'\[(R\d{2})\]',(D/'beginner.md').read_text()+(D/'technical.md').read_text())),ids)
  for r in refs:self.assertTrue(r['primary']);self.assertTrue(r['url'].startswith('https://'));self.assertRegex(r['cache_sha256'],r'^[0-9a-f]{64}$')
 def test_routes_anchors_and_inert_pages(self):
  from html.parser import HTMLParser
  class Details(HTMLParser):
   def __init__(self):super().__init__();self.values={}
   def handle_starttag(self,tag,attrs):
    a=dict(attrs)
    if tag=='details':self.values[a.get('id')]='open' in a
  for path in [ROOT/'index.html',D/'index.html',D/'technical.html']:
   text=path.read_text();doc=Document(text);self.assertEqual(len(doc.ids),len(set(doc.ids)));self.assertNotIn('script',doc.tags);self.assertNotIn('iframe',doc.tags)
   for href in doc.links+doc.assets:
    u=urlsplit(href)
    if u.scheme:continue
    target=path.parent/unquote(u.path) if u.path else path;self.assertTrue(target.exists(),href)
    if u.fragment:self.assertIn(unquote(u.fragment),Document(target.read_text()).ids)
   if path.parent==D:
    ds=Details();ds.feed(text);self.assertEqual(ds.values,{'contents':False,'sources':False,'attachments':False})
 def test_beginner_is_not_a_technical_dump(self):
  md=(D/'beginner.md').read_text();self.assertNotIn('```',md);self.assertNotIn('pre',Document((D/'index.html').read_text()).tags)
  for term in ['圖形處理器','神經網路處理單元','先記住','本輪沒有執行']:self.assertIn(term,md)
  self.assertGreater(len(re.findall(r'[\u4e00-\u9fff]',md)),1800);self.assertLess(len(re.findall(r'[\u4e00-\u9fff]',md)),4000)
 def test_no_invented_execution(self):
  e=json.loads((D/'evidence-summary.json').read_text());self.assertEqual(e['new_execution']['model_or_crypto_test_count'],0)
  self.assertTrue(all(v is False for k,v in e['new_execution'].items() if k!='model_or_crypto_test_count'))
  self.assertFalse(e['unexecuted_probe_scripts_published'])
  for name in ['beginner.md','technical.md']:
   text=(D/name).read_text();self.assertIn('沒有執行',text)
  self.assertIn('不是本機量測',(D/'technical.md').read_text())
 def test_standards_not_measurements(self):
  e=json.loads((D/'evidence-summary.json').read_text())['standard_parameter_sizes_not_measurements']
  self.assertEqual(e['ML-KEM-768']['ciphertext_bytes'],1088);self.assertEqual(e['ML-DSA-87']['signature_bytes'],4627)
  self.assertEqual(e['ML-KEM-768']['claimed_security_category'],3);self.assertEqual(e['ML-DSA-87']['claimed_security_category'],5)
 def test_no_private_material_or_unreviewed_programs(self):
  for p in D.iterdir():
   text=p.read_text()
   for bad in ['/Users/','personal:task-','commission.json','GH_TOKEN','BEGIN PRIVATE KEY','crypto_probe.py','runtime_probe.py','尚未發布','本機研究稿']:self.assertNotIn(bad,text,p.name)
   self.assertNotRegex(text,r'github_pat_[A-Za-z0-9_]+|gh[pousr]_[A-Za-z0-9]{30,}')
 def test_archives_byte_preserved(self):
  for n,h in ARCHIVES.items():self.assertEqual(hashlib.sha256((ROOT/n).read_bytes()).hexdigest(),h,n)
 def test_full_rebuild_is_stable(self):
  paths=sorted(ROOT.rglob('*.html'));before={str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in paths}
  subprocess.run([sys.executable,str(ROOT/'build.py')],capture_output=True,check=True)
  self.assertEqual(before,{str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in paths})
 def test_continuation_and_untested_gates_are_explicit(self):
  text=(D/'technical.md').read_text()
  for term in ['12/7','12/8','Plugin EP','Legacy EP','implicit rejection','沒有執行','未驗收']:self.assertIn(term,text)
if __name__=='__main__':unittest.main(verbosity=2)
