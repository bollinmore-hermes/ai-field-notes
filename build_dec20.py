"""Render the frozen December 20 edition; retain the existing reading shell."""
import html,json
from build import ROOT
from build_dec12 import page,wrap

def build(meta,directory):
 if meta['date']!='2026-12-20':raise ValueError('Wrong edition')
 refs=json.loads((directory/'reading-sources.json').read_text())
 outputs={}
 for name,advanced in [('index.html',False),('technical.html',True)]:
  text=page((directory/('technical.md' if advanced else 'beginner.md')).read_text(),refs,meta,advanced)
  text=text.replace('December 12, 2026 |','December 20, 2026 | Published December 21, 2026 |').replace('Research collected December 11; prepared December 12.','Research collected and prepared December 20, 2026. Published December 21, 2026.')
  outputs[directory/name]=text
 archive=[]
 for d in sorted((ROOT/'issues').iterdir(),reverse=True):
  if not d.is_dir() or d==directory or not (d/'index.html').exists():continue
  source=next((p for p in [d/'beginner.md',d/'report.md'] if p.exists()),None)
  label=source.read_text().splitlines()[0].removeprefix('# ') if source else d.name
  if d.name=='2026-12-07':label+=' — X25519MLKEM768, MLX / LoRA, PE / Authenticode'
  if d.name=='2026-12-03':label+=' — Lean, Vercel / Supabase / PostHog / Stripe, and digital signatures'
  route='issues/'+d.name+'/'
  archive.append('<li>'+d.name.replace('-','.')+' <a href="'+route+'">'+html.escape(label)+'</a> · <a href="'+route+'technical.html">Advanced evidence</a></li>')
 body='<p class="status">Edition December 20, 2026 | Published December 21, 2026 | English beginner report</p><h1>'+html.escape(meta['title'])+'</h1><p>A report reaches 60%, then the browser disconnects. Learn what connection status, acknowledgements and stored job results actually establish.</p><nav aria-label="最新早報"><a href="'+meta['path']+'">Read the beginner report</a><a href="'+meta['path']+'technical.html">Advanced evidence</a></nav><article id="article"><h2>This edition</h2><p>Six official references and an explicitly conceptual recovery workflow; no broker deployment or exactly-once benchmark.</p><h2>歷期文章 · Earlier editions</h2><ul>'+''.join(archive)+'<li>2026.12.02 <a href="deep-research.html">Offline AI, LoRA and browser inference</a> · <a href="intro.html">Introductory reading</a></li></ul></article>'
 outputs[ROOT/'index.html']=wrap(meta['title'],body,'').replace("style-src 'unsafe-inline'","style-src 'self' 'unsafe-inline'").replace('</head>','<link rel="stylesheet" href="reader.css"></head>')
 for target,text in outputs.items():target.write_text(text,encoding='utf-8')
 return {'issue':meta['date'],'references':len(refs),'outputs':[str(p.relative_to(ROOT)) for p in outputs]}