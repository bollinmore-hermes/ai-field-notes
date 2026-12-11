"""December 12 English edition; reuse shared renderer and preserve archives."""
import html,json,re
from build import ROOT,BASE_URL,render_markdown
from build_dec10 import shell


def wrap(title,body,path):
    return shell(title,body,BASE_URL+path).replace('lang="zh-Hant"','lang="en"')


def page(md,refs,meta,advanced):
    ids={s['id'] for s in refs}
    if not set(re.findall(r'\[(R\d{2})\]',md))<=ids:raise ValueError('Unknown citation')
    body,toc=render_markdown(md,ids)
    nav='<nav aria-label="Reading versions"><a href="index.html">Beginner report</a><a href="technical.html">Advanced evidence</a><a href="../../index.html">All editions</a><a href="#article">Start reading</a></nav>'
    contents='<details id="contents"><summary>Contents (optional)</summary><nav>'+''.join('<a href="#'+anchor+'">'+html.escape(label)+'</a>' for anchor,label in toc)+'</nav></details>'
    sources='<details id="sources"><summary>Sources and qualifications (optional)</summary><p>'+str(len(refs))+' primary-source references, including explicitly labeled prior background; not independent experiments. Source text caches are not published.</p><ol class="source-list">'+''.join('<li id="'+s['id']+'"><strong>'+s['id']+'</strong> <a rel="noreferrer" href="'+html.escape(s['url'],quote=True)+'">'+html.escape(s['title'])+'</a><small>'+html.escape(s['evidence_role'])+'</small><small>Captured response SHA-256: '+s['cache_sha256']+'</small></li>' for s in refs)+'</ol></details>'
    attachments='<details id="attachments"><summary>Methods and evidence boundaries (optional)</summary><p>No new application, hardware or cryptographic experiments.</p><ul><li><a href="methods.md">Methods and limitations</a></li><li><a href="evidence-summary.json">Evidence classification</a></li><li><a href="reading-sources.json">Source metadata</a></li></ul></details>'
    title=md.splitlines()[0].removeprefix('# ')
    return wrap(title,'<p class="status">Technical field notes | December 12, 2026 | '+('Advanced evidence' if advanced else 'Beginner report')+'</p>'+nav+'<h1>'+html.escape(title)+'</h1>'+contents+'<article id="article">'+body+'</article>'+sources+attachments+'<footer><nav><a href="index.html">Beginner report</a><a href="technical.html">Advanced evidence</a><a href="'+('technical.md' if advanced else 'beginner.md')+'">Markdown</a></nav><p>Research collected December 11; prepared December 12. No JavaScript, external fonts or analytics on reading pages.</p></footer>',meta['path']+('technical.html' if advanced else ''))


def homepage(meta):
    links=[]
    for date,label in [('2026-12-10','WebGPU / WebNN, ONNX Runtime, OpenVINO GenAI, X25519, ML-KEM, ML-DSA'),('2026-12-08','NPU and INT4 symmetric quantization'),('2026-12-07','System One, X25519MLKEM768, PostHog, MLX and Authenticode'),('2026-12-03','Lean, Vercel / Supabase / PostHog / Stripe, and digital signatures')]:
        route='issues/'+date+'/'
        links.append('<li>'+date.replace('-','.')+' <a href="'+route+'">'+label+'</a> · <a href="'+route+'technical.html">Advanced evidence</a></li>')
    body='<p class="status">AI Field Notes | December 12, 2026 | English beginner edition</p><h1>'+html.escape(meta['title'])+'</h1><p>Browser AI, NPU/INT4, System One, PostHog, cryptography, PE signatures, WebSocket/RabbitMQ and coreboot/edk2: learn what each success message actually proves.</p><nav aria-label="最新早報"><a href="'+meta['path']+'">Read the beginner report</a><a href="'+meta['path']+'technical.html">Advanced evidence</a></nav><article id="article"><h2>This edition</h2><p>Conceptual acceptance checklists built on earlier coverage. No new application benchmarks or hardware experiments.</p><h2>歷期文章 · Earlier editions</h2><ul>'+''.join(links)+'<li>2026.12.02 <a href="deep-research.html">Offline AI, LoRA and browser inference</a> · <a href="intro.html">Introductory reading</a></li></ul></article>'
    text=wrap(meta['title'],body,'').replace("style-src 'unsafe-inline'","style-src 'self' 'unsafe-inline'")
    return text.replace('</head>','<link rel="stylesheet" href="reader.css"></head>')


def build(meta,directory):
    if meta['date']!='2026-12-12':raise ValueError('Wrong edition')
    refs=json.loads((directory/'reading-sources.json').read_text())
    outputs={ROOT/'index.html':homepage(meta)}
    for name,advanced in [('index.html',False),('technical.html',True)]:outputs[directory/name]=page((directory/('technical.md' if advanced else 'beginner.md')).read_text(),refs,meta,advanced)
    for path,text in outputs.items():path.write_text(text,encoding='utf-8')
    return {'issue':meta['date'],'references':len(refs),'outputs':[str(p.relative_to(ROOT)) for p in outputs]}
