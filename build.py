#!/usr/bin/env python3
"""Build the static morning brief using only Python's standard library."""
from pathlib import Path
import html
import json
import re

ROOT = Path(__file__).resolve().parent
ISSUE = '2026-12-02'
SOURCES = json.loads((ROOT / 'sources.json').read_text(encoding='utf-8'))
SOURCE_IDS = {s['id'] for s in SOURCES}


def inline(text):
    parts = re.split(r'(`[^`]+`)', text)
    result = []
    for part in parts:
        if part.startswith('`') and part.endswith('`'):
            result.append('<code>' + html.escape(part[1:-1]) + '</code>')
            continue
        part = html.escape(part)
        part = re.sub(r'\*\*(.+?)\*\*', r'<strong>\1</strong>', part)
        def cite(match):
            sid = match.group(1)
            if sid not in SOURCE_IDS:
                raise ValueError('Unknown source ' + sid)
            return f'<a class="cite" href="#{sid}" aria-label="來源 {sid}">[{sid}]</a>'
        part = re.sub(r'\[(S\d{2})\]', cite, part)
        result.append(part)
    return ''.join(result)


def render_markdown(text):
    out, toc, paragraph = [], [], []
    in_list = False
    code = None
    heading_count = 0
    def flush():
        nonlocal in_list
        if paragraph:
            out.append('<p>' + inline(' '.join(paragraph)) + '</p>')
            paragraph.clear()
        if in_list:
            out.append('</ul>')
            in_list = False
    for line in text.splitlines():
        if line.startswith('```'):
            flush()
            if code is None:
                code = []
            else:
                out.append('<pre><code>' + html.escape('\n'.join(code)) + '</code></pre>')
                code = None
            continue
        if code is not None:
            code.append(line)
            continue
        if not line.strip():
            flush()
        elif line.startswith('# '):
            flush()  # Page template owns the h1.
        elif line.startswith('## '):
            flush()
            heading_count += 1
            anchor = f'section-{heading_count:02d}'
            title = line[3:]
            toc.append((anchor, title))
            out.append(f'<h2 id="{anchor}">{inline(title)}</h2>')
        elif line.startswith('### '):
            flush()
            out.append('<h3>' + inline(line[4:]) + '</h3>')
        elif line.startswith('> '):
            flush()
            out.append('<blockquote><p>' + inline(line[2:]) + '</p></blockquote>')
        elif line.startswith('- '):
            if paragraph:
                flush()
            if not in_list:
                out.append('<ul>')
                in_list = True
            out.append('<li>' + inline(line[2:]) + '</li>')
        else:
            if in_list:
                flush()
            paragraph.append(line)
    flush()
    if code is not None:
        raise ValueError('Unclosed code fence')
    return '\n'.join(out), toc


def build():
    article = (ROOT / 'article.md').read_text(encoding='utf-8')
    body, toc = render_markdown(article)
    navigation = ''.join(f'<a href="#{anchor}">{html.escape(title)}</a>' for anchor, title in toc)
    references = ''.join(
        f'<li id="{s["id"]}"><span class="source-id">{s["id"]}</span>'
        f'<div><a href="{html.escape(s["url"], quote=True)}" rel="noreferrer">{html.escape(s["title"])}</a>'
        f'<p>{html.escape(s["kind"])} · {html.escape(s["supports"])}</p></div></li>'
        for s in SOURCES
    )
    page = '''<!doctype html>
<html lang="zh-Hant">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="color-scheme" content="light dark">
<meta name="description" content="一份有一手來源的 AI 技術早報：離線模型、LoRA、WebGPU、WebNN、Diffusers，以及務實的額度節流方法。">
<meta name="referrer" content="no-referrer">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'self'; img-src data:; base-uri 'none'; form-action 'none'">
<title>AI 技術早報 · 2026.12.02 | AI Field Notes</title>
<link rel="icon" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 64 64'%3E%3Crect width='64' height='64' rx='14' fill='%231b514b'/%3E%3Ctext x='32' y='44' font-size='40' text-anchor='middle' fill='%23fff'%3E早%3C/text%3E%3C/svg%3E">
<link rel="stylesheet" href="style.css">
</head>
<body>
<a class="skip" href="#article">跳到文章</a>
<header class="masthead"><a class="brand" href="./">AI FIELD NOTES<span>技術觀察室</span></a><span class="issue">MORNING BRIEF · ISSUE 001</span></header>
<main>
<section class="hero" aria-labelledby="title">
<div class="eyebrow"><span class="dot"></span>2026.12.02 · 星期三早報</div>
<h1 id="title">把模型留在本機，<br>把額度留給<span>難題。</span></h1>
<p class="dek">從同事口中的五個關鍵詞出發，看懂 AI 如何訓練、如何在網頁執行，以及真正值得先做的節流方法。</p>
<div class="chips"><span>離線模型</span><span>LoRA / QLoRA</span><span>WebGPU</span><span>WebNN</span><span>Diffusers?</span></div>
<div class="hero-meta"><span>5 分鐘掌握重點 · 深入閱讀按需展開</span><span>17 個一手來源 · 無模型下載 · 無付費 API</span></div>
</section>
<div class="layout">
<aside><details open><summary>本期目錄</summary><nav aria-label="文章章節">__NAV__<a href="#sources">一手來源與查核依據</a></nav></details><div class="aside-note">閱讀提醒<br>「diffuser」原意未確認。<br>建議不是實測；草案不是<br>裝置相容性保證。</div></aside>
<article id="article" aria-label="AI 技術早報全文">__BODY__
<section class="sources" id="sources"><h2>一手來源與查核依據</h2><p>下列 17 項均為原始論文、標準組織或工具／供應商官方文件。研究查閱於 2026 年 12 月 1 日夜間（UTC+8）。動態文件日後可能更新；固定版本以標題說明為準。</p><ol>__REFERENCES__</ol></section>
</article>
</div>
<section class="closing"><p class="eyebrow">TAKEAWAY</p><h2>不是先訓練一個模型。<br>是先找出一個值得交給它的任務。</h2><a href="#title">回到頁首 ↑</a></section>
</main>
<footer><span>AI FIELD NOTES · 研究與建議皆保留邊界</span><div><a href="article.md">Markdown 原文</a><a href="sources.json">來源清單</a><a href="https://github.com/bollinmore-hermes/ai-field-notes" rel="noreferrer">GitHub</a></div><p>本頁為靜態內容，沒有 JavaScript、追蹤碼、外部字型或推論請求；網站託管仍由 GitHub Pages 提供。</p></footer>
</body>
</html>
'''
    page = page.replace('__NAV__', navigation).replace('__BODY__', body).replace('__REFERENCES__', references)
    (ROOT / 'index.html').write_text(page, encoding='utf-8')
    print(json.dumps({'output': 'index.html', 'bytes': len(page.encode()), 'sections': len(toc), 'sources': len(SOURCES)}, ensure_ascii=False))


if __name__ == '__main__':
    build()
