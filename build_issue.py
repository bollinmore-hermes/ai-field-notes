"""Render a beginner-first morning brief plus the unabridged technical report."""
import html
import json
import re
from build import ROOT, BASE_URL, inline, render_markdown

ISSUE = 'issues/2026-12-03/'
TITLE = 'Lean、Vercel／Supabase／PostHog／Stripe 工具鏈、PE／Authenticode 簽章'
BEGINNER_TITLE = '12/3 新手早報：Lean、網站四工具與檔案數位簽章'


def article(text, ids):
    tables = []
    def table(match):
        rows = [r.strip().strip('|').split('|') for r in match.group().strip().splitlines()]
        head = rows.pop(0)
        rows.pop(0)
        def cells(row, tag):
            return '<tr>' + ''.join('<' + tag + '>' + inline(c.strip(), ids) + '</' + tag + '>' for c in row) + '</tr>'
        tables.append('<div class="table-scroll"><table><thead>' + cells(head, 'th') + '</thead><tbody>' + ''.join(cells(r, 'td') for r in rows) + '</tbody></table></div>')
        return '\nTABLEPLACEHOLDER' + str(len(tables)-1) + '\n'
    text = re.sub(r'(?m)^\|[^\n]+\n\|[-: |]+\n(?:\|[^\n]+\n)+', table, text)
    body, toc = render_markdown(text, ids)
    for i, rendered in enumerate(tables):
        body = body.replace('<p>TABLEPLACEHOLDER' + str(i) + '</p>', rendered)
    return body, toc


def shell(title, body, prefix, canonical, audience='technical'):
    extra_style = f'<link rel="stylesheet" href="{prefix}reader.css">' if audience != 'technical' else ''
    return f'''<!doctype html>
<html lang="zh-Hant"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><meta name="color-scheme" content="light dark"><meta name="referrer" content="no-referrer"><meta name="description" content="Lean、網站工具與數位簽章：先從用途和例子理解，再選讀技術細節。"><meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'self'; img-src data:; base-uri 'none'; form-action 'none'"><title>{html.escape(title)} | AI Field Notes</title><link rel="canonical" href="{canonical}"><link rel="icon" href="data:,"><link rel="stylesheet" href="{prefix}style.css">{extra_style}</head><body class="reader-{audience}"><a class="skip" href="#article">跳到文章</a><header class="masthead"><a class="brand" href="{prefix}index.html">AI FIELD NOTES<span>技術早報</span></a><span class="issue">2026.12.03</span></header>{body}<footer><a href="{prefix}index.html">歷期入口</a><p>先讀白話主文，再選讀進階研究。閱讀頁無 JavaScript、追蹤或推論請求。</p></footer></body></html>\n'''


def render_technical(d, sources, ids):
    text = (d/'report.md').read_text(encoding='utf-8')
    if set(re.findall(r'\[([LSP]\d{2})\]', text)) != ids:
        raise ValueError('Technical citation mismatch')
    body, toc = article(text, ids)
    refs = ''.join(
        f'<li id="{s["id"]}"><span class="source-id">{s["id"]}</span><div><a href="{html.escape(s["url"], quote=True)}" rel="noreferrer">{html.escape(s["title"])}</a><p>{html.escape(s["kind"])} · 擷取於 2026-12-02／03；版本與限制見正文</p></div></li>'
        for s in sources
    )
    nav = ''.join(f'<a href="#{anchor}">{html.escape(title)}</a>' for anchor, title in toc)
    attachments = '''<section class="attachments" id="attachments"><h2>自有實驗附件</h2><p>合成 CMS／PE 與 SQLite 機制模型，不是 WinVerifyTrust、UEFI 或四服務真整合。</p><ul><li><a href="probe_phase2.py" download>Python 實驗程式</a></li><li><a href="results.json">結果與 Lean 實際診斷 JSON</a></li><li><a href="lean-exact-tested.lean" download>Lean 實際測試原始碼（含故意失敗案例）</a></li></ul></section>'''
    full = f'''<main><section class="hero"><div class="eyebrow">2026 年 12 月 3 日 · 進階研究（選讀）</div><h1>{TITLE}</h1><p class="dek">這是完整技術研究。第一次接觸這些主題，請先讀新手早報；本頁保留規範、程式與實驗限制。</p><nav class="page-links" aria-label="閱讀版本"><a href="index.html">先讀新手早報</a><a href="technical.html" aria-current="page">進階研究</a><a href="../../index.html">歷期入口</a><a href="report.md">進階 Markdown 原文</a><a href="#attachments">實驗附件</a></nav></section><div class="layout"><aside><details open><summary>研究目錄</summary><nav aria-label="研究章節">{nav}<a href="#sources">來源</a><a href="#attachments">附件</a></nav></details><p class="aside-note">實驗邊界<br>Lean：小型遠端診斷<br>SaaS：合成機制模型<br>PE：平台行為仍有缺口</p></aside><article id="article">{body}<section class="sources" id="sources"><h2>來源與查核依據</h2><p>每節引用對應本期來源；UEFI 403 來源未列為已讀證據。</p><ol>{refs}</ol><a href="sources.json">完整來源與版本資料</a></section>{attachments}</article></div></main>'''
    (d/'technical.html').write_text(shell(TITLE+'：進階研究', full, '../../', BASE_URL+ISSUE+'technical.html'), encoding='utf-8')
    return len(toc)


def render_beginner(d, sources, ids):
    text = (d/'beginner.md').read_text(encoding='utf-8')
    body, toc = article(text, ids)
    if '```' in text or re.search(r'(?m)^\|', text):
        raise ValueError('Beginner brief must not require code or technical tables')
    groups = json.loads((d/'reading-sources.json').read_text(encoding='utf-8'))
    by_id = {s['id']: s for s in sources}
    selected = set()
    reference_groups = []
    for group in groups:
        entries = []
        for sid, label in group['sources'].items():
            if sid not in ids or sid in selected:
                raise ValueError('Invalid or duplicate reading source ' + sid)
            selected.add(sid)
            entries.append(f'<li id="{sid}"><a href="{html.escape(by_id[sid]["url"], quote=True)}" rel="noreferrer">{html.escape(label)}</a></li>')
        reference_groups.append('<h3>'+html.escape(group['topic'])+'</h3><ul>'+''.join(entries)+'</ul>')
    optional = '''<details class="optional-reading" id="sources"><summary>想查原始資料？展開來源與延伸閱讀</summary><p>這裡列出主文相關的官方資料。不必先讀完來源，才能理解早報。</p>''' + ''.join(reference_groups) + '''<p><a href="technical.html#sources">查看進階研究的完整引用與版本</a></p></details><details class="optional-reading" id="attachments"><summary>想知道怎麼驗證？展開研究方法與實驗</summary><p>研究包含 Lean 小題診斷、合成付款通知測試，以及部分合成簽章檢查；不是四服務真整合，也未完成 Windows／UEFI 平台驗證。</p><p><a href="technical.html#attachments">前往完整方法、程式與實際結果</a></p></details>'''
    nav = ''.join(f'<a href="#{anchor}">{html.escape(title)}</a>' for anchor, title in toc)
    full = f'''<main><section class="hero"><div class="eyebrow">2026 年 12 月 3 日 · 新手早報</div><h1>Lean、網站四工具<br>與檔案數位簽章</h1><p class="dek">AI 的證明可信嗎？Vercel、Supabase、PostHog、Stripe 怎麼合作？檔案簽章又在保護什麼？</p><nav class="page-links" aria-label="閱讀版本"><a href="#article" aria-current="page">開始閱讀</a><a href="technical.html">進階研究（選讀）</a><a href="../../index.html">歷期入口</a></nav><p class="reading-note">約 5–10 分鐘 · 從用途和例子開始，不必先懂數學證明、網站架構或密碼學。</p></section><div class="layout"><aside><details><summary>想跳讀？展開主題目錄</summary><nav aria-label="早報章節">{nav}<a href="#sources">來源與延伸閱讀</a></nav></details><p class="aside-note">主文先建立觀念。<br>程式、實驗與規範細節<br>都在進階研究，按需選讀。</p></aside><article id="article" aria-label="新手早報正文">{body}{optional}<p class="edition-note">原研究於 12/2 夜間至 12/3 凌晨執行；本篇於 12/3 改寫為新手版，沒有新增平台實測。<a href="beginner.md">下載白話 Markdown 原文</a></p></article></div></main>'''
    (d/'index.html').write_text(shell(BEGINNER_TITLE, full, '../../', BASE_URL+ISSUE, 'beginner'), encoding='utf-8')
    return len(toc), len(selected)


def build_latest():
    d = ROOT/ISSUE
    sources = json.loads((d/'sources.json').read_text(encoding='utf-8'))
    ids = {s['id'] for s in sources}
    technical_sections = render_technical(d, sources, ids)
    beginner_sections, reading_source_count = render_beginner(d, sources, ids)
    home = f'''<main><section class="hero"><div class="eyebrow">最新一期 · 2026.12.03 · 新手早報</div><h1>Lean、網站四工具<br>與檔案數位簽章</h1><p class="dek">Lean、Vercel／Supabase／PostHog／Stripe，以及 PE／Authenticode 檔案數位簽章。從用途和例子開始，不需要先懂技術名詞。</p><nav class="page-links" aria-label="最新早報"><a href="{ISSUE}">閱讀 12/3 新手早報 →</a><a href="{ISSUE}technical.html">12/3 進階研究（選讀）</a></nav></section><article id="article"><h2>這期會回答什麼？</h2><ul><li><strong>Lean：</strong>AI 寫出證明後，電腦能幫忙檢查什麼？</li><li><strong>網站四工具：</strong>從會員登入、收款到使用行為，各由誰負責？</li><li><strong>數位簽章：</strong>檔案沒有被改過，為什麼還不代表程式一定安全？</li></ul><p><a href="{ISSUE}">先讀白話早報，不必從技術規範讀起</a></p><h2>歷期文章</h2><p><a href="deep-research.html">2026/12/2：離線 AI、LoRA、WebGPU、WebNN、Diffusers 與額度優化深度研究</a></p><p><a href="intro.html">12/2 入門速讀</a></p></article></main>'''
    (ROOT/'index.html').write_text(shell('新手技術早報｜Lean、網站四工具與檔案數位簽章', home, '', BASE_URL, 'home'), encoding='utf-8')
    return {'outputs':['index.html', ISSUE+'index.html', ISSUE+'technical.html'], 'beginner_sections':beginner_sections, 'technical_sections':technical_sections, 'reading_sources':reading_source_count, 'technical_sources':len(sources)}
