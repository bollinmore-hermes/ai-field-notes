"""Render the Dec 8 issue with shared Markdown/CSS; preserve archived bytes."""
import html
import json
import re
from build import ROOT, BASE_URL, render_markdown
from build_current import STYLE


def normalized(text):
    result=[];fenced=False
    for line in text.splitlines():
        if line.startswith('```'):fenced=not fenced
        if not fenced and re.match(r'^\d+\. ',line):line='- '+line
        result.append(line)
    return '\n'.join(result)


def shell(title,body,canonical):
    return '<!doctype html><html lang="zh-Hant"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="referrer" content="no-referrer"><meta http-equiv="Content-Security-Policy" content="default-src \'none\'; style-src \'unsafe-inline\'; img-src data:; base-uri \'none\'; form-action \'none\'"><link rel="icon" href="data:,"><link rel="canonical" href="'+html.escape(canonical,quote=True)+'"><title>'+html.escape(title)+' | AI Field Notes</title><style>'+STYLE+'</style></head><body><main>'+body+'</main></body></html>\n'


def issue_page(markdown,sources,metadata,advanced):
    ids={s['id'] for s in sources}
    if len(ids)!=len(sources) or not set(re.findall(r'\[(R\d{2})\]',markdown))<=ids:raise ValueError('Citation mismatch')
    body,toc=render_markdown(normalized(markdown),ids)
    if not advanced:body=re.sub(r'(?<=>)\[R(\d{2})\](?=</a>)',lambda m:'['+str(int(m.group(1)))+']',body)
    title=markdown.splitlines()[0].removeprefix('# ')
    nav='<nav aria-label="閱讀版本"><a href="index.html">新手正文</a><a href="technical.html">進階證據</a><a href="../../index.html">歷期入口</a><a href="#article">開始閱讀</a></nav>'
    contents='<details id="contents"><summary>文章目錄（選讀）</summary><nav>'+''.join('<a href="#'+anchor+'">'+html.escape(label)+'</a>' for anchor,label in toc)+'</nav></details>'
    refs=''.join('<li id="'+s['id']+'"><strong>'+s['id']+'</strong> <a rel="noreferrer" href="'+html.escape(s['url'],quote=True)+'">'+html.escape(s['title'])+'</a><small>'+html.escape(s['supports'])+'</small><small>來源快照 SHA-256：'+s['cache_sha256']+'</small></li>' for s in sources)
    reference_section='<details id="sources"><summary>來源與查核依據（選讀）</summary><p class="meta">17 項一手引用；包含規範與實作的不同版本快照，不以引用數取代研究品質。第三方來源全文不隨文章散布。</p><ol class="source-list">'+refs+'</ol></details>'
    attachments='<details id="attachments"><summary>實驗、方法與附件（選讀）</summary><p>20 項合成數值／格式測試；3 組 WebGPU 矩陣、96 個輸出。不是 WebNN、NPU、語言模型品質或效能驗收。閱讀頁不執行程式；GPU 示範要另開頁面並主動按下按鈕。</p><ul><li><a href="reproduce.md">重現條件與步驟</a></li><li><a href="gpu-demo.html">選擇性 WebGPU 示範</a></li><li><a href="numeric-results.json">20 項數值測試結果</a></li><li><a href="gpu-results-attempt1.json">96 個 GPU 實測輸出</a></li><li><a href="activation-counterexample.json">權重 MSE 反例</a></li><li><a href="reading-sources.json">完整來源版本與 hash</a></li><li><a href="int4_lab.py" download>自有 Python 實驗程式</a></li><li><a href="gpu_int4_lab.js" download>自有 WebGPU 程式</a></li></ul></details>'
    status='<p class="status">技術早報｜2026-12-08｜'+('進階證據' if advanced else '新手正文')+'</p>'
    footer='<footer><nav><a href="index.html">新手正文</a><a href="technical.html">進階證據</a><a href="'+('technical.md' if advanced else 'beginner.md')+'">Markdown 原文</a><a href="../../index.html">歷期入口</a></nav><p class="meta">研究於 2026-12-07 夜間；閱讀頁無 JavaScript、外部字型或分析追蹤。小型 GPU 實驗不是 NPU 或模型效能驗收。</p></footer>'
    return shell(title,status+nav+'<h1>'+html.escape(title)+'</h1>'+contents+'<article id="article">'+body+'</article>'+reference_section+attachments+footer,BASE_URL+metadata['path']+('technical.html' if advanced else ''))


def homepage(metadata):
    issue=metadata['path']
    body='<p class="status">AI Field Notes｜最新一期 2026.12.08｜新手早報</p><h1>NPU、INT4 對稱量化與 WebNN</h1><p>模型縮小後，究竟在哪裡算？從壓縮刻度、資料封裝到瀏覽器與硬體路徑，分清楚「變小」「能跑」與「NPU 真的在工作」。</p><nav aria-label="最新早報"><a href="'+issue+'">閱讀 12/8 新手早報 →</a><a href="'+issue+'technical.html">進階證據（選讀）</a></nav><article id="article"><h2>這期會回答什麼？</h2><ul><li>為什麼特定 NPU 工具鏈要求對稱 4-bit，而不是所有加速器都接受同一個檔案？</li><li>INT4 為什麼不保證四倍省記憶體，甚至可能被讀錯正負號？</li><li>標準、瀏覽器與模型工具的版本不同，會影響什麼？</li><li>成功算出 96 個 GPU 輸出，為什麼仍不能宣稱 NPU 或模型效能驗收？</li></ul><p>正文先講情境與用途；公式、版本差異和實驗放在進階頁。17 項一手引用、20 項合成測試與 3 組實際 WebGPU 計算；沒有冒稱真實語言模型或 NPU benchmark。</p><h2>歷期文章</h2><ul><li><span>2026.12.07</span>：<a href="issues/2026-12-07/">System One／Jev、X25519MLKEM768、PostHog、Mac MLX／LoRA 與 PE／Authenticode</a> · <a href="issues/2026-12-07/technical.html">進階證據</a></li><li><span>2026.12.03</span>：<a href="issues/2026-12-03/">Lean、Vercel／Supabase／PostHog／Stripe 與 PE／Authenticode</a> · <a href="issues/2026-12-03/technical.html">進階研究</a></li><li><span>2026.12.02</span>：<a href="deep-research.html">離線 AI、LoRA、WebGPU、WebNN、Diffusers 與額度優化</a> · <a href="intro.html">入門速讀</a></li></ul></article><footer><p class="meta">閱讀入口與正文不執行 JavaScript，不載入外部字型或分析追蹤。實驗示範另頁、主動啟動；網站託管由 GitHub Pages 提供。</p></footer>'
    text=shell(metadata['title']+'｜新手技術早報',body,BASE_URL)
    text=text.replace("style-src 'unsafe-inline'", "style-src 'self' 'unsafe-inline'")
    return text.replace('</head>', '<link rel="stylesheet" href="reader.css"></head>')


def build(metadata,directory):
    if metadata['date']!='2026-12-08' or metadata['path']!='issues/2026-12-08/':raise ValueError('Wrong issue')
    sources=json.loads((directory/'reading-sources.json').read_text(encoding='utf-8'))
    outputs={ROOT/'index.html':homepage(metadata)}
    for name,advanced in [('index.html',False),('technical.html',True)]:
        md=(directory/('technical.md' if advanced else 'beginner.md')).read_text(encoding='utf-8')
        outputs[directory/name]=issue_page(md,sources,metadata,advanced)
    for target,text in outputs.items():
        if any(s in text for s in ('尚未發布','尚未公開發布','本機研究稿','/Users/','personal:task-')):raise ValueError('Private or stale material')
        target.write_text(text,encoding='utf-8')
    return {'issue':metadata['date'],'outputs':[str(p.relative_to(ROOT)) for p in outputs],'references':len(sources),'primary_references':sum(s['primary'] for s in sources)}
