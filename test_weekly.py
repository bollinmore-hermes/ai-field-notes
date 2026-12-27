import hashlib,json,re,subprocess,sys,unittest
from pathlib import Path
from test_site import Document
ROOT=Path(__file__).resolve().parent
D=ROOT/'weekly/2026-12-07--2026-12-13'
class WeeklyTests(unittest.TestCase):
 def test_weekly_route_sources_and_downloads(self):
  refs=json.loads((D/'source-index.json').read_text());self.assertEqual([r['id'] for r in refs],['W1','W2','W3','W4','W5'])
  md=(D/'weekly-report.md').read_text();self.assertNotIn('[W6]',md);self.assertNotIn('private validation',md);self.assertEqual(set(re.findall(r'\[W([1-5])\]',md)),set('12345'))
  h=(D/'index.html').read_text();doc=Document(h)
  for name in ['weekly-report.pdf','weekly-report.md','source-index.json','../index.html','../../index.html']:self.assertIn(name,doc.links)
  self.assertTrue((D/'weekly-report.pdf').read_bytes().startswith(b'%PDF-'))
 def test_public_safety_and_inert_layout(self):
  for p in D.iterdir():
   data=p.read_bytes();self.assertNotRegex(data,rb'/Users/[A-Za-z0-9_-]+/|github_pat_[A-Za-z0-9_]{30,}')
  h=(D/'index.html').read_text();doc=Document(h);self.assertNotIn('script',doc.tags);self.assertNotIn('iframe',doc.tags)
  self.assertEqual(len(doc.ids),len(set(doc.ids)));self.assertNotRegex(h,r'<details[^>]*\bopen\b');self.assertNotIn('Local deliverable, not publicly published',h)
 def test_entry_and_daily_contract_preserved(self):
  m=json.loads((ROOT/'latest-issue.json').read_text());self.assertRegex(m['date'],r'^\d{4}-\d{2}-\d{2}$')
  self.assertIn('weekly/2026-12-07--2026-12-13/',Document((ROOT/'index.html').read_text()).links)
  self.assertIn('2026-12-07--2026-12-13/',Document((ROOT/'weekly/index.html').read_text()).links)
  for p in (ROOT/'issues').glob('*/*'):
   old=subprocess.run(['git','show','HEAD:'+str(p.relative_to(ROOT))],cwd=ROOT,capture_output=True)
   if old.returncode==0:self.assertEqual(old.stdout,p.read_bytes(),str(p))
 def test_all_local_link_targets_and_anchors(self):
  from urllib.parse import urlsplit,unquote
  for p in [D/'index.html',ROOT/'weekly/index.html']:
   for link in Document(p.read_text()).links:
    u=urlsplit(link)
    if u.scheme:continue
    target=p.parent/unquote(u.path) if u.path else p
    if target.is_dir():target=target/'index.html'
    self.assertTrue(target.is_file(),str(target))
    if u.fragment:self.assertIn(unquote(u.fragment),Document(target.read_text()).ids)
 def test_complete_rebuild_twice_is_identical(self):
  paths=list(ROOT.rglob('*.html'));before={str(p):p.read_bytes() for p in paths}
  for _ in range(2):
   subprocess.run([sys.executable,str(ROOT/'build.py')],cwd=ROOT,capture_output=True,check=True)
   self.assertEqual(before,{str(p):p.read_bytes() for p in paths})
if __name__=='__main__':unittest.main()
