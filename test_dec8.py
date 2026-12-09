"""Dec 8 release contracts; numerical results are not platform benchmarks."""
from pathlib import Path
from urllib.parse import urlsplit,unquote
import hashlib,json,re,subprocess,sys,unittest
from test_site import Document
ROOT=Path(__file__).resolve().parent
D=ROOT/'issues/2026-12-08'
ARCHIVES={'issues/2026-12-07/beginner.md': '903fa14de957251592de959049e289e6c5499b0bddf282f3eb41b4daf5d34c14', 'issues/2026-12-07/experiments.json': '3c26f6798f34115840d06c55d96cdf9bbe65feebeaae137c510bd1edb898c74f', 'issues/2026-12-07/index.html': 'eb79a5c745bef7f30dfadc540e29198df5708c6d9777de498a0bbe479c83211b', 'issues/2026-12-07/probe_research.py': '47b82d3119a6b71118036502ca74ef51caa5aa7ee4fe249fa8ee4c72e8fd0dde', 'issues/2026-12-07/reading-sources.json': 'cd4db828657a0ffcd3b00d5671a007178a42b3a7ebb0ae57de1ae711b95b2655', 'issues/2026-12-07/reproduce.md': '7c6fdcfb4331039cb9f55f164454318158adbdd68dd56c1437232f8392e8d37a', 'issues/2026-12-07/technical.html': '2f239d8375742ceb6c943fcc9c3b627a0841e1a19f2f037a9e9d691ac1677883', 'issues/2026-12-07/technical.md': '57ee5b1ce6e15690e675399d0d9a78a933f9931a76a188f047a492e486d9e19c'}
EXPECTED={'beginner.md','technical.md','index.html','technical.html','reading-sources.json','int4_lab.py','gpu_int4_lab.js','gpu-fixtures.json','numeric-results.json','gpu-results-attempt1.json','activation-counterexample.json','browser-capabilities.json','source-analysis.json','gpu-demo.html','gpu-demo-ui.js','reproduce.md'}

class Dec8Tests(unittest.TestCase):
 def test_current_metadata_and_home(self):
  meta=json.loads((ROOT/'latest-issue.json').read_text());self.assertEqual(meta['path'],'issues/'+meta['date']+'/')
  text=(ROOT/'index.html').read_text();doc=Document(text)
  for href in ['issues/2026-12-08/','issues/2026-12-08/technical.html','issues/2026-12-07/','issues/2026-12-03/','deep-research.html']:self.assertIn(href,doc.links)
  self.assertIn(meta['path'],doc.links);self.assertIn(meta['path']+'technical.html',doc.links)
  self.assertLess(text.index('aria-label="最新早報"'),text.index('歷期文章'))
  self.assertIn('<h1>NPU',(D/'index.html').read_text())
 def test_exact_issue_files(self):
  self.assertEqual({p.name for p in D.iterdir()},EXPECTED)
 def test_routes_and_anchors(self):
  for p in [ROOT/'index.html',D/'index.html',D/'technical.html',D/'gpu-demo.html']:
   doc=Document(p.read_text());self.assertEqual(len(doc.ids),len(set(doc.ids)))
   for href in doc.links+doc.assets:
    u=urlsplit(href)
    if u.scheme:continue
    target=p.parent/unquote(u.path) if u.path else p
    self.assertTrue(target.exists(),href)
    if u.fragment:self.assertIn(unquote(u.fragment),Document(target.read_text()).ids)
 def test_reading_disclosures_and_inertness(self):
  from html.parser import HTMLParser
  class Details(HTMLParser):
   def __init__(self):super().__init__();self.values={}
   def handle_starttag(self,tag,attrs):
    a=dict(attrs)
    if tag=='details':self.values[a.get('id')]='open' in a
  for name in ['index.html','technical.html']:
   text=(D/name).read_text();doc=Document(text);details=Details();details.feed(text)
   self.assertEqual(details.values,{'contents':False,'sources':False,'attachments':False})
   self.assertNotIn('script',doc.tags);self.assertNotIn('iframe',doc.tags)
   self.assertIn('研究於 2026-12-07 夜間',text)
  self.assertNotIn('pre',Document((D/'index.html').read_text()).tags)
 def test_source_map(self):
  sources=json.loads((D/'reading-sources.json').read_text());ids={s['id'] for s in sources};self.assertEqual(len(ids),17);self.assertEqual(len(sources),17)
  self.assertTrue(all(s['primary'] for s in sources))
  cited=set(re.findall(r'\[(R\d{2})\]',(D/'beginner.md').read_text()+(D/'technical.md').read_text()));self.assertEqual(cited,ids)
  for name in ['index.html','technical.html']:self.assertTrue(ids<=set(Document((D/name).read_text()).ids))
 def test_result_scope_and_actual_counts(self):
  n=json.loads((D/'numeric-results.json').read_text());self.assertEqual(n['tests'],{'run':20,'failures':0,'errors':0,'skipped':0,'passed':True})
  g=json.loads((D/'gpu-results-attempt1.json').read_text());self.assertTrue(g['passed']);self.assertEqual(g['testedCases'],3);self.assertEqual(g['verifiedOutputs'],96)
  self.assertFalse(g['npuExecutionClaimed']);self.assertFalse(g['webnnInvoked']);self.assertFalse(g['languageModelBenchmark'])
  self.assertEqual(sum(len(r['actual']) for r in g['records']),96)
  for r in g['records']:
   for a,b in zip(r['actual'],r['expected']):self.assertLessEqual(abs(a-b),1e-4+1e-5*abs(b))
 def test_dec7_archive_unchanged(self):
  for name,digest in ARCHIVES.items():self.assertEqual(hashlib.sha256((ROOT/name).read_bytes()).hexdigest(),digest,name)
 def test_no_private_or_unpublished_content(self):
  for p in [ROOT/'index.html']+list(D.iterdir()):
   text=p.read_text()
   for bad in ['尚未發布','尚未公開發布','本機研究稿','本機未發布稿','/Users/','personal:task-','commission.json','usage-completion.json']:self.assertNotIn(bad,text,p.name)
   self.assertNotRegex(text,r'github_pat_[A-Za-z0-9_]+|gh[pousr]_[A-Za-z0-9]{30,}')
 def test_opt_in_demo_and_relative_assets(self):
  ui=(D/'gpu-demo-ui.js').read_text();page=(D/'gpu-demo.html').read_text()
  self.assertIn('addEventListener("click", async',ui);self.assertEqual(ui.count('await runPackedInt4Probe('),1)
  self.assertIn('fetch("gpu-fixtures.json"',ui);self.assertNotRegex(ui,r'https?://')
  self.assertIn('尚未執行',page);self.assertIn('img-src data:',page)
  for name in ['gpu_int4_lab.js','gpu-demo-ui.js']:self.assertIn('src="'+name+'"',page)
 def test_full_build_reproducible(self):
  paths=sorted(ROOT.rglob('*.html'));before={str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in paths}
  subprocess.run([sys.executable,str(ROOT/'build.py')],check=True,capture_output=True)
  after={str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in paths};self.assertEqual(before,after)
  metadata=json.loads((ROOT/'latest-issue.json').read_text())
  self.assertIn(metadata['path'],Document((ROOT/'index.html').read_text()).links)
  self.assertIn('2026.12.08',(ROOT/'index.html').read_text())
 def test_honest_limits_survive_publication(self):
  text=(D/'technical.md').read_text()
  for term in ['沒有執行真實語言模型','不是 native INT4 ALU','不是 WebNN 驗收','不是 NPU 驗收','不是 ONNX Runtime benchmark']:self.assertIn(term,text)

if __name__=='__main__':unittest.main(verbosity=2)
