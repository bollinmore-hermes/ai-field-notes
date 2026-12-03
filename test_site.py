#!/usr/bin/env python3
"""Dependency-free content, reference and publication checks."""
from html.parser import HTMLParser
from pathlib import Path
import json
import re
import unittest

ROOT = Path(__file__).resolve().parent

class Document(HTMLParser):
    def __init__(self, text):
        super().__init__()
        self.ids, self.links, self.tags, self.assets = [], [], [], []
        self.feed(text)
    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        self.tags.append(tag)
        if 'id' in attrs:
            self.ids.append(attrs['id'])
        if tag == 'a':
            self.links.append(attrs.get('href', ''))
        if tag == 'link' and attrs.get('rel') in ('stylesheet', 'icon'):
            self.assets.append(attrs.get('href', ''))

class SiteTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.page = (ROOT/'intro.html').read_text(encoding='utf-8')
        cls.article = (ROOT/'article.md').read_text(encoding='utf-8')
        cls.doc = Document(cls.page)
        cls.sources = json.loads((ROOT/'sources.json').read_text(encoding='utf-8'))
    def test_language_and_viewport(self):
        self.assertIn('lang="zh-Hant"', self.page)
        self.assertIn('width=device-width', self.page)
    def test_unique_ids(self):
        self.assertEqual(len(self.doc.ids), len(set(self.doc.ids)))
    def test_all_internal_anchors_resolve(self):
        for href in self.doc.links:
            if href.startswith('#'):
                self.assertIn(href[1:], self.doc.ids)
    def test_exact_source_count_and_citation_coverage(self):
        ids = {s['id'] for s in self.sources}
        self.assertEqual(len(self.sources), 17)
        self.assertEqual(len(ids), 17)
        self.assertEqual(set(re.findall(r'\[(S\d{2})\]', self.article)), ids)
        for sid in ids:
            self.assertIn(sid, self.doc.ids)
    def test_no_remote_assets_or_javascript(self):
        self.assertNotIn('script', self.doc.tags)
        self.assertNotIn('iframe', self.doc.tags)
        self.assertNotIn('img', self.doc.tags)
        for asset in self.doc.assets:
            if not asset.startswith('data:'):
                self.assertTrue((ROOT/asset).is_file())
                self.assertNotIn('://', asset)
    def test_relative_downloads_exist(self):
        for href in self.doc.links:
            if not href.startswith(('#','https:','http:')):
                self.assertTrue((ROOT/href).exists(), href)
    def test_no_draft_markers_or_private_paths(self):
        for name in ('index.html','article.md','sources.json','style.css','README.md'):
            text=(ROOT/name).read_text(encoding='utf-8')
            for forbidden in ('__NAV__','__BODY__','__REFERENCES__','/Users/','gho_','ghp_','sk-ant-','TODO:'):
                self.assertNotIn(forbidden,text,name)
    def test_key_limitations_present(self):
        for phrase in ('50%','72%','不是已','未執行模型訓練','原意仍需','不是任何現行模型的報價','不等於封鎖'):
            self.assertIn(phrase,self.article)
    def test_issue_date_and_math(self):
        self.assertIn('2026 年 12 月 2 日',self.article)
        self.assertEqual(4096*4096,16777216)
        self.assertEqual(2*4096*8,65536)
        self.assertEqual((4096*4096)/(2*4096*8),256)
        old=10*(20000/1e6+1000/1e6*5)
        new=10*(2000/1e6+1000/1e6*5)
        self.assertAlmostEqual(old,.25)
        self.assertAlmostEqual(new,.07)
        self.assertAlmostEqual((old-new)/old*100,72)
    def test_responsive_print_and_reduced_motion(self):
        css=(ROOT/'style.css').read_text(encoding='utf-8')
        for token in ('max-width:760px','prefers-color-scheme:dark','prefers-reduced-motion:reduce','@media print'):
            self.assertIn(token,css)

class PublicationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.pages = {name: (ROOT/name).read_text(encoding='utf-8')
                     for name in ('index.html', 'deep-research.html', 'intro.html')}
        cls.documents = {name: Document(text) for name, text in cls.pages.items()}

    def test_homepage_uses_specific_research_title(self):
        text = self.pages['deep-research.html']
        for term in ('離線 AI', 'LoRA', 'WebGPU', 'WebNN', 'Diffusers', '額度優化'):
            self.assertIn(term, text)
        self.assertNotIn('把模型留在本機', text)
        self.assertIn('issues/2026-12-03/', self.pages['index.html'])
        for term in ('Lean', 'Vercel', 'Supabase', 'PostHog', 'Stripe', 'Authenticode'):
            self.assertIn(term, self.pages['index.html'])

    def test_intro_and_deep_navigation(self):
        for name in ('deep-research.html', 'intro.html'):
            doc = self.documents[name]
            self.assertIn('./', doc.links)
            self.assertIn('intro.html', doc.links)
        self.assertIn('入門速讀', self.pages['intro.html'])

    def test_all_pages_have_valid_unique_anchors(self):
        for name, doc in self.documents.items():
            self.assertEqual(len(doc.ids), len(set(doc.ids)), name)
            for href in doc.links:
                if href.startswith('#'):
                    self.assertIn(href[1:], doc.ids, (name, href))

    def test_all_local_files_and_assets_exist(self):
        from urllib.parse import unquote, urlsplit
        for name, doc in self.documents.items():
            for href in doc.links + doc.assets:
                parsed = urlsplit(href)
                if not parsed.scheme and not href.startswith('#'):
                    self.assertTrue((ROOT/unquote(parsed.path or '.')).exists(), (name, href))

    def test_deep_citations_and_sources(self):
        article = (ROOT/'deep-research.md').read_text(encoding='utf-8')
        sources = json.loads((ROOT/'deep-sources.json').read_text(encoding='utf-8'))
        ids = {s['id'] for s in sources}
        self.assertEqual(len(sources), 25)
        self.assertEqual(len(ids), 25)
        self.assertEqual(set(re.findall(r'\[(R\d{2})\]', article)), ids)
        self.assertTrue(ids.issubset(set(self.documents['deep-research.html'].ids)))
        self.assertTrue(all(s['status'] == 200 for s in sources))

    def test_no_unpublished_or_private_markers(self):
        for text in self.pages.values():
            for marker in ('尚未發布', '沒有更新公開 Pages', '本機獨立交付版本', '/Users/', 'gho_', 'sk-ant-'):
                self.assertNotIn(marker, text)

    def test_shipped_evidence_and_boundaries(self):
        import zipfile
        numeric = json.loads((ROOT/'experiments/numerical-results.json').read_text())
        gpu = json.loads((ROOT/'experiments/webgpu-results.json').read_text())
        self.assertTrue(gpu['allCorrect'])
        self.assertIsNone(gpu['validationError'])
        self.assertEqual(len(gpu['runs']), 7)
        self.assertTrue(all(r['mismatches'] == 0 for r in gpu['runs']))
        self.assertFalse(numeric['cost']['routing']['meets_98_percent_floor'])
        self.assertEqual(numeric['memory']['kv16384_GiB'], 2)
        self.assertEqual(numeric['memory']['kv65536_GiB'], 8)
        with zipfile.ZipFile(ROOT/'research-evidence.zip') as archive:
            self.assertEqual(len(archive.namelist()), 5)
            self.assertEqual(json.loads(archive.read('numerical-results-stdlib.json')), numeric)
            self.assertEqual(json.loads(archive.read('webgpu-results.json')), gpu)
            self.assertEqual(archive.read('run_experiments_stdlib.py'), (ROOT/'experiments/run_experiments_stdlib.py').read_bytes())
            self.assertEqual(archive.read('webgpu-smoke.js'), (ROOT/'experiments/webgpu-smoke.js').read_bytes())
        self.assertIn('不是 LLM 推論', self.pages['deep-research.html'])
        self.assertIn('沒有 WebNN', self.pages['deep-research.html'])

    def test_no_automatic_scripts_on_any_reading_page(self):
        for doc in self.documents.values():
            self.assertNotIn('script', doc.tags)
            self.assertNotIn('iframe', doc.tags)
            for asset in doc.assets:
                # Canonical links are page metadata, not fetched resources.
                self.assertTrue(asset.startswith(('data:', 'https://bollinmore-hermes.github.io/ai-field-notes/')) or asset in ('style.css', 'reader.css'))


if __name__=='__main__':
    unittest.main(verbosity=2)
