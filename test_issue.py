"""Issue-specific release contracts, retaining all historical tests."""
import unittest,json,re,hashlib,subprocess,sys
from pathlib import Path
from urllib.parse import urlsplit,unquote
from test_site import Document,ROOT
D=ROOT/'issues/2026-12-03'
class IssueTests(unittest.TestCase):
 def test_citations_and_anchors(self):
  text=(D/'index.html').read_text(); doc=Document(text)
  ids={s['id'] for s in json.loads((D/'sources.json').read_text())}
  self.assertEqual(ids,set(re.findall(r'\[([LSP]\d{2})\]',(D/'report.md').read_text())))
  self.assertEqual(len(doc.ids),len(set(doc.ids)))
  for sid in ids: self.assertIn(sid,doc.ids); self.assertIn('#'+sid,doc.links)
  for href in doc.links:
   if href.startswith('#'): self.assertIn(href[1:],doc.ids)
 def test_local_files(self):
  doc=Document((D/'index.html').read_text())
  for href in doc.links+doc.assets:
   u=urlsplit(href)
   if not u.scheme and not href.startswith('#'): self.assertTrue((D/unquote(u.path or '.')).exists(),href)
  self.assertNotIn('script',doc.tags)
 def test_meaningful_boundaries(self):
  t=(D/'report.md').read_text()
  for s in ('sorryAx','4.35.0','4.37.0-rc1','4.36.0','durable','WITH CHECK','Idempotency-Key','eventually consistent','A0','31','403','未完成','首次 PE probe 失敗'):
   self.assertIn(s,t)
  # Source has exactly three tables: service ownership, PE offsets, OIDs.
  self.assertEqual(len(re.findall(r'(?m)^\|[-: |]+$',t)),3)
  self.assertEqual((D/'index.html').read_text().count('<table>'),3)
 def test_owned_results(self):
  r=json.loads((D/'results.json').read_text())
  self.assertTrue(all(p['status']=='pass' for p in r['local_probes'].values()))
  self.assertIn('sorryAx',r['lean_basic']['diagnostics'])
  self.assertEqual(r['local_probes']['billing']['result']['final']['effect_rows'],1)
 def test_no_private_material(self):
  for p in D.iterdir():
   self.assertIn(p.name,{'report.md','index.html','sources.json','probe_phase2.py','results.json','lean-exact-tested.lean'})
   for marker in ('/Users/','personal:task-','BEGIN PRIVATE KEY','BEGIN RSA PRIVATE KEY','ghp_','gho_','commission.json','quota-checks'):
    self.assertNotIn(marker,p.read_text(),p.name)
 def test_reproducible_build(self):
  paths=[ROOT/n for n in ('index.html','intro.html','deep-research.html')]+[D/'index.html']
  before=[hashlib.sha256(p.read_bytes()).hexdigest() for p in paths]
  subprocess.run([sys.executable,str(ROOT/'build.py')],check=True,capture_output=True)
  self.assertEqual(before,[hashlib.sha256(p.read_bytes()).hexdigest() for p in paths])
if __name__=='__main__': unittest.main(verbosity=2)
