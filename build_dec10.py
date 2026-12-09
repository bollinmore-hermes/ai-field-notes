"""Dec 10 source-reviewed brief; shared renderer, no model/crypto probe execution."""
import html
import json
import re
from build import ROOT,BASE_URL,render_markdown
from build_dec8 import shell as shared_shell,normalized


def shell(title,body,canonical):
    text=shared_shell(title,body,canonical)
    return text.replace('</style>','h1{font-size:1.35rem;line-height:1.5}</style>')


def page(markdown,sources,metadata,advanced):
    ids={s['id'] for s in sources}
    if len(ids)!=len(sources) or not set(re.findall(r'\[(R\d{2})\]',markdown))<=ids:raise ValueError('Citation mismatch')
    body,toc=render_markdown(normalized(markdown),ids)
    if not advanced:body=re.sub(r'(?<=>)\[R(\d{2})\](?=</a>)',lambda m:'['+str(int(m.group(1)))+']',body)
    title=markdown.splitlines()[0].removeprefix('# ')
    nav='<nav aria-label="閱讀版本"><a href="index.html">新手正文</a><a href="technical.html">進階證據</a><a href="../../index.html">歷期入口</a><a href="#article">開始閱讀</a></nav>'
    outline='<details id="contents"><summary>文章目錄（選讀）</summary><nav>'+''.join('<a href="#'+anchor+'">'+html.escape(label)+'</a>' for anchor,label in toc)+'</nav></details>'
    refs=''.join('<li id="'+s['id']+'"><strong>'+s['id']+'</strong> <a rel="noreferrer" href="'+html.escape(s['url'],quote=True)+'">'+html.escape(s['title'])+'</a><small>'+html.escape(s['supports'])+'</small><small>來源快照 SHA-256：'+s['cache_sha256']+'</small></li>' for s in sources)
    sources_html='<details id="sources"><summary>來源與查核依據（選讀）</summary><p class="meta">'+str(len(sources))+' 項一手引用，部分標準另列發布狀態頁；不是相同數量的獨立實驗。來源全文快取不公開。</p><ol class="source-list">'+refs+'</ol></details>'
    methods='<details id="attachments"><summary>方法、環境盤點與未驗收項目（選讀）</summary><p>本輪為文件查核與只讀環境盤點。沒有執行 ONNX 模型推論、OpenVINO GenAI、密碼運算或新 TLS 握手；沒有模型／密碼測試通過數。規範行為不當成本機結果，前期實驗也不重算。</p><ul><li><a href="methods.md">方法與驗收界線</a></li><li><a href="evidence-summary.json">證據分類與環境資訊</a></li><li><a href="reading-sources.json">來源版本與 hash</a></li></ul></details>'
    status='<p class="status">技術早報｜2026-12-10｜'+('進階證據' if advanced else '新手正文')+'</p>'
    footer='<footer><nav><a href="index.html">新手正文</a><a href="technical.html">進階證據</a><a href="'+('technical.md' if advanced else 'beginner.md')+'">Markdown 原文</a><a href="../2026-12-08/">12/8 前情</a><a href="../2026-12-07/">12/7 前情</a><a href="../../index.html">歷期入口</a></nav><p class="meta">查核於 2026-12-09 夜間。閱讀頁無 JavaScript、外部字型或分析追蹤。網站驗證不代替模型、密碼或硬體驗收。</p></footer>'
    return shell(title,status+nav+'<h1>'+html.escape(title)+'</h1>'+outline+'<article id="article">'+body+'</article>'+sources_html+methods+footer,BASE_URL+metadata['path']+('technical.html' if advanced else ''))


def homepage(metadata):
    path=metadata['path'];title=metadata['title']
    body='<p class="status">AI Field Notes｜最新一期 2026.12.10｜新手早報</p><h1>'+html.escape(title)+'</h1><p>本機 AI 助手該透過哪一層執行？連線安全又該用哪一類密碼？分清工具與演算法各自的責任，不用名稱或成功回傳代替證據。</p><nav aria-label="最新早報"><a href="'+path+'">閱讀 12/10 新手早報 →</a><a href="'+path+'technical.html">進階證據（選讀）</a></nav><article id="article"><h2>這一期的新問題</h2><ul><li>WebGPU 與 WebNN 為何不是 GPU／NPU 的二選一？</li><li>ONNX Runtime、OpenVINO provider 與 GenAI pipeline 各自負責什麼？</li><li>新的 OpenVINO plugin 教學，為何和舊套件範例不同？</li><li>X25519、ML-KEM-768 與 ML-DSA-87，分別解決什麼安全問題？</li><li>為什麼資料有回傳，仍不代表完成硬體或安全通訊驗收？</li></ul><p>20 項一手引用；本輪是來源查核與環境盤點，沒有模型或密碼學運算結果。正文先講情境，規範尺寸、版本差異與未驗收項目另放進階頁。</p><h2>歷期文章</h2><ul><li><span>2026.12.08</span>：<a href="issues/2026-12-08/">NPU、INT4 對稱量化與 WebNN</a> · <a href="issues/2026-12-08/technical.html">進階證據</a></li><li><span>2026.12.07</span>：<a href="issues/2026-12-07/">System One／Jev、X25519MLKEM768、PostHog、Mac MLX／LoRA 與 PE／Authenticode</a> · <a href="issues/2026-12-07/technical.html">進階證據</a></li><li><span>2026.12.03</span>：<a href="issues/2026-12-03/">Lean、Vercel／Supabase／PostHog／Stripe 與 PE／Authenticode</a> · <a href="issues/2026-12-03/technical.html">進階研究</a></li><li><span>2026.12.02</span>：<a href="deep-research.html">離線 AI、LoRA、WebGPU、WebNN、Diffusers 與額度優化</a> · <a href="intro.html">入門速讀</a></li></ul></article><footer><p class="meta">閱讀頁不執行 JavaScript、不載入外部字型或分析追蹤。網站由 GitHub Pages 提供；文章的交付驗證與平台驗收分開。</p></footer>'
    text=shell(title+'｜新手技術早報',body,BASE_URL).replace("style-src 'unsafe-inline'","style-src 'self' 'unsafe-inline'")
    return text.replace('</head>','<link rel="stylesheet" href="reader.css"></head>')


def build(metadata,directory):
    if metadata['date']!='2026-12-10' or metadata['path']!='issues/2026-12-10/':raise ValueError('Wrong issue')
    sources=json.loads((directory/'reading-sources.json').read_text(encoding='utf-8'))
    outputs={ROOT/'index.html':homepage(metadata)}
    for name,advanced in [('index.html',False),('technical.html',True)]:
        md=(directory/('technical.md' if advanced else 'beginner.md')).read_text(encoding='utf-8')
        outputs[directory/name]=page(md,sources,metadata,advanced)
    for path,text in outputs.items():
        if any(s in text for s in ('尚未發布','本機研究稿','/Users/','personal:task-')):raise ValueError('Private or stale marker')
        path.write_text(text,encoding='utf-8')
    return {'issue':metadata['date'],'outputs':[str(p.relative_to(ROOT)) for p in outputs],'references':len(sources),'model_crypto_operations_executed':False}
