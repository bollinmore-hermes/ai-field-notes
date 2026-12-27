"""Render the versioned current issue and homepage; standard library only."""
from datetime import date
from pathlib import PurePosixPath
import html
import json
import re
from build import ROOT, BASE_URL, render_markdown

STYLE = '''
:root{color-scheme:light dark;--bg:#fafaf7;--fg:#202824;--muted:#58645d;--line:#d5dfd8;--accent:#155b45}
@media(prefers-color-scheme:dark){:root{--bg:#141a16;--fg:#e8eee9;--muted:#b5c2b8;--line:#3b4b40;--accent:#8edbb7}}
*{box-sizing:border-box}html{scroll-behavior:smooth}body{margin:0;background:var(--bg);color:var(--fg);font:18px/1.85 system-ui,-apple-system,sans-serif;overflow-wrap:anywhere}main{max-width:820px;margin:auto;padding:24px 20px 56px}h1{font-size:1.65rem;line-height:1.45;margin:12px 0 20px}h2{font-size:1.35rem;line-height:1.5;margin-top:2.3em;scroll-margin-top:16px}h3{font-size:1.1rem;margin-top:1.8em}p{margin:1em 0}a{color:var(--accent);text-underline-offset:3px}nav{display:flex;gap:14px;flex-wrap:wrap;font-size:.9rem}small,.status,.meta{color:var(--muted);font-size:.85rem}.status{border-left:3px solid var(--accent);padding-left:12px;margin:0 0 12px}blockquote{border-left:2px solid var(--line);margin:1em 0;padding-left:14px;color:var(--muted);font-size:.9rem}li{margin:.6em 0}details{margin:24px 0;border:1px solid var(--line);border-radius:8px;padding:10px 14px}summary{cursor:pointer;font-weight:600}pre{padding:12px;overflow:auto;max-width:100%;border:1px solid var(--line);font-size:.8rem;line-height:1.6}code{font-size:.88em}.cite{font-size:.72em;padding:0 2px;white-space:nowrap}footer{border-top:1px solid var(--line);margin-top:32px;padding-top:16px}.source-list{padding-left:24px;font-size:.85rem}.source-list li{margin:1.2em 0}.source-list small{display:block}
@media(prefers-reduced-motion:reduce){html{scroll-behavior:auto}}
@media print{details{break-inside:avoid}body{font-size:11pt}nav{display:none}}
'''


def configuration():
    metadata = json.loads((ROOT/'latest-issue.json').read_text(encoding='utf-8'))
    issue_date = date.fromisoformat(metadata['date']).isoformat()
    expected = 'issues/' + issue_date + '/'
    path = PurePosixPath(metadata['path'])
    if metadata['path'] != expected or path.is_absolute() or '..' in path.parts:
        raise ValueError('Invalid current issue path')
    return metadata, ROOT/expected


def page(markdown, sources, metadata, advanced):
    ids = {s['id'] for s in sources}
    if len(ids) != len(sources) or not set(re.findall(r'\[(R\d{2})\]', markdown)) <= ids:
        raise ValueError('Citation mismatch')
    body, toc = render_markdown(markdown, ids)
    title = markdown.splitlines()[0].removeprefix('# ')
    route = 'technical.html' if advanced else ''
    canonical = BASE_URL + metadata['path'] + route
    nav = '<nav aria-label="閱讀版本"><a href="index.html">新手正文</a><a href="technical.html">進階證據</a><a href="../../index.html">歷期入口</a><a href="#article">開始閱讀</a></nav>'
    contents = '<details id="contents"><summary>文章目錄</summary><nav>'+''.join('<a href="#'+anchor+'">'+html.escape(label)+'</a>' for anchor,label in toc)+'</nav></details>'
    refs = ''.join('<li id="'+s['id']+'"><strong>'+s['id']+'</strong> <a rel="noreferrer" href="'+html.escape(s['url'],quote=True)+'">'+html.escape(s['title'])+'</a><small>'+html.escape(s['kind']+'｜'+s['supports'])+'</small></li>' for s in sources)
    reference_section = '<details id="sources"><summary>來源與查核依據（按需展開）</summary><p class="meta">'+str(len(sources))+' 項引用，含一份作為稽核對象的公開教學。來源與日期分開記錄，不以引用數取代研究品質。</p><ol class="source-list">'+refs+'</ol></details>'
    attachments = '<details id="attachments"><summary>實測、方法與附件（按需展開）</summary><p>18 項小型分支／公式／合成探針，另有一次真實 TLS 握手。不是 Jev 效能評測、真正 MLX 微調、PostHog 部署或 Windows／UEFI 驗收。程式不會自動執行。</p><ul><li><a href="experiments.json">實測與探針結果 JSON</a></li><li><a href="probe_research.py" download>自有探針程式</a></li><li><a href="reproduce.md">重現條件與步驟</a></li><li><a href="reading-sources.json">引用與來源版本</a></li></ul></details>'
    return '<!doctype html><html lang="zh-Hant"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="referrer" content="no-referrer"><meta http-equiv="Content-Security-Policy" content="default-src \'none\'; style-src \'unsafe-inline\'; img-src data:; base-uri \'none\'; form-action \'none\'"><link rel="icon" href="data:,"><link rel="canonical" href="'+html.escape(canonical,quote=True)+'"><title>'+html.escape(title)+' | AI Field Notes</title><style>'+STYLE+'</style></head><body><main><p class="status">技術早報｜'+metadata['date']+'｜'+('進階證據' if advanced else '新手正文')+'</p>'+nav+'<h1>'+html.escape(title)+'</h1>'+contents+'<article id="article">'+body+'</article>'+reference_section+attachments+'<footer><nav><a href="index.html">新手正文</a><a href="technical.html">進階證據</a><a href="'+('technical.md' if advanced else 'beginner.md')+'">Markdown 原文</a><a href="../../index.html">歷期入口</a></nav><p class="meta">研究於 2026-12-06 夜間；頁面不執行 JavaScript、不載入外部資源、不包含分析追蹤。網站測試不替代研究或平台驗收。</p></footer></main></body></html>\n'


def homepage(metadata):
    from build_issue import shell
    issue = metadata['path']
    title = metadata['title']
    body = '<main><section class="hero"><div class="eyebrow">最新一期 · '+metadata['date']+' · 新手早報</div><h1>System One、後量子連線<br>PostHog、Mac 微調與數位簽章</h1><p class="dek">用判斷、連線、觀測、微調與驗證五個問題，理解 System One／Jev、X25519MLKEM768、PostHog、MLX／LoRA 與 PE／Authenticode。</p><nav class="page-links" aria-label="最新早報"><a href="'+issue+'">閱讀 12/7 新手早報 →</a><a href="'+issue+'technical.html">進階研究（選讀）</a></nav></section><article id="article"><h2>這期會回答什麼？</h2><ul><li>AI 選了合法答案，為什麼還可能判斷錯？</li><li>後量子金鑰協商，和網站簽章是同一件事嗎？</li><li>轉換率正確，為什麼付費名單還可能錯？</li><li>MLX 微調的設定與效果，應該怎麼查驗？</li><li>摘要值不同，是否代表演算法可以任意搭配？</li></ul><p>正文先講用途和例子，程式、實驗與規範放進階版。24 項一手引用加一份教學稽核對象；實驗與未驗證範圍分開呈現。</p><h2>歷期文章</h2><ul><li><a href="issues/2026-12-03/">2026/12/3：Lean、網站四工具與檔案數位簽章</a>：Vercel／Supabase／PostHog／Stripe 與 PE／Authenticode。<a href="issues/2026-12-03/technical.html">進階研究</a></li><li><a href="deep-research.html">2026/12/2：離線 AI、LoRA、WebGPU、WebNN、Diffusers 與額度優化深度研究</a> · <a href="intro.html">入門速讀</a></li></ul></article></main>'
    text = shell(title+'｜新手技術早報', body, '', BASE_URL, 'home')
    # Keep the archived shell's defaults byte-identical; update only this new home.
    text = text.replace('<span class="issue">2026.12.03</span>', '<span class="issue">'+metadata['date'].replace('-','.')+'</span>')
    text = text.replace('Lean、網站工具與數位簽章：先從用途和例子理解，再選讀技術細節。', 'System One、後量子連線、PostHog、MLX 微調與數位簽章：用途、證據與限制分開呈現。')
    return text


def build_current():
    metadata, directory = configuration()
    if metadata.get('renderer') == 'nightly-v1':
        from build_nightly import build
        return build(metadata, directory)
    if metadata['date'] == '2026-12-20':
        from build_dec20 import build
        return build(metadata, directory)
    if metadata['date'] == '2026-12-13':
        from build_dec13 import build
        return build(metadata, directory)
    if metadata['date'] == '2026-12-12':
        from build_dec12 import build
        return build(metadata, directory)
    if metadata['date'] == '2026-12-10':
        from build_dec10 import build
        return build(metadata, directory)
    if metadata['date'] == '2026-12-08':
        from build_dec8 import build
        return build(metadata, directory)
    sources = json.loads((directory/'reading-sources.json').read_text(encoding='utf-8'))
    outputs = {}
    for name, advanced in [('index.html',False),('technical.html',True)]:
        markdown = (directory/('technical.md' if advanced else 'beginner.md')).read_text(encoding='utf-8')
        outputs[directory/name] = page(markdown,sources,metadata,advanced)
    outputs[ROOT/'index.html'] = homepage(metadata)
    for target, text in outputs.items():
        if any(s in text for s in ('尚未發布','本機閱讀版','/Users/','personal:task-')):
            raise ValueError('Private or stale unpublished marker in '+target.name)
        target.write_text(text,encoding='utf-8')
    return {'issue':metadata['date'],'outputs':[str(p.relative_to(ROOT)) for p in outputs],
            'references':len(sources),'primary_references':sum(s['kind']=='一手來源' for s in sources)}
