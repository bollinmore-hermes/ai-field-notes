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
        if tag == 'link':
            self.assets.append(attrs.get('href', ''))

class SiteTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.page = (ROOT/'index.html').read_text(encoding='utf-8')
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

if __name__=='__main__':
    unittest.main(verbosity=2)
