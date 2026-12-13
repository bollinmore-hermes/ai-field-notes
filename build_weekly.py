"""Deterministic weekly routes plus an additive current-home entry."""
import html,json,re
from pathlib import PurePosixPath
from build import ROOT,BASE_URL,render_markdown
from build_dec10 import shell

def wrap(title,body,path):
 return shell(title,body,BASE_URL+path).replace('lang="zh-Hant"','lang="en"').replace('</style>','@media print{:root{color-scheme:light;--bg:#fff;--fg:#23312e;--muted:#52665d;--line:#ccd8d3;--accent:#155b45}body{background:#fff;color:#23312e}nav,.status{display:none}details{border:0;padding:0}h2{break-after:avoid}body{font-size:10pt}p,li{orphans:3;widows:3}}@page{size:A4;margin:15mm}</style>')

def report_page(meta):
 path=PurePosixPath(meta['directory'])
 if path.is_absolute() or '..' in path.parts or str(path)!='weekly/'+meta['period']:raise ValueError('Invalid weekly path')
 directory=ROOT/path;md=(directory/'weekly-report.md').read_text()
 import hashlib
 if hashlib.sha256(md.encode()).hexdigest()!=meta['markdown_sha256']:raise ValueError('Weekly source changed without review')
 body,toc=render_markdown(md.split('## Source index')[0],set())
 refs=json.loads((directory/'source-index.json').read_text())
 for r in refs:body=body.replace('['+r['id']+']','<sup><a href="#'+r['id']+'">['+r['id'][1:]+']</a></sup>')
 contents='<details id="contents"><summary>Contents (optional)</summary><nav>'+''.join('<a href="#'+a+'">'+html.escape(t)+'</a>' for a,t in toc)+'</nav></details>'
 sources='<details id="sources"><summary>Source editions (optional)</summary><p>Five public editions; repeated work is consolidated, not counted as independent studies. Primary references remain in each edition.</p><ol>'+''.join('<li id="'+r['id']+'"><a href="'+html.escape(r['url'],quote=True)+'">'+r['id']+' — '+r['edition_date']+'</a><small>Source Markdown SHA-256: '+r['input_sha256']+'</small></li>' for r in refs)+'</ol></details>'
 nav='<nav aria-label="Weekly reading"><a href="weekly-report.pdf" download>Download PDF</a><a href="weekly-report.md" download>Markdown</a><a href="source-index.json">Source index</a><a href="../index.html">Weekly archive</a><a href="../../index.html">Daily reports</a><a href="#article">Start reading</a></nav>'
 body='<p class="status">Weekly report · '+meta['start']+' to '+meta['end']+' · Prepared '+meta['prepared']+'</p>'+nav+'<h1>'+html.escape(meta['title'])+'</h1>'+contents+'<article id="article">'+body+'</article>'+sources+'<footer><p>Retrospective synthesis of published research; no new investigation or experiments. Private validation artifacts, local paths and control records are not public attachments.</p><nav><a href="weekly-report.pdf" download>PDF</a><a href="weekly-report.md">Markdown</a><a href="../index.html">Weekly archive</a></nav></footer>'
 return wrap(meta['title'],body,meta['directory'])

def build_weekly():
 catalog=json.loads((ROOT/'weekly/index.json').read_text())['reports'];outputs={}
 for meta in catalog:outputs[ROOT/meta['directory']/'index.html']=report_page(meta)
 cards=''.join('<li><a href="'+m['period']+'/">'+html.escape(m['title'])+'</a><p>'+m['start']+' to '+m['end']+'</p><a href="'+m['period']+'/weekly-report.pdf" download>PDF</a></li>' for m in catalog)
 outputs[ROOT/'weekly/index.html']=wrap('Weekly Research Reports','<h1>Weekly Research Reports</h1><nav><a href="../index.html">Daily reports</a></nav><article id="article"><ul>'+cards+'</ul></article>','weekly/')
 home=(ROOT/'index.html').read_text();home=re.sub(r'<nav id="weekly-report-link".*?</nav>','',home,flags=re.S)
 latest=catalog[0];link='<nav id="weekly-report-link" aria-label="Weekly research"><a href="'+latest['directory']+'">Weekly report: '+latest['start']+' to '+latest['end']+'</a><a href="weekly/">All weekly reports</a></nav>'
 outputs[ROOT/'index.html']=home.replace('</nav>','</nav>'+link,1)
 for path,text in outputs.items():path.write_text(text,encoding='utf-8')
 return {'weekly_reports':len(catalog),'outputs':[str(p.relative_to(ROOT)) for p in outputs]}
