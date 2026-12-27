import hashlib,json,re,subprocess,sys,unittest
from pathlib import Path
from test_site import Document
ROOT=Path(__file__).resolve().parent
D=ROOT/'issues/2026-12-20'
class Dec20Tests(unittest.TestCase):
 def test_promotion_and_dates(self):
  m=json.loads((ROOT/'latest-issue.json').read_text());self.assertRegex(m['date'],r'^\d{4}-\d{2}-\d{2}$');self.assertRegex(m['publication_date'],r'^\d{4}-\d{2}-\d{2}$')
  self.assertIn(m['path'],Document((ROOT/'index.html').read_text()).links)
  self.assertIn('issues/2026-12-13/',Document((ROOT/'index.html').read_text()).links)
 def test_frozen_bodies(self):
  e=json.loads((D/'evidence-summary.json').read_text())
  for name,key in [('beginner.md','frozen_beginner_sha256'),('technical.md','frozen_technical_sha256')]:self.assertEqual(hashlib.sha256((D/name).read_bytes()).hexdigest(),e[key])
 def test_sources_and_scope(self):
  refs=json.loads((D/'reading-sources.json').read_text());ids={x['id'] for x in refs};self.assertEqual(len(ids),6)
  self.assertEqual(set(re.findall(r'\[(R\d{2})\]',(D/'beginner.md').read_text()+(D/'technical.md').read_text())),ids)
  self.assertEqual(json.loads((D/'evidence-summary.json').read_text())['new_application_experiments'],0)
 def test_reading_pages(self):
  for name in ['index.html','technical.html']:
   h=(D/name).read_text();d=Document(h);self.assertIn('lang="en"',h);self.assertEqual(len(d.ids),len(set(d.ids)));self.assertNotIn('script',d.tags);self.assertNotRegex(h,r'<details[^>]*\bopen\b')
   self.assertIn('December 20, 2026',h);self.assertIn('December 21, 2026',h);self.assertNotIn('December 12, 2026',h)
 def test_links_and_downloads(self):
  from urllib.parse import urlsplit,unquote
  for p in [D/'index.html',D/'technical.html']:
   for link in Document(p.read_text()).links:
    u=urlsplit(link)
    if u.scheme:continue
    target=p.parent/unquote(u.path) if u.path else p
    if target.is_dir():target=target/'index.html'
    self.assertTrue(target.is_file(),str(target))
    if u.fragment:self.assertIn(unquote(u.fragment),Document(target.read_text()).ids)
 def test_deterministic_build(self):
  paths=list(ROOT.rglob('*.html'));before={str(p):p.read_bytes() for p in paths}
  subprocess.run([sys.executable,str(ROOT/'build.py')],cwd=ROOT,check=True,capture_output=True)
  self.assertEqual(before,{str(p):p.read_bytes() for p in paths})
