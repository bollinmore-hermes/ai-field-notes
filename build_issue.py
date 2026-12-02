"""Deterministic issue rendering; publication data is separate from private research."""
from pathlib import Path
import html,json,re
from build import ROOT,BASE_URL,inline,render_markdown
ISSUE='issues/2026-12-03/'
TITLE='Lean、Vercel／Supabase／PostHog／Stripe 工具鏈、PE／Authenticode 簽章'

def article(text,ids):
    # Convert Markdown tables before the shared renderer; preserve unique section ids.
    tables=[]
    def table(m):
        rows=[r.strip().strip('|').split('|') for r in m.group().strip().splitlines()]
        head=rows.pop(0); rows.pop(0)
        cells=lambda row,tag: '<tr>'+''.join('<'+tag+'>'+inline(c.strip(),ids)+'</'+tag+'>' for c in row)+'</tr>'
        tables.append('<div class="table-scroll"><table><thead>'+cells(head,'th')+'</thead><tbody>'+''.join(cells(r,'td') for r in rows)+'</tbody></table></div>')
        return '\nTABLEPLACEHOLDER'+str(len(tables)-1)+'\n'
    text=re.sub(r'(?m)^\|[^\n]+\n\|[-: |]+\n(?:\|[^\n]+\n)+',table,text)
    body,toc=render_markdown(text,ids)
    for i,t in enumerate(tables): body=body.replace('<p>TABLEPLACEHOLDER'+str(i)+'</p>',t)
    return body,toc

def shell(title,body,prefix,canonical):
    return f'''<!doctype html>
<html lang="zh-Hant"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><meta name="color-scheme" content="light dark"><meta name="referrer" content="no-referrer"><meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'self'; img-src data:; base-uri 'none'; form-action 'none'"><title>{html.escape(title)} | AI Field Notes</title><link rel="canonical" href="{canonical}"><link rel="icon" href="data:,"><link rel="stylesheet" href="{prefix}style.css"></head><body><a class="skip" href="#article">跳到文章</a><header class="masthead"><a class="brand" href="{prefix}index.html">AI FIELD NOTES<span>技術研究早報</span></a><span class="issue">2026.12.03</span></header>{body}<footer><a href="{prefix}index.html">歷期入口</a><p>閱讀頁不執行 JavaScript、追蹤或推論；實驗只作下載附件。研究結論與實作／平台驗收分開。</p></footer></body></html>\n'''

def build_latest():
    d=ROOT/ISSUE
    sources=json.loads((d/'sources.json').read_text())
    ids={s['id'] for s in sources}; text=(d/'report.md').read_text()
    if set(re.findall(r'\[([LSP]\d{2})\]',text)) != ids: raise ValueError('Issue citation mismatch')
    body,toc=article(text,ids)
    refs=''.join(f'<li id="{s["id"]}"><span class="source-id">{s["id"]}</span><div><a href="{html.escape(s["url"],quote=True)}" rel="noreferrer">{html.escape(s["title"])}</a><p>{html.escape(s["kind"])} · 擷取於 2026-12-02／03；版本與限制見正文</p></div></li>' for s in sources)
    nav=''.join(f'<a href="#{anchor}">{html.escape(t)}</a>' for anchor,t in toc)
    attachments='''<section class="attachments" id="attachments"><h2>自有實驗附件</h2><p>合成 CMS／PE 與 SQLite 機制模型，不是 WinVerifyTrust、UEFI 或四服務真整合。</p><ul><li><a href="probe_phase2.py" download>Python 實驗程式</a></li><li><a href="results.json">結果與 Lean 實際診斷 JSON</a></li><li><a href="lean-exact-tested.lean" download>Lean 實際測試原始碼（含故意失敗案例）</a></li></ul></section>'''
    full=f'''<main><section class="hero"><div class="eyebrow">2026 年 12 月 3 日 · 深度技術早報</div><h1>{TITLE}</h1><p class="dek">從 proof term、租戶授權與可靠計費，到 image digest、OID 與 DER signedAttrs：機制、反例及採用／停止條件。</p><nav class="page-links" aria-label="閱讀版本"><a href="../../index.html">歷期入口</a><a href="../../deep-research.html">12/2 深度研究</a><a href="../../intro.html">12/2 入門速讀</a><a href="report.md">Markdown 原文</a><a href="#attachments">實驗附件</a></nav></section><div class="layout"><aside><details open><summary>文章目錄</summary><nav>{nav}<a href="#sources">來源</a><a href="#attachments">附件</a></nav></details><p class="aside-note">實驗邊界<br>Lean：小型遠端診斷<br>SaaS：合成機制模型<br>PE：平台行為仍有缺口</p></aside><article id="article">{body}<section class="sources" id="sources"><h2>來源與查核依據</h2><p>每節的 L／S／P 引用只對應本期來源；不與 12/2 的 S／R 命名空間混用。UEFI 403 來源未列為已讀證據。</p><ol>{refs}</ol><a href="sources.json">來源與快取文字 hash metadata</a></section>{attachments}</article></div></main>'''
    (d/'index.html').write_text(shell(TITLE+'：技術研究早報',full,'../../',BASE_URL+ISSUE))
    home=f'''<main><section class="hero"><div class="eyebrow">最新一期 · 2026.12.03</div><h1>技術研究早報</h1><p class="dek">{TITLE}</p><nav class="page-links"><a href="{ISSUE}">閱讀 12/3 技術早報 →</a><a href="deep-research.html">12/2 深度研究</a><a href="intro.html">12/2 入門速讀</a></nav></section><article id="article"><h2>12/3：機制、反例與驗證邊界</h2><ul><li>Lean：kernel、sorry、公理與 native evaluation 的版本差異；真實小例子診斷。</li><li>Vercel／Supabase／PostHog／Stripe：多租戶 RLS、durable webhook inbox、三種冪等與 reconciliation。</li><li>PE／Authenticode：image／content／attributes 三層 digest、DER 與 OID；平台及特殊布局仍待驗證。</li></ul><p><a href="{ISSUE}">進入完整報告與自有實驗附件</a></p><h2>歷期文章</h2><p><a href="deep-research.html">2026/12/2：離線 AI、LoRA、WebGPU、WebNN、Diffusers 與額度優化深度研究</a></p><p><a href="intro.html">保留版本：12/2 入門速讀</a></p></article></main>'''
    (ROOT/'index.html').write_text(shell('技術研究早報｜'+TITLE,home,'',BASE_URL))
    return {'outputs':['index.html',ISSUE+'index.html'],'sections':len(toc),'sources':len(sources)}
