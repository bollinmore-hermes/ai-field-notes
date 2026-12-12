import json,html
from build import ROOT
from build_dec12 import page,wrap

def build(meta,directory):
 refs=json.loads((directory/'reading-sources.json').read_text())
 outputs={}
 for filename,advanced in [('index.html',False),('technical.html',True)]:
  text=page((directory/('technical.md' if advanced else 'beginner.md')).read_text(),refs,meta,advanced)
  text=text.replace('December 12, 2026 |','December 13 edition | Prepared December 12, 2026 |').replace('Research collected December 11; prepared December 12.','Research collected and prepared December 12, 2026. December 13 edition, released in advance.')
  outputs[directory/filename]=text
 archive=[]
 for date,label in [('2026-12-12','Browser AI, System One, PostHog, cryptography, WebSocket/RabbitMQ and coreboot/edk2'),('2026-12-10','WebGPU, WebNN, ONNX Runtime, OpenVINO GenAI, X25519, ML-KEM and ML-DSA'),('2026-12-08','NPU and INT4'),('2026-12-07','System One, X25519MLKEM768, PostHog, MLX and Authenticode'),('2026-12-03','Lean, Vercel, Supabase, PostHog, Stripe and signatures')]:
  path='issues/'+date+'/'
  archive.append('<li>'+date.replace('-','.')+' <a href="'+path+'">'+label+'</a> · <a href="'+path+'technical.html">Advanced evidence</a></li>')
 body='<p class="status">December 13 edition | Prepared December 12, 2026 | English beginner report</p><h1>'+html.escape(meta['title'])+'</h1><p>From sign-in to API permission, background work and logout: separate the security boundaries.</p><nav aria-label="最新早報"><a href="'+meta['path']+'">Read the beginner report</a><a href="'+meta['path']+'technical.html">Advanced evidence</a></nav><article id="article"><h2>This edition</h2><p>Conceptual examples and official-source evidence; not an executed authentication service.</p><h2>歷期文章 · Earlier editions</h2><ul>'+''.join(archive)+'<li>2026.12.02 <a href="deep-research.html">Offline AI</a> · <a href="intro.html">Introductory reading</a></li></ul></article>'
 text=wrap(meta['title'],body,'').replace("style-src 'unsafe-inline'","style-src 'self' 'unsafe-inline'").replace('</head>','<link rel="stylesheet" href="reader.css"></head>')
 outputs[ROOT/'index.html']=text
 for target,text in outputs.items():target.write_text(text,encoding='utf-8')
 return {'issue':meta['date'],'references':len(refs),'outputs':[str(p.relative_to(ROOT)) for p in outputs]}
