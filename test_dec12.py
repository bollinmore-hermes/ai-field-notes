import hashlib,json,re,subprocess,sys,unittest
from pathlib import Path
from test_site import Document
ROOT=Path(__file__).resolve().parent
D=ROOT/'issues/2026-12-12'
class Dec12Tests(unittest.TestCase):
 def test_current_entry_and_exact_payload(self):
  m=json.loads((ROOT/'latest-issue.json').read_text());self.assertEqual(m['path'],'issues/'+m['date']+'/');self.assertTrue((ROOT/m['path']/'index.html').is_file())
  self.assertEqual({p.name for p in D.iterdir()},{'beginner.md','technical.md','index.html','technical.html','methods.md','reading-sources.json','evidence-summary.json'})
  self.assertIn(m['title'],(ROOT/'index.html').read_text());self.assertIn(m['path'],Document((ROOT/'index.html').read_text()).links)
 def test_citation_coverage_and_qualifications(self):
  refs=json.loads((D/'reading-sources.json').read_text());ids={r['id'] for r in refs};self.assertEqual(len(refs),20)
  self.assertEqual(set(re.findall(r'\[(R\d{2})\]',(D/'beginner.md').read_text()+(D/'technical.md').read_text())),ids)
  self.assertEqual(sum('background' in r['evidence_role'] for r in refs),3)
 def test_beginner_and_evidence_limits(self):
  text=(D/'beginner.md').read_text();self.assertTrue(800<len(text.split())<1500)
  for word in ['WebGPU','WebNN','ONNX Runtime','NPU','INT4','System One','PostHog','X25519','ML-KEM-768','ML-DSA-87','SignedData','signedAttrs','WebSocket','RabbitMQ','coreboot','edk2']:self.assertIn(word,text)
  self.assertNotIn('```',text);self.assertIn('not newly executed experiments',text)
  for name in ['index.html','technical.html']:
   html=(D/name).read_text();self.assertIn('lang="en"',html);self.assertNotIn('<script',html);self.assertNotRegex(html,r'<details[^>]*\bopen\b')
 def test_archive_bytes_and_public_privacy(self):
  for p in ROOT.glob('issues/*/*'):
   if p.parent==D:continue
   original=subprocess.run(['git','show','HEAD:'+str(p.relative_to(ROOT))],cwd=ROOT,capture_output=True)
   if original.returncode==0:self.assertEqual(p.read_bytes(),original.stdout,str(p))
  for p in list(D.iterdir())+[ROOT/'index.html']:
   self.assertNotRegex(p.read_text(),r'/Users/[A-Za-z]|github_pat_[A-Za-z0-9]|BEGIN (?:RSA |EC )?PRIVATE KEY')
 def test_rebuild_stability(self):
  paths=list(ROOT.rglob('*.html'));old={str(p):p.read_bytes() for p in paths}
  subprocess.run([sys.executable,str(ROOT/'build.py')],check=True,capture_output=True)
  self.assertEqual(old,{str(p):p.read_bytes() for p in paths})
if __name__=='__main__':unittest.main()
