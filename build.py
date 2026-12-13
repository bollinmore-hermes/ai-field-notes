#!/usr/bin/env python3
"""Build the deep research homepage and preserved introductory article."""
from pathlib import Path
import html
import json
import re

ROOT = Path(__file__).resolve().parent
BASE_URL = 'https://bollinmore-hermes.github.io/ai-field-notes/'


def inline(text, source_ids):
    result = []
    for part in re.split(r'(`[^`]+`)', text):
        if part.startswith('`') and part.endswith('`'):
            result.append('<code>' + html.escape(part[1:-1]) + '</code>')
            continue
        part = re.sub(r'\*\*(.+?)\*\*', r'<strong>\1</strong>', html.escape(part))
        def cite(match):
            sid = match.group(1)
            if sid not in source_ids:
                raise ValueError('Unknown source: ' + sid)
            return f'<a class="cite" href="#{sid}" aria-label="來源 {sid}">[{sid}]</a>'
        result.append(re.sub(r'\[([LSRP]\d{2})\]', cite, part))
    return ''.join(result)


def render_markdown(text, source_ids):
    out, toc, paragraph = [], [], []
    listing, code = False, None
    fmt = lambda text: inline(text, source_ids)
    def flush():
        nonlocal listing
        if paragraph:
            out.append('<p>' + fmt(' '.join(paragraph)) + '</p>')
            paragraph.clear()
        if listing:
            out.append('</ul>')
            listing = False
    for line in text.splitlines():
        if line.startswith('```'):
            flush()
            if code is None:
                code = []
            else:
                out.append('<pre><code>' + html.escape('\n'.join(code)) + '</code></pre>')
                code = None
        elif code is not None:
            code.append(line)
        elif not line.strip():
            flush()
        elif line.startswith('# '):
            flush()
        elif line.startswith('## '):
            flush()
            anchor, title = f'section-{len(toc)+1:02d}', line[3:]
            toc.append((anchor, title))
            out.append(f'<h2 id="{anchor}">{fmt(title)}</h2>')
        elif line.startswith('### '):
            flush()
            out.append('<h3>' + fmt(line[4:]) + '</h3>')
        elif line.startswith('> '):
            flush()
            out.append('<blockquote><p>' + fmt(line[2:]) + '</p></blockquote>')
        elif line.startswith('- '):
            if paragraph:
                flush()
            if not listing:
                out.append('<ul>')
                listing = True
            out.append('<li>' + fmt(line[2:]) + '</li>')
        else:
            if listing:
                flush()
            paragraph.append(line)
    flush()
    if code is not None:
        raise ValueError('Unclosed code fence')
    return '\n'.join(out), toc


def build_page(deep):
    md_name = 'deep-research.md' if deep else 'article.md'
    source_name = 'deep-sources.json' if deep else 'sources.json'
    sources = json.loads((ROOT / source_name).read_text(encoding='utf-8'))
    source_ids = {s['id'] for s in sources}
    text = (ROOT / md_name).read_text(encoding='utf-8')
    cited = set(re.findall(r'\[([SR]\d{2})\]', text))
    if cited != source_ids:
        raise ValueError(f'Citation mismatch: {cited ^ source_ids}')
    body, toc = render_markdown(text, source_ids)
    title = ('離線 AI 與瀏覽器推論深度研究：LoRA、WebGPU、WebNN、Diffusers 與額度優化'
             if deep else 'AI 技術入門速讀：離線模型、LoRA、WebGPU、WebNN、Diffusers 與額度優化')
    heading = '離線 AI、LoRA 與<br>瀏覽器推論深度研究' if deep else 'AI 技術入門速讀'
    subtitle = ('WebGPU、WebNN、Diffusers 與額度優化：從技術機制、文獻分歧到小型實驗，釐清怎麼用、何時不該用。'
                if deep else '離線模型、LoRA、WebGPU、WebNN、Diffusers 與額度優化的名詞概覽。完整比較與驗證請閱讀深度研究。')
    nav = ''.join(f'<a href="#{i}">{html.escape(t)}</a>' for i, t in toc)
    references = ''.join(
        f'<li id="{s["id"]}"><span class="source-id">{s["id"]}</span><div>'
        f'<a href="{html.escape(s["url"], quote=True)}" rel="noreferrer">{html.escape(s["title"])}</a>'
        f'<p>{html.escape(s.get("kind", "一手來源"))}'
        f'{" · " + html.escape(s["supports"]) if s.get("supports") else ""}</p></div></li>'
        for s in sources
    )
    extras = ('<section class="attachments" id="attachments"><h2>可重現實驗與附件</h2>'
              '<p>下列為本次實際輸出與程式；矩陣實驗及 WebGPU 計算驗證不等於完整 LLM 模型效能測試。</p><ul>'
              '<li><a href="research-evidence.zip" download>下載實驗證據包 ZIP</a></li>'
              '<li><a href="experiments/run_experiments_stdlib.py">純 Python 數值實驗程式</a> · <a href="experiments/numerical-results.json">結果 JSON</a></li>'
              '<li><a href="experiments/webgpu-smoke.js">WebGPU 計算驗證程式</a> · <a href="experiments/webgpu-results.json">結果 JSON</a></li>'
              '</ul></section>') if deep else ''
    label = '深度研究' if deep else '入門速讀'
    read_date = '2026 年 12 月 2 日上午' if deep else '2026 年 12 月 1 日夜間'
    canonical = BASE_URL + ('deep-research.html' if deep else 'intro.html')
    intro_notice = '' if deep else '<blockquote><p>這是保留的入門概覽，不是完整研究。<a href="deep-research.html">前往深度研究：比較、文獻分歧與實際驗證 →</a></p></blockquote>'
    page = f'''<!doctype html>
<html lang="zh-Hant"><head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="color-scheme" content="light dark"><meta name="description" content="{html.escape(subtitle, quote=True)}">
<meta name="referrer" content="no-referrer"><meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'self'; img-src data:; base-uri 'none'; form-action 'none'">
<title>{html.escape(title)} | AI Field Notes</title><link rel="canonical" href="{canonical}">
<link rel="icon" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 64 64'%3E%3Crect width='64' height='64' rx='14' fill='%231b514b'/%3E%3Ctext x='32' y='44' font-size='40' text-anchor='middle' fill='%23fff'%3E研%3C/text%3E%3C/svg%3E"><link rel="stylesheet" href="style.css">
</head><body><a class="skip" href="#article">跳到文章</a>
<header class="masthead"><a class="brand" href="./">AI FIELD NOTES<span>技術觀察室</span></a><span class="issue">2026.12.02 · {label}</span></header>
<main><section class="hero" aria-labelledby="title"><div class="eyebrow"><span class="dot"></span>離線 AI · 模型適配 · 瀏覽器推論</div>
<h1 id="title">{heading}</h1><p class="dek">{html.escape(subtitle)}</p>
<nav class="page-links" aria-label="閱讀版本"><a href="./"{' aria-current="page"' if deep else ''}>深度研究</a><a href="intro.html"{' aria-current="page"' if not deep else ''}>入門速讀</a><a href="{md_name}">Markdown 原文</a>{'<a href="#attachments">實驗附件</a>' if deep else ''}</nav>
<div class="hero-meta"><span>機制與取捨 · 證據與限制分開標示</span><span>{len(sources)} 個一手來源 · 無模型下載 · 無付費 API</span></div></section>
<div class="layout"><aside><details open><summary>文章目錄</summary><nav aria-label="文章章節">{nav}<a href="#sources">一手來源</a>{'<a href="#attachments">實驗附件</a>' if deep else ''}</nav></details><div class="aside-note">閱讀提醒<br>「diffuser」原意未確認。<br>玩具驗證不是 LLM benchmark。<br>建議不等於已完成部署。</div></aside>
<article id="article" aria-label="{label}全文">{intro_notice}{body}
<section class="sources" id="sources"><h2>一手來源與查核依據</h2><p>{len(sources)} 項原始論文、官方文件及規範／設計紀錄。查閱於 {read_date}（UTC+8）；動態文件可能變更。</p><ol>{references}</ol></section>{extras}</article></div></main>
<footer><span>AI FIELD NOTES · {label} · 2026.12.02</span><div><a href="./">深度研究</a><a href="intro.html">入門速讀</a><a href="{source_name}">來源清單</a><a href="https://github.com/bollinmore-hermes/ai-field-notes" rel="noreferrer">GitHub</a></div><p>閱讀頁面無 JavaScript、外部字型、分析追蹤或推論請求；實驗程式僅以附件提供，不會自動執行。託管由 GitHub Pages 提供。</p></footer></body></html>
'''
    page = page.replace('href="./">深度研究', 'href="deep-research.html">深度研究')
    page = page.replace('aria-label="閱讀版本">', 'aria-label="閱讀版本"><a href="./">最新早報／歷期入口</a>')
    names = ('deep-research.html',) if deep else ('intro.html',)
    for name in names:
        (ROOT / name).write_text(page, encoding='utf-8')
    return {'outputs': names, 'sections': len(toc), 'sources': len(sources)}


def build():
    from build_issue import build_latest
    from build_current import build_current
    results = [build_page(True), build_page(False), build_latest(), build_current()]
    from build_weekly import build_weekly
    results.append(build_weekly())
    print(json.dumps(results, ensure_ascii=False))


if __name__ == '__main__':
    build()
