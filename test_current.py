"""Current-issue contracts; preserve archived research and honest evidence limits."""
from pathlib import Path
from urllib.parse import urlsplit,unquote
import hashlib
import json
import re
import subprocess
import sys
import unittest
from test_site import Document

ROOT=Path(__file__).resolve().parent
D=ROOT/'issues/2026-12-07'
ARCHIVE_HASHES = {'article.md': '4d000440bb442f0d7fcf80eb5ec314fccaa37f5aa1e88db9b4897f56a5cf76e0', 'deep-research.html': '07de5eb634c3d69409e0faa4ab01aaa64e144591291d03e41aaead09a92ba604', 'deep-research.md': '458ea8256ee7c1fc3b3845d04a8bd69d028e2ac8a95fe2856972e38905c518cf', 'deep-sources.json': '278f7c3cdf5c78a1e28788df699da2455624baf84647731cca477f741bcdfbd5', 'experiments/numerical-results.json': '0a48c4bb8816e05f506a8c2db65afcb9c7b22756094e2748b4c6a7dc70e03a44', 'experiments/run_experiments_stdlib.py': 'bf1df1d9754bfd4423f8b16153f93180bc6b5804d39e2d1ec4c6b61a3ed12815', 'experiments/webgpu-results.json': '653c76d3e24a806d66d20e2d3eb66c30bf77337efd3b67642f9f2402f928f7c2', 'experiments/webgpu-smoke.js': '39dd72cdd9e64494744c5044d244a25f6f43284859656b6a296686eb6fdc0569', 'intro.html': 'cacddfa9458f78eabfd2f948caa5c1d1675d7b187e4caaf4583be6ce1f96d9bf', 'issues/2026-12-03/beginner.md': '7b5e5732f696cb5208f3ef1da493eef462d271597b875d9c4ef1db4e5781b7e7', 'issues/2026-12-03/index.html': 'fcc67e1206cd87ea5959daca90bfbeb0b34387ac350d58489cd79c4edc9ed449', 'issues/2026-12-03/lean-exact-tested.lean': '57d6b3f5d7b70b39ef83d1da48cb7da6bc2ef1aa0f794f32f62b3b3fbf988e69', 'issues/2026-12-03/probe_phase2.py': '165a5d1b5d52d67ce8aeac5f4e7e090d312cad67f7411c172c31d830d4d81317', 'issues/2026-12-03/reading-sources.json': '6c26557996fcde66f381909acc95bad61afd9c8062899a3684879da0e3d56f9d', 'issues/2026-12-03/report.md': 'ad2dd43b261f5773fe75afdd3346b2b3aa904e353dda64503dccbfa712533f5b', 'issues/2026-12-03/results.json': 'a80ea0273c3aa2a0950a7eeececc94607a856eabe177e60a5f6dc232681367c8', 'issues/2026-12-03/sources.json': '04ecbc9db81c18cfcf4b4dea065172d7775ee4ac376192c8c4c181dd238eb806', 'issues/2026-12-03/technical.html': '4db5c7204d812823d15aa4f6ee8d32adadeb21b69d2ff63e54e9c96b8dbf7b8c', 'research-evidence.zip': '151ffd91cc0661111774c91321ccb848e2dc23fb8495babf00dffca19a68d68e', 'sources.json': 'c710efa61a8c0a4df3aa7ee0dd5021a818fbf052cf80b60129a381b2d7e23b16'}

class CurrentIssueTests(unittest.TestCase):
 def test_exact_issue_files_and_metadata(self):
  metadata=json.loads((ROOT/'latest-issue.json').read_text())
  self.assertEqual(metadata['path'],'issues/'+metadata['date']+'/')
  self.assertTrue((ROOT/metadata['path']/'index.html').is_file())
  self.assertEqual({p.name for p in D.iterdir()}, {'beginner.md','technical.md','index.html','technical.html','reading-sources.json','experiments.json','probe_research.py','reproduce.md'})
 def test_home_promotes_new_issue_and_keeps_archives(self):
  text=(ROOT/'index.html').read_text();doc=Document(text)
  for href in ('issues/2026-12-07/','issues/2026-12-07/technical.html','issues/2026-12-03/','issues/2026-12-03/technical.html','deep-research.html','intro.html'):self.assertIn(href,doc.links)
  self.assertIn('2026.12.07',text)
  for term in ('System One','X25519MLKEM768','PostHog','MLX','Authenticode'):self.assertIn(term,text)
 def test_all_page_links_and_anchors_resolve(self):
  for p in (ROOT/'index.html',D/'index.html',D/'technical.html'):
   doc=Document(p.read_text());self.assertEqual(len(doc.ids),len(set(doc.ids)),p.name)
   for href in doc.links+doc.assets:
    u=urlsplit(href)
    if u.scheme:continue
    if u.path:self.assertTrue((p.parent/unquote(u.path)).exists(),(p.name,href))
    elif u.fragment:self.assertIn(u.fragment,doc.ids,(p.name,href))
 def test_exact_citation_map_and_coverage(self):
  sources=json.loads((D/'reading-sources.json').read_text());ids={s['id'] for s in sources}
  self.assertEqual(len(ids),25);self.assertEqual(len(sources),25)
  self.assertEqual(sum(s['kind']=='一手來源' for s in sources),24)
  combined='\n'.join((D/name).read_text() for name in ('beginner.md','technical.md'))
  self.assertEqual(set(re.findall(r'\[(R\d{2})\]',combined)),ids)
  for page in ('index.html','technical.html'):
   doc=Document((D/page).read_text());self.assertTrue(ids<=set(doc.ids))
 def test_beginner_structure_is_not_technical_dump(self):
  doc=Document((D/'index.html').read_text());text=(D/'beginner.md').read_text()
  self.assertNotIn('pre',doc.tags);self.assertNotIn('table',doc.tags)
  for subject in ('System One','X25519MLKEM768','PostHog','MLX','Authenticode'):self.assertIn(subject,text)
  self.assertIn('不是',text);self.assertIn('沒有',text)
  self.assertGreater(len(re.findall('[\u3400-\u9fff]',text)),1500)
 def test_reading_routes_and_reproduction_downloads(self):
  for page in ('index.html','technical.html'):
   doc=Document((D/page).read_text())
   for href in ('index.html','technical.html','../../index.html','experiments.json','probe_research.py','reproduce.md','reading-sources.json'):self.assertIn(href,doc.links)
 def test_disclosures_closed_and_no_active_resources(self):
  from html.parser import HTMLParser
  class Details(HTMLParser):
   def __init__(self,t):super().__init__();self.values={};self.feed(t)
   def handle_starttag(self,tag,attrs):
    a=dict(attrs)
    if tag=='details':self.values[a.get('id')]='open' in a
  for page in ('index.html','technical.html'):
   text=(D/page).read_text();doc=Document(text)
   self.assertEqual(Details(text).values,{'contents':False,'sources':False,'attachments':False})
   self.assertNotIn('script',doc.tags);self.assertNotIn('iframe',doc.tags)
   self.assertTrue(all(a.startswith('data:') for a in doc.assets))
 def test_research_receipt_is_honest_and_separate(self):
  r=json.loads((D/'experiments.json').read_text())
  self.assertEqual(r['tests'],{'run':18,'failures':0,'errors':0,'skipped':0,'passed':True})
  self.assertEqual(r['choice_formula_only']['jev_api_calls'],0)
  self.assertTrue(r['synthetic_funnel']['not_a_PostHog_SDK_test'])
  self.assertTrue(r['hybrid_layout']['not_KEM_cryptographic_vectors'])
  self.assertTrue(r['live_tls']['verified']);self.assertIn('Verification: OK',r['live_tls']['output'])
  self.assertIn('not post-quantum certificate authentication',r['live_tls']['scope'])
 def test_prior_research_bytes_preserved(self):
  for name,digest in ARCHIVE_HASHES.items():self.assertEqual(hashlib.sha256((ROOT/name).read_bytes()).hexdigest(),digest,name)
 def test_no_stale_status_or_private_material(self):
  for p in [ROOT/'index.html']+list(D.iterdir()):
   text=p.read_text()
   for marker in ('尚未發布','本機閱讀版','/Users/','personal:task-','BEGIN PRIVATE KEY','gho_','ghp_','commission.json','usage-delivery.json'):
    self.assertNotIn(marker,text,p.name)
 def test_precision_and_unresolved_platform_limits_preserved(self):
  beginner=(D/'beginner.md').read_text();technical=(D/'technical.md').read_text()
  self.assertIn('握手身分驗證簽章仍是 ECDSA',beginner)
  self.assertNotIn('憑證簽章仍是 ECDSA',beginner)
  for marker in ('不是 MLX 實際','沒有完成實際本機微調','PE 研究仍未結案','Windows／UEFI','不是完整 ASN.1'):
   self.assertIn(marker,technical)
 def test_reproduction_pins_source_hash(self):
  text=(D/'reproduce.md').read_text();receipt=json.loads((D/'experiments.json').read_text())
  self.assertIn(receipt['mlx_source_branch']['source_sha256'],text)
  self.assertIn('/3c5fda5c25b7a0822fbd5db7d4b9223a6f9a18ca/',text)
  self.assertIn('不呼叫 Jev API',text)
 def test_full_build_is_reproducible_and_keeps_current_home(self):
  paths=[ROOT/'index.html',D/'index.html',D/'technical.html']+[ROOT/p for p in ARCHIVE_HASHES if p.endswith('.html')]
  before={str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in paths}
  subprocess.run([sys.executable,str(ROOT/'build.py')],check=True,capture_output=True)
  self.assertEqual(before,{str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in paths})
  self.assertIn('issues/2026-12-07/',(ROOT/'index.html').read_text())

if __name__=='__main__':unittest.main(verbosity=2)
