import html,json
from build import ROOT
from build_dec12 import page,wrap

def build(meta,directory):
 refs=json.loads((directory/'reading-sources.json').read_text());outputs={}
 from datetime import date
 day=date.fromisoformat(meta['date']).strftime('%B %d, %Y');published=date.fromisoformat(meta['publication_date']).strftime('%B %d, %Y');researched=date.fromisoformat(meta['research_date']).strftime('%B %d, %Y');advance=' | Advance edition' if meta['publication_date']<meta['date'] else ''
 for name,advanced in [('index.html',False),('technical.html',True)]:
  text=page((directory/('technical.md' if advanced else 'beginner.md')).read_text(),refs,meta,advanced)
  text=text.replace('Technical field notes | December 12, 2026 |','Technical field notes | '+day+' |').replace('Research collected December 11; prepared December 12.','Research collected and prepared '+researched+'. Published '+published+'.')
  outputs[directory/name]=text
 if meta.get('verification'):
  for target,text in outputs.items():target.write_text(text.replace('Technical field notes |','Scheduled-run verification |'),encoding='utf-8')
  return {'verification':True,'outputs':[str(p.relative_to(ROOT)) for p in outputs]}
 archive=[]
 for d in sorted((ROOT/'issues').iterdir(),reverse=True):
  if not d.is_dir() or d==directory or not (d/'index.html').exists():continue
  source=next((p for p in [d/'beginner.md',d/'report.md'] if p.exists()),None);label=source.read_text().splitlines()[0].removeprefix('# ') if source else d.name
  if d.name=='2026-12-03':label+=' — Lean, Vercel / Supabase / PostHog / Stripe, and digital signatures'
  if d.name=='2026-12-07':label+=' — X25519MLKEM768, MLX / LoRA, PE / Authenticode'
  route='issues/'+d.name+'/'
  archive.append('<li>'+d.name.replace('-','.')+' <a href="'+route+'">'+html.escape(label)+'</a> · <a href="'+route+'technical.html">Advanced evidence</a></li>')
 body='<p class="status">Edition '+day+advance+' | Published '+published+' | English beginner report</p><h1>'+html.escape(meta['title'])+'</h1><p>Beginner-friendly official-source research, with optional advanced evidence and explicit limitations.</p><nav aria-label="最新早報"><a href="'+meta['path']+'">Read the beginner report</a><a href="'+meta['path']+'technical.html">Advanced evidence</a></nav><article id="article"><h2>歷期文章 · Earlier editions</h2><ul>'+''.join(archive)+'<li>2026.12.02 <a href="deep-research.html">Offline AI, LoRA and browser inference</a> · <a href="intro.html">Introductory reading</a></li></ul></article>'
 outputs[ROOT/'index.html']=wrap(meta['title'],body,'').replace("style-src 'unsafe-inline'","style-src 'self' 'unsafe-inline'").replace('</head>','<link rel="stylesheet" href="reader.css"></head>')
 for target,text in outputs.items():target.write_text(text,encoding='utf-8')
 return {'issue':meta['date'],'references':len(refs),'outputs':[str(p.relative_to(ROOT)) for p in outputs]}
