"""Issue release contracts: beginner audience and preserved technical evidence."""
import unittest,json,re,hashlib,subprocess,sys
from urllib.parse import urlsplit,unquote
from test_site import Document,ROOT
D=ROOT/'issues/2026-12-03'
ORIGINAL_TECHNICAL_SHA256='ad2dd43b261f5773fe75afdd3346b2b3aa904e353dda64503dccbfa712533f5b'

class IssueTests(unittest.TestCase):
 def test_citations_and_anchors(self):
  text=(D/'technical.html').read_text();doc=Document(text)
  ids={s['id'] for s in json.loads((D/'sources.json').read_text())}
  self.assertEqual(ids,set(re.findall(r'\[([LSP]\d{2})\]',(D/'report.md').read_text())))
  self.assertEqual(len(doc.ids),len(set(doc.ids)))
  for sid in ids:self.assertIn(sid,doc.ids);self.assertIn('#'+sid,doc.links)
  for href in doc.links:
   if href.startswith('#'):self.assertIn(href[1:],doc.ids)
 def test_local_files(self):
  for name in ('index.html','technical.html'):
   doc=Document((D/name).read_text())
   for href in doc.links+doc.assets:
    u=urlsplit(href)
    if not u.scheme and not href.startswith('#'):self.assertTrue((D/unquote(u.path or '.')).exists(),(name,href))
   self.assertNotIn('script',doc.tags)
 def test_meaningful_boundaries(self):
  t=(D/'report.md').read_text()
  for s in ('sorryAx','4.35.0','4.37.0-rc1','4.36.0','durable','WITH CHECK','Idempotency-Key','eventually consistent','A0','31','403','未完成','首次 PE probe 失敗'):
   self.assertIn(s,t)
  self.assertEqual(len(re.findall(r'(?m)^\|[-: |]+$',t)),3)
  self.assertEqual((D/'technical.html').read_text().count('<table>'),3)
 def test_owned_results(self):
  r=json.loads((D/'results.json').read_text())
  self.assertTrue(all(p['status']=='pass' for p in r['local_probes'].values()))
  self.assertIn('sorryAx',r['lean_basic']['diagnostics'])
  self.assertEqual(r['local_probes']['billing']['result']['final']['effect_rows'],1)
 def test_no_private_material(self):
  allowed={'report.md','beginner.md','reading-sources.json','index.html','technical.html','sources.json','probe_phase2.py','results.json','lean-exact-tested.lean'}
  self.assertEqual({p.name for p in D.iterdir()},allowed)
  for p in D.iterdir():
   for marker in ('/Users/','personal:task-','BEGIN PRIVATE KEY','BEGIN RSA PRIVATE KEY','ghp_','gho_','commission.json','quota-checks'):
    self.assertNotIn(marker,p.read_text(),p.name)
 def test_reproducible_build(self):
  paths=[ROOT/n for n in ('index.html','intro.html','deep-research.html')]+[D/'index.html',D/'technical.html']
  before=[hashlib.sha256(p.read_bytes()).hexdigest() for p in paths]
  subprocess.run([sys.executable,str(ROOT/'build.py')],check=True,capture_output=True)
  self.assertEqual(before,[hashlib.sha256(p.read_bytes()).hexdigest() for p in paths])

class BeginnerReadingTests(unittest.TestCase):
 def test_original_technical_source_is_byte_preserved(self):
  self.assertEqual(hashlib.sha256((D/'report.md').read_bytes()).hexdigest(),ORIGINAL_TECHNICAL_SHA256)
 def test_primary_entry_is_beginner_not_technical(self):
  text=(D/'index.html').read_text();doc=Document(text)
  self.assertIn('新手早報',text)
  self.assertIn('beginner.md',doc.links)
  self.assertIn('technical.html',doc.links)
  self.assertNotIn('table',doc.tags)
  self.assertNotIn('pre',doc.tags)
  self.assertNotIn('code',doc.tags)
  self.assertNotIn('proof term',text)
  self.assertNotIn('durable inbox',text)
 def test_plain_language_source_has_explanations_and_examples(self):
  text=(D/'beginner.md').read_text()
  for phrase in ('提款程式','小明','下載','sorry','webhook','RLS','digest','SignedData','OID','signedAttrs','進階研究'):
   self.assertIn(phrase,text)
  for forbidden in ('```','native_decide','elaborator','WITH CHECK','DER SET','PointerToRawData'):
   self.assertNotIn(forbidden,text)
  chars=len(re.findall('[\u3400-\u9fff]',text))
  self.assertGreater(chars,1600)
  self.assertLess(chars,3500)
  for paragraph in text.split('\n\n'):
   if not paragraph.startswith(('#','-','>')):
    self.assertLess(len(re.findall('[\u3400-\u9fff]',paragraph)),200)
 def test_reading_sources_resolve_to_official_evidence(self):
  sources={s['id']:s for s in json.loads((D/'sources.json').read_text())}
  groups=json.loads((D/'reading-sources.json').read_text())
  self.assertEqual(len(groups),3)
  selected=[sid for group in groups for sid in group['sources']]
  self.assertEqual(len(selected),len(set(selected)))
  doc=Document((D/'index.html').read_text())
  for sid in selected:
   self.assertIn(sid,sources)
   self.assertIn(sid,doc.ids)
   self.assertIn(sources[sid]['url'],doc.links)
 def test_all_beginner_anchors_are_unique_and_valid(self):
  doc=Document((D/'index.html').read_text())
  self.assertEqual(len(doc.ids),len(set(doc.ids)))
  for href in doc.links:
   if href.startswith('#'):self.assertIn(href[1:],doc.ids)
 def test_sources_and_methods_are_optional_closed_disclosures(self):
  from html.parser import HTMLParser
  class Disclosures(HTMLParser):
   def __init__(self,text):super().__init__();self.items={};self.feed(text)
   def handle_starttag(self,tag,attrs):
    a=dict(attrs)
    if tag=='details' and a.get('id') in ('sources','attachments'):self.items[a['id']]='open' in a
  doc=Disclosures((D/'index.html').read_text())
  self.assertEqual(doc.items,{'sources':False,'attachments':False})
 def test_critical_limits_are_not_simplified_away(self):
  text=(D/'beginner.md').read_text()
  for phrase in ('不是完成的證明','登入不等於','不能只靠這個頁面','自製測試資料','不替程式行為背書','仍待驗證'):
   self.assertIn(phrase,text)
 def test_current_home_promotes_beginner_and_retains_archives(self):
  doc=Document((ROOT/'index.html').read_text())
  self.assertIn('issues/2026-12-03/',doc.links)
  self.assertIn('issues/2026-12-03/technical.html',doc.links)
  self.assertIn('deep-research.html',doc.links)
  self.assertIn('intro.html',doc.links)
  self.assertIn('reader.css',doc.assets)

if __name__=='__main__':unittest.main(verbosity=2)
