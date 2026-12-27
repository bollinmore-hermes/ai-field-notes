import json,re,unittest
from pathlib import Path
from test_site import Document
ROOT=Path(__file__).resolve().parent
class NightlyTests(unittest.TestCase):
 def test_current_dates_and_payload(self):
  m=json.loads((ROOT/'latest-issue.json').read_text());self.assertRegex(m['date'],r'^\d{4}-\d{2}-\d{2}$');self.assertEqual(m['path'],'issues/'+m['date']+'/');self.assertIn(m['path'],Document((ROOT/'index.html').read_text()).links)
 def test_sources_and_inert_pages(self):
  m=json.loads((ROOT/'latest-issue.json').read_text());d=ROOT/m['path'];refs=json.loads((d/'reading-sources.json').read_text());ids={r['id'] for r in refs};self.assertTrue(ids)
  for name in ['index.html','technical.html']:
   h=(d/name).read_text();doc=Document(h);self.assertNotIn('script',doc.tags);self.assertEqual(len(doc.ids),len(set(doc.ids)));self.assertNotRegex(h,r'<details[^>]*\bopen\b')
  cites=set(re.findall(r'\[(R\d{2})\]',(d/'beginner.md').read_text()+(d/'technical.md').read_text()));self.assertEqual(cites,ids)
