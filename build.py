#!/usr/bin/env python3
"""Builds CSE Concepts, the website, into dist/.   python3 build.py [--state path/to/state.json]
Needs only Python 3.8+. Everything you edit is in content/ and src/static/. See README.md."""
import json,re,html,shutil,sys,pathlib,datetime
from urllib.parse import quote
H=pathlib.Path(__file__).resolve().parent; C=H/'content'; D=H/'dist'
J=lambda p:json.loads(pathlib.Path(p).read_text(encoding='utf-8'))
site=J(C/'site.json'); BASE=site.get('base_url','').rstrip('/')
E=lambda s:html.escape(str(s),quote=True); strip=lambda s:html.unescape(re.sub(r'\s+',' ',re.sub(r'<annotation.*?</annotation>|<span class="katex-html".*?</span></span></span>|<[^>]+>',' ',s,flags=re.S))).strip()
slug=lambda s:re.sub(r'[^a-z0-9]+','-',s.lower().replace('c++','cpp').replace('’','')).strip('-')
err=[]; pages=[]
NEEDS=re.compile(r'redis|psycopg|pymongo|sqlalchemy|numpy|requests|subprocess|multiprocessing|import socket|sys/socket|sys/epoll|fork\(|/proc/|/sys/|ifstream|ofstream|fopen|mmap\(|open\(|http\.server|urllib|argon2|bcrypt|cryptography|\bjwt\b|flask|asyncio\.open|ssl|os\.system|java\.net|java\.nio\.file')
def runnable(h):
    """Keep the Edit and run link only on programs that need nothing but the language itself."""
    def f(m): return m[0].replace(' data-run','',1) if NEEDS.search(html.unescape(re.sub(r'<[^>]+>','',m[0]))) else m[0]
    return re.sub(r'<figure class="code" data-lang="\w+" data-run>.*?(?=<div class="out">)',f,h,flags=re.S)
def figw(f):
    if not f.endswith('.svg'): return 690
    m=re.search(r'<svg[^>]*?width="([\d.]+)',(C/'figures'/f).read_text(encoding='utf-8')[:900]); w=float(m[1]) if m else 400
    return round(min(700,w*(1.15 if f[0]=='v' else 1.65)))
SIMT={}
for f in sorted((H/'src/static/sims').glob('*.js')):
    for m in re.finditer(r"^SIM\.(\w+)=(?:\{t:|SEQ\()'((?:[^'\\]|\\.)*)',(?:d:)?'((?:[^'\\]|\\.)*)'",f.read_text(encoding='utf-8'),re.M):
        SIMT[m[1]]=(re.sub(r'\\u(\w{4})',lambda x:chr(int(x[1],16)),m[2]),re.sub(r'\\u(\w{4})',lambda x:chr(int(x[1],16)),m[3]),f.name)
def urls(state):
    """YouTube links from the video package's state.json, so finished videos appear on their lessons."""
    out={}
    try: s=J(state)
    except Exception as e: err.append(f'cannot read {state}: {e}'); return out
    for k,v in (s.get('videos',s)).items():
        u=v.get('url') or v.get('youtube_url') if isinstance(v,dict) else None
        if u: out[k]=u
    return out
STATE=urls(sys.argv[sys.argv.index('--state')+1]) if '--state' in sys.argv else {}
def ytid(u): m=re.search(r'(?:v=|youtu\.be/|embed/|shorts/)([\w-]{11})',u or ''); return m[1] if m else ''
ICON=dict(sun='<svg viewBox="0 0 24 24" class="i sun" aria-hidden="true"><circle cx="12" cy="12" r="4.5"/><path d="M12 2v3M12 19v3M2 12h3M19 12h3M5 5l2 2M17 17l2 2M19 5l-2 2M7 17l-2 2"/></svg>',moon='<svg viewBox="0 0 24 24" class="i moon" aria-hidden="true"><path d="M20 14.5A8.5 8.5 0 0 1 9.5 4 8.5 8.5 0 1 0 20 14.5z"/></svg>',find='<svg viewBox="0 0 24 24" class="i" aria-hidden="true"><circle cx="10.500" cy="10.500" r="6.500"/><path d="m15.500 15.500 5.500 5.500"/></svg>')
THEMES=[('light','White'),('sepia','Paper'),('mint','Mint'),('dark','Slate'),('black','Black'),('auto','Same as device')]
FONTS=[('','Literata','Book, the default'),('sans','Source Sans','Plain and compact'),('lexend','Lexend','Wide, easy to scan'),('atkinson','Atkinson','Clear letter shapes'),('dyslexic','OpenDyslexic','Weighted letters')]
LOGO=lambda root,k='l':f'<svg class="logomark" viewBox="0 0 143 29" role="img" aria-label="{E(site["name"])}"><use href="{root}assets/logo.svg#{k}"/></svg>'
EARLY="<script>try{const p=JSON.parse(localStorage.getItem('blueprint-for-cs')||'{}'),d=document.documentElement,s=(k,v)=>v&&(d.dataset[k]=v);s('theme',/^(light|sepia|mint|dark|black|auto)$/.test(p.theme)&&p.theme);s('font',/^(sans|lexend|atkinson|dyslexic)$/.test(p.font)&&p.font);s('lh',/^(tight|loose)$/.test(p.lh)&&p.lh);s('wd',/^(narrow|wide)$/.test(p.wd)&&p.wd);if(p.fs>13&&p.fs<31)d.style.setProperty('--fs',p.fs+'px')}catch(e){}</script>"
def display():
    r=lambda k,o:f'<div class="seg" data-set="{k}">'+''.join(f'<button type="button" data-v="{a}">{b}</button>' for a,b in o)+'</div>'
    return f"""<div id="display" class="panel" role="dialog" aria-label="Display settings" hidden><div class="row" style="justify-content:space-between"><b class="ph">Display</b><button type="button" class="txt" id="dreset">Reset</button></div>
<p class="pl">Page colour</p><div class="sw" data-set="theme">{''.join(f'<button type="button" data-v="{a}"><i data-theme="{a}">Aa</i>{b}</button>' for a,b in THEMES)}</div>
<p class="pl">Font</p><div class="ff" data-set="font">{''.join(f'<button type="button" data-v="{a}" data-face="{a or "literata"}"><b>{b}</b><small>{c}</small></button>' for a,b,c in FONTS)}</div>
<p class="pl"><label for="fsz">Text size</label></p><div class="fsz"><span aria-hidden="true">A</span><input type="range" id="fsz" min="15" max="28" step="0.5"><span aria-hidden="true">A</span></div>
<p class="pl">Line spacing</p>{r('lh',[('tight','Tight'),('','Normal'),('loose','Loose')])}
<p class="pl">Line length</p>{r('wd',[('narrow','Short'),('','Normal'),('wide','Long')])}
<p class="muted" style="margin:14px 0 0">Kept in this browser. Press <kbd>d</kbd> any time for dark.</p></div>"""
def page(path,title,desc,body,root,cur='',scripts=(),attrs='',head='',katex=False,ld=None,area='',after=''):
    if area: attrs+=f' data-area="{area}"'
    nav=''.join(f'<a href="{root}{u}"{" aria-current=page" if u==cur else " class=here" if area and u==AREA[area]["url"] else ""}>'+(f'<span class="lg">{t}</span><span class="sm">{k}</span>' if k else t)+'</a>' for t,u,k in NAV)
    up='' if path=='index.html' else path[:-10] if path.endswith('/index.html') else path
    can=f'<link rel="canonical" href="{BASE}/{E(up)}">' if BASE else ''
    og=f'<meta property="og:image" content="{BASE}/assets/og.png"><meta property="og:url" content="{BASE}/{E(up)}"><meta name="twitter:card" content="summary_large_image">' if BASE else ''
    if ld: head+='<script type="application/ld+json">'+json.dumps(ld,ensure_ascii=False).replace('</','<\\/')+'</script>'
    foot=f'<p><b>Help out</b></p><a href="{root}feedback.html?kind=mistake&amp;page={quote(path)}">Report a mistake</a><a href="{root}feedback.html?kind=idea">Suggest a course</a>' if ON else ''
    ft=title if title.startswith(site['name']) else f"{title} | {site['name']}" if len(title)<52 else title
    doc=f"""<!DOCTYPE html>
<html lang="en" data-root="{root}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{E(ft)}</title>{head}<meta name="description" content="{E(desc[:300])}">{can}
<meta property="og:title" content="{E(title)}"><meta property="og:description" content="{E(desc[:200])}"><meta property="og:site_name" content="{E(site['name'])}">{og}
<link rel="icon" href="{root}assets/icon.svg" type="image/svg+xml"><link rel="apple-touch-icon" href="{root}assets/icon-192.png"><link rel="manifest" href="{root}manifest.webmanifest"><meta name="theme-color" content="#ffffff">{f'<link rel="stylesheet" href="{root}assets/katex/katex.min.css">' if katex else ''}<link rel="stylesheet" href="{root}assets/site.css">
{EARLY}</head>
<body {attrs}><a class="skip" href="#main">Skip to content</a>
<header class="top"><a class="logo" href="{root}index.html">{LOGO(root,"m")}</a><nav aria-label="Main">{nav}</nav><div class="tools"><button type="button" class="sbtn" aria-label="Search">{ICON['find']}<span>Search</span><kbd>/</kbd></button><button type="button" class="ib" id="mode" aria-label="Switch between light and dark" title="Light or dark (d)">{ICON['sun']}{ICON['moon']}</button><button type="button" class="ib dsp" id="dsp" aria-expanded="false" aria-controls="display"><b>Aa</b><span>Display</span></button>{f'<a class="ib" id="acct" href="{root}account.html" aria-label="Sign in"><svg class="i" viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="8" r="4"/><path d="M4 21c1-5 4-7 8-7s7 2 8 7"/></svg><span>Sign in</span></a>' if ON else ''}</div>{display()}</header>
<main id="main">{body}</main>
<footer class="foot"><div class="in"><div>{LOGO(root)}</div>{''.join(f'<div><p><b><a href="{root}{AREA[k]["url"]}">{AREA[k]["name"]}</a></b></p>'+''.join(f'<a href="{root}{c["slug"]}/index.html">{E(c["name"])}</a>' for c in S['courses'])+'</div>' for k,S in SER.items())}<div><p><b>More</b></p>{''.join(f'<a href="{root}{u}">{t}</a>' for t,u in [('All courses','courses.html'),('Paths','paths.html'),('Simulations','simulations.html'),('Practice','practice.html'),('Revise','handbooks.html'),('About','about.html'),('Privacy','privacy.html')])}{f'<a href="{E(site["youtube_channel"])}" rel="noopener">Videos on YouTube</a>' if site.get('youtube_channel') else ''}{foot}</div></div></footer>
<dialog id="search" aria-label="Search"><form><input id="si" type="search" placeholder="deadlock, B+ tree, overfitting, attention" aria-label="Search everything" autocomplete="off"><button type="button" id="sx">Close</button></form><div id="hits"></div></dialog>
{''.join(f'<script src="{root}assets/{s}"></script>' for s in scripts)}<script src="{root}assets/app.js"></script>{f'<script src="{root}assets/account.js" data-url="{E(SB["url"])}" data-key="{E(SB["key"])}" data-email="{int(bool(SB.get("email_login")))}" data-region="{E(SB.get("region",""))}"></script>' if ON and 'data-plain' not in attrs else ''}{after}</body></html>"""
    p=D/path; p.parent.mkdir(parents=True,exist_ok=True); p.write_text(doc,encoding='utf-8'); pages.append(path)
# ---- knowledge base for the learning assistant: passages of lesson text, each with its own link ----
import hashlib,os
SB=dict(site.get('assistant') or {}); SB['url']=os.environ.get('CSE_SB_URL',SB.get('url','')).rstrip('/'); SB['key']=os.environ.get('CSE_SB_KEY',SB.get('key','')); ON=bool(SB['url'] and SB['key'])
KB=[]
def plain(h):
    """Lesson html to clean text. Formulas become $tex$, programs stay as code."""
    code=[]
    def keep(m):
        t=html.unescape(re.sub(r'<[^>]+>','',re.search(r'<pre[^>]*>(.*?)</pre>',m[0],re.S)[1])) if '<pre' in m[0] else ''; lang=re.search(r'data-lang="(\w+)"',m[0]); t=t.strip()
        if len(t)>1100: t=t[:1100].rsplit('\n',1)[0]+'\n...'
        code.append(f"```{lang[1] if lang else ''}\n{t}\n```" if t else ''); return f'\n\n@@{len(code)-1}@@\n\n'
    h=re.sub(r'<script.*?</script>|<svg.*?</svg>|<style.*?</style>',' ',h,flags=re.S)
    h=re.sub(r'<figure class="code.*?</figure>',keep,h,flags=re.S); h=re.sub(r'<pre.*?</pre>',keep,h,flags=re.S)
    out='';i=0
    for m in re.finditer(r'<span class="katex">',h):       # a formula is a balanced span; keep only its source
        if m.start()<i: continue
        d=0
        for t in re.finditer(r'<span\b|</span>',h[m.start():]):
            d+=1 if t[0]!='</span>' else -1
            if not d: break
        e=m.start()+t.end(); a=re.search(r'<annotation[^>]*>(.*?)</annotation>',h[m.start():e],re.S); out+=h[i:m.start()]+(f'${a[1].strip()}$' if a else ' '); i=e
    h=out+h[i:]; h=re.sub(r'<figcaption.*?</figcaption>','',h,flags=re.S) if 'alt="' in h else h; h=re.sub(r'<sup>(.*?)</sup>',r'^(\1)',h); h=re.sub(r'<sub>(.*?)</sub>',r'_\1',h); h=re.sub(r'([\w.?!])</b>(?=\s*<(?:p|ul|ol|span)|\w)',r'\1</b>: ',h); h=re.sub(r'([a-z])</(b|th|span)>(?=<|\w)',r'\1</\2> ',h)
    h=re.sub(r'<img[^>]*alt="([^"]+)"[^>]*>',r' (Figure: \1) ',h); h=re.sub(r'</t[dh]>\s*(?=<t[dh])',' | ',h); h=re.sub(r'</dt>',': ',h); h=re.sub(r'<li[^>]*>','\n- ',h); h=re.sub(r'</(p|div|tr|ul|ol|table|h\d|figcaption|section)>|<br\s*/?>','\n',h)
    h=html.unescape(re.sub(r'<[^>]+>','',h)); h=re.sub(r'[ \t\xa0]+',' ',h); h=re.sub(r' *\n *','\n',h); h=re.sub(r'\n{2,}','\n\n',h)
    h=re.sub(r' *\(→[^)]*\)','',h); h=re.sub(r'([.?!:]):',r'\1',h); return re.sub(r'@@(\d+)@@',lambda m:code[int(m[1])],h).strip()
def pieces(t,size=1300):
    """Split on paragraphs, never inside a program, into passages of about 200 words."""
    out=[]; cur=''; parts=[p for p in re.split(r'(```.*?```)|\n\n',t,flags=re.S) if p and p.strip()]
    flat=[]
    for p in parts:
        if p.startswith('```') or len(p)<=size: flat.append(p.strip()); continue
        x=''
        for s in re.split(r'(?<=[.?!])\s+|\n',p):
            if len(x)+len(s)>size and x: flat.append(x.strip()); x=''
            x+=s[:size]+' '
        flat.append(x.strip())
    for p in flat:
        if cur and len(cur)+len(p)>size: out.append(cur); cur=''
        cur+=('\n\n' if cur else '')+p
    if cur:
        if out and len(cur)<220: out[-1]+='\n\n'+cur
        else: out.append(cur)
    return out
def know(id,lesson,area,course,topic,section,url,body):
    # Supabase's firewall refuses text with sample attack paths, so the assistant's copy says them in words
    for x,y in (('file:///etc/passwd','file:///secret.txt'),('../../etc/passwd','a name that climbs out of the folder'),('/etc/passwd','a system file'),('169.254.169.254','metadata.internal'),('../','dot dot slash'),('onerror="f()"','...')): body=body.replace(x,y)
    for k,b in enumerate(pieces(body)):
        r=dict(id=f'{id}.{k}',lesson=lesson,area=area,course=course,topic=topic,section=section,url=url,body=b); r['hash']=hashlib.sha1('\x1f'.join([topic,section,url,b]).encode()).hexdigest()[:12]; KB.append(r)
stubs=[]
def moved(old,new):
    """An address that changed keeps working."""
    p=D/old; p.parent.mkdir(parents=True,exist_ok=True); up='../'*old.count('/'); stubs.append(old)
    p.write_text(f'<!DOCTYPE html><meta charset="utf-8"><title>Moved</title><meta name="robots" content="noindex"><link rel="canonical" href="{BASE}/{new.partition("#")[0]}"><script>location.replace("{up}{new}"{"" if "#" in new else "+location.hash"})</script><meta http-equiv="refresh" content="1;url={up}{new}"><a href="{up}{new}">This page has moved</a>',encoding='utf-8')
SER={s['id']:J(C/s['id']/'series.json') for s in site['series'] if s['status']=='live'}
PLAN=[s for s in site['series'] if s['status']!='live']
AREA=dict(cs=dict(name='Computer Science',short='CS',url='computer-science.html'),ml=dict(name='Machine Learning',short='ML',url='machine-learning.html'))
for sid,S in SER.items():
    for c in S['courses']: c['sid']=sid
ALLC=[c for S in SER.values() for c in S['courses']]; CO={c['id']:c for c in ALLC}
for k in('id','slug'):
    v=[c[k] for c in ALLC]
    if len(set(v))<len(v): err.append(f'two courses share the same {k}')
VIDS=[v for v in J(C/'videos.json')] if (C/'videos.json').exists() else []   # newest last
YT=(site.get('youtube_channel') or '').rstrip('/')
def pic(v,root=''): return f'<img src="{root}assets/vid/{v["id"]}.webp" width="480" height="270" alt="" loading="lazy">' if (H/'src/static/vid'/(v['id']+'.webp')).exists() else ''
def watch(v,x):
    """The video of a lesson. Nothing loads from YouTube until it is pressed."""
    if x and x.get('embed') is False: return f'<a class="watch" href="https://www.youtube.com/watch?v={v}" target="_blank" rel="noopener"><span class="th">{pic(x,"../")}</span><span><b>Watch on YouTube</b><small>{E(x["title"])}, {x["minutes"]} minutes</small></span></a>'
    return f'<button type="button" class="watch" id="watch" data-v="{v}"><span class="th">{pic(x,"../") if x else ""}</span><span><b>Watch the video</b><small>{E(x["title"])+", "+str(x["minutes"])+" minutes" if x else "Opens here on the page"}</small></span></button>'
def vcard(v): return f'<li><a href="{v["url"]}"><span class="th">{pic(v)}</span><b>{E(v["title"])}</b></a><small>{v["minutes"]} minutes. <a href="https://www.youtube.com/watch?v={v["id"]}" rel="noopener">Watch on YouTube</a></small></li>'
NAV=[(AREA[k]['name'],AREA[k]['url'],AREA[k]['short']) for k in SER]+[('Paths','paths.html',''),('Practice','practice.html',''),('Revise','handbooks.html','')]+([('Videos','videos.html','')] if VIDS else [])
if D.exists(): shutil.rmtree(D)
(D/'assets').mkdir(parents=True); shutil.copytree(H/'src/static',D/'assets',dirs_exist_ok=True); shutil.copytree(C/'figures',D/'assets/fig')
CARDS=[];INDEX=[];QS=[];PAIRS=[];SIMS=[];TOT=dict(lessons=0,minutes=0,programs=0,online=0)
def cover(c):
    f=C/'covers'/f'{c}.svg'; f=f if f.exists() else C/'covers/default.svg'; return f.read_text(encoding='utf-8').strip()
def simbox(i,auto=False): return f'<div class="sim" data-sim="{i}"{" data-auto" if auto else ""}><header><h3>{E(SIMT[i][0])}</h3><p>{E(SIMT[i][1])}</p></header><noscript><p class="note">This simulation needs JavaScript.</p></noscript></div>'
words=lambda s:set(w for w in re.findall(r'[a-z][a-z0-9+#]{2,}',s.lower()) if w not in STOP)
STOP=set('the and that this with what which when from your you are not does one two for how why can has have will its it is was all but they them their than then only each more most into over same like after before first last next out off any own'.split())
def lessoncount(k): return f'{k} lesson{"s" if k!=1 else ""}'
def handbook(sid,c,by,T):
    """The revision handbook of one course: content/<series>/handbook/<course id>.json"""
    f=C/sid/'handbook'/f"{c['id']}.json"
    if not f.exists(): return
    h=J(f); ls=[l for n in c['topics'] for l in by[n]]; c['_hb']=h
    for l in ls:
        if l['id'] not in h['lessons']: err.append(f"handbook {c['id']}: no line for lesson {l['id']}")
    if len(h['prove'])!=len(c['learn']): err.append(f"handbook {c['id']}: {len(c['learn'])} outcomes but {len(h['prove'])} tests")
    for x in h['formulas']:
        if not x.get('html'): err.append(f"handbook {c['id']}: formula \"{x['name']}\" is not drawn, run node src/formulas.js")
    pdf=(H/'src/static/handbooks'/f"{c['slug']}.pdf").exists()
    tape=''.join(f'<li><b>{E(a)}</b><span class="a">{E(b)}</span></li>' for a,b in h['story'])
    les=''.join((f'<tr class="grp"><th colspan="2">{E(T[n]["title"])}</th></tr>' if len(c['topics'])>1 else '')+''.join(f'<tr><td><a href="{l["slug"]}.html">{E(l["topic"])}</a></td><td><span class="a">{E(h["lessons"].get(l["id"],""))}</span></td></tr>' for l in by[n]) for n in c['topics'])
    fo=''.join(f'<div class="fo"><b>{E(x["name"])}</b><div class="a fx">{x.get("html","")}</div><small>{E(x["note"])}</small></div>' for x in h['formulas'])
    two=lambda R,a,b,k:f'<table class="{k}"><thead><tr><th>{a}</th><th>{b}</th></tr></thead><tbody>'+''.join(f'<tr><td>{E(x)}</td><td><span class="a">{E(y)}</span></td></tr>' for x,y in R)+'</tbody></table>'
    out=''.join(f'<li><label><input type="checkbox" data-can="{c["id"]}-{i}"><span><b>{E(a)}</b><small>{E(p)}</small></span></label></li>' for i,(a,p) in enumerate(zip(c['learn'],h['prove'])))
    page(c['slug']+'/handbook.html',f"{c['name']}: revision handbook",f"The whole {c['name']} course on a few pages: the story, one line per lesson, formulas, traps and a revision plan.",f"""<div class="band hb"><div class="in"><div class="hbtop"><div><p class="crumb"><a href="index.html">{E(c['name'])}</a> / <a href="../handbooks.html">Handbooks</a></p><h1>{E(c['name'])} <span class="hbt">handbook</span></h1><p class="lead">{E(h['line'])}</p><div class="row noprint"><button type="button" class="btn fill" id="recall" aria-pressed="false">Hide the answers</button>{f'<a class="btn" data-pdf href="../assets/handbooks/{c["slug"]}.pdf" download="CSE-Concepts-{c["slug"]}-handbook.pdf">Download PDF</a>' if pdf else ''}</div><p class="muted noprint" id="rhint">Hide them, say each one aloud, then tap to check.</p></div>
<aside class="plan noprint" id="plan5" data-c="{c['id']}"><h2>Your five revisions</h2><ol class="tape days"><li></li><li></li><li></li><li></li><li></li></ol><p id="pmsg" class="muted">Read it today, then return after 1, 3, 7, 16 and 35 days.</p><button type="button" class="btn" id="pgo">Start my plan today</button></aside></div>
<nav class="jump noprint" aria-label="On this page"><a href="#story">Story</a><a href="#lessons">Lessons</a><a href="#formulas">Formulas</a><a href="#use">What to use</a><a href="#traps">Traps</a><a href="#outcomes">Outcomes</a></nav>
<section id="story"><h2>The course as one story</h2><p class="muted">Learn the words in order. Each one brings back its part of the course.</p><ol class="stape" style="--n:{len(h['story'])}">{tape}</ol><p class="crick"><b>On the cricket field:</b> {E(h['cricket'])}</p></section>
<section id="lessons"><h2>One line from every lesson</h2><table class="les"><tbody>{les}</tbody></table></section>
<section id="formulas"><h2>Formulas and numbers</h2><div class="fos">{fo}</div></section>
<div class="hbtwo"><section id="use"><h2>When you see this</h2>{two(h['use'],'You see','Think of','use')}</section><section id="traps"><h2>Traps</h2>{two(h['traps'],'People think','In fact','trp')}</section></div>
<section id="outcomes"><h2>What you can do now</h2><p class="muted">Tick one only after you have done its test without looking.</p><ul class="outs">{out}</ul><div class="row noprint"><a class="btn" href="../practice.html#{c['id']}">Practise this course</a></div></section></div></div>""",'../',attrs=f'data-s="{c["id"]}"',katex=True,area=sid)
    u=c['slug']+'/handbook.html'
    INDEX.append(dict(t=c['name']+': handbook',w='Revision handbook',u=u,x='revision revise cheat sheet summary formulas remember '+h['line'],k=3))
    for x in h['formulas']: INDEX.append(dict(t=x['name'],w='Formula, '+c['name'],u=u+'#formulas',x='formula '+x['note'],k=2))
def series(sid):
    S=SER[sid]; L=J(C/sid/'lessons.json'); SM=J(C/sid/'sims.json'); T={t['n']:t for t in S['topics']}
    for c in S['courses']:
        for n in c['topics']: T[n]['course']=c['id']
    order=[n for c in S['courses'] for n in c['topics']]; by={}; [by.setdefault(l['module'],[]).append(l) for l in L]
    for n in T:
        if n not in order: err.append(f'topic {n} is in no course')
    MODS={n:J(C/sid/'modules'/f'{n:02d}.json')['sections'] for n in order}
    for l in L: c=CO[T[l['module']]['course']]; l.update(slug=slug(l['topic']),c=c['id'],url=f"{c['slug']}/{slug(l['topic'])}.html",key=l['id'] if sid=='cs' else sid+'-'+l['id'],qs=[])
    seq=[l for n in order for l in by[n]]
    if len({l['url'] for l in L})<len(L): err.append('two lessons in one course have the same title')
    S['_by'],S['_T']=by,T
    # questions go to the lesson of their topic that shares most rare words with them
    f=C/sid/'questions.json'; qs=J(f) if f.exists() else []
    txt={l['key']:words(' '.join([l['topic']]*3+[l['hook'],l['lead'],l['learn']]+[strip(s['title']+' '+s['html']) for s in MODS[l['module']] if s['id'] in l['sections']])) for l in L}
    for q in qs:
        w=words(q['q']+' '+q['o'][0]+' '+q['w']+' '+q.get('code','')); c=by[q['t']]; df=lambda x:sum(x in txt[l['key']] for l in c)
        l=next((l for l in c if l['id']==q.get('lesson')),None) or max(c,key=lambda l:sum(1/df(x)**2 for x in w if x in txt[l['key']])); 
        if len(set(q['o']))!=4: err.append(f"{q['id']}: needs four different answers, the right one first")
        x=dict(i=(q['id'] if sid=='cs' else sid+'-'+q['id']),q=q['q'],o=q['o'],w=q['w'],c=l['c'],u=l['url'],t=l['topic']); 
        if q.get('code'): x.update(code=q['code'],l=q['lang'])
        QS.append(x); l['qs'].append(x)
    SEC={n:{s:l for l in by[n] for s in l['sections']} for n in order}
    def fix(h,n):
        h=runnable(h); h=re.sub(r'<img src="@@FIG@@([^"]+)"',lambda m:f'<img src="../assets/fig/{m[1]}" style="--w:{figw(m[1])}px"',h)
        def link(m):
            k=int(m[1])
            if k not in T: err.append(f'topic {n}: link to missing topic {k}'); return m[2]
            return f'<a href="../{CO[T[k]["course"]]["slug"]}/index.html#{T[k]["slug"]}">{E(T[k]["title"])}</a>'
        def sec(m):
            k=m[1]
            if k not in SEC[n]: return f'<a href="{T[n]["slug"]}-practice.html#{k}">{m[2]}</a>'
            return f'<a href="{SEC[n][k]["slug"]}.html#{k}">{m[2]}</a>'
        h=re.sub(r'<a href="@@S([^@"]+)@@">(.*?)</a>',sec,h)
        return re.sub(r'<a href="@@M(\d+)@@">(.*?)</a>',link,h)
    for n in order:
        t=T[n]; c=CO[t['course']]; secs={s['id']:s for s in MODS[n]}; used=set(); base=c['slug']+'/'; pr=t['slug']+'-practice.html'; where={s:l for l in by[n] for s in l['sections']}
        crumb=f'<p class="crumb"><a href="index.html">{E(c["name"])}</a> / <a href="index.html#{t["slug"]}">{E(t["title"])}</a></p>'
        for l in by[n]:
            toc=[];B='';sims=[x.split('>') for x in SM.get(l['id'],[])]; wc=0
            for x in sims:
                if x[0] not in SIMT: err.append(f"{l['id']}: unknown simulation {x[0]}")
                if len(x)>1 and x[1] not in l['sections']: err.append(f"{l['id']}: simulation {x[0]} placed in missing section {x[1]}")
                if x[0] not in [s[0] for s in SIMS]: SIMS.append((x[0],l,x[1] if len(x)>1 else ''))
            for s in l['sections']:
                if s not in secs: err.append(f"{l['id']}: missing section {s}"); continue
                x=secs[s]; used.add(s); h=fix(x['html'],n); wc+=len(strip(re.sub(r'<figure class="code".*?</figure>','',h,flags=re.S)).split())+60*h.count('<figure class="code')
                extra=''.join(simbox(q[0]) for q in sims if len(q)>1 and q[1]==s); toc.append((s,x['title']))
                h=re.sub(r'<div class="scroll">','<div class="scroll k">',h,count=1)
                if not re.search(r'class="[^"]*\bk"',h): h=re.sub(r'<p>','<p class="k">',h,count=1)
                nok='' if re.search(r'class="[^"]*\bk"',h) or extra else ' class="nok"'
                know(f"{l['key']}.{s}",l['key'],sid,c['name'],l['topic'],strip(x['title']),l['url']+'#'+s,plain(re.sub(r'@@[A-Z]+[^@]*@@','',x['html']))+''.join('\n\nIn an interview: '+strip(a) for a,b in x['interview'] if strip(a)[:60] not in plain(x['html'])))
                B+=f'<section{nok} id="{s}"><h2>{x["title"]}</h2>{h}{extra}</section>'
                INDEX.append(dict(t=strip(x['title']),w=f"{l['topic']}, {c['name']}",u=l['url']+'#'+s,x=strip(re.sub(r'<pre.*?</pre>','',x['html'],flags=re.S))[:420]+' '+' '.join(strip(q[1]) for q in x['subs'])))
                for k,(a,b) in enumerate(x['interview']): CARDS.append(dict(i=f"{l['key']}-{s}-{k}",k='talk',q=x['title'],a='“'+fix(a,n)+'”',n=fix(b,n),s=c['id'],u=l['url']+'#'+s,t=l['topic']))
            know(l['key'],l['key'],sid,c['name'],l['topic'],'What this lesson is about',l['url'],f"Lesson: {l['topic']}, in the course {c['name']}. {l['hook']} {l['lead']} {l['learn']}\n\n"+'\n'.join(f'Q: {a} A: {b}' for a,b in l['quiz']))
            INDEX.append(dict(t=l['topic'],w=f"Lesson, {c['name']}",u=l['url'],x=l['hook']+' '+l['lead']+' '+l['learn'],k=3,i=l['key'],c=c['id']))
            mc=''.join(f'<div class="mcq" data-q="{E(json.dumps(x,ensure_ascii=False))}"><p class="q">{E(x["q"])}</p></div>' for x in l['qs'])
            fl=''.join(f'<div class="qa" data-i="{l["key"]}-q{k}"><p class="q">{E(a)}</p><div class="ans" hidden><p>{E(b)}</p></div><div class="row"><button type="button" data-a="show">Show answer</button></div></div>' for k,(a,b) in enumerate(l['quiz']))
            for k,(a,b) in enumerate(l['quiz']): CARDS.append(dict(i=f"{l['key']}-q{k}",k='quiz',q=E(a),a=E(b),s=c['id'],u=l['url'],t=l['topic']))
            last=by[n][-1] is l; i=by[n].index(l); tp=c['topics'].index(n)
            pv=(by[n][i-1]['slug']+'.html',by[n][i-1]['topic']) if i else (T[c['topics'][tp-1]]['slug']+'-practice.html','Practice: '+T[c['topics'][tp-1]]['title']) if tp else ('index.html',c['name'])
            nx=(pr,'Practice: '+t['title']) if last else (by[n][i+1]['slug']+'.html',by[n][i+1]['topic'])
            vv=next((x for x in VIDS if x['lesson']==f"{sid}/{l['id']}"),None); v=vv['id'] if vv else ytid(STATE.get(l['id']) or l.get('youtube'))
            if vv: vv.update(url=l['url'],topic=l['topic'],c=c)
            mins=max(5,round(wc/120)); TOT['minutes']+=mins
            sibs=''.join(f'<a href="{q["slug"]}.html"{" aria-current=page" if q is l else ""}>{E(q["topic"])}</a>' for q in by[n])
            body=f"""<div class="learn"><aside class="toc"><nav aria-label="Lessons in this topic"><b>{E(t['title'])}</b>{sibs}<a href="{pr}">Practice</a><b>On this page</b>{''.join(f'<a href="#{a}">{b}</a>' for a,b in toc)}<a href="#check">Check yourself</a><a href="#notes">My notes</a></nav></aside>
<header class="head">{crumb}<h1>{E(l['hook'])}</h1><p class="lead">{E(l['lead'])} {E(l['learn'])}</p>
<div class="row"><button type="button" class="btn" id="quick" aria-pressed="false">Short version</button><button type="button" class="btn" id="done" data-id="{l['key']}">Mark as done</button><span class="meta">{mins} minutes, or 2 for the short version</span></div>{watch(v,vv) if v else ''}</header>
<article class="prose">{''.join(simbox(q[0]) for q in sims if len(q)==1)}{B}
<section id="check"><h2>Check yourself</h2>{mc}{fl}<p class="muted sm">Anything you miss comes back tomorrow in <a href="../practice.html">Practice</a>.</p></section>
<section id="notes"><h2>My notes</h2><p><label for="mynotes">Write it in your own words. Saved as you type, only in this browser.</label></p><textarea id="mynotes"></textarea></section>
<nav class="pager" aria-label="Previous and next lesson"><a href="{pv[0]}"><span>Previous</span><b>{E(pv[1])}</b></a><a class="nx" href="{nx[0]}"><span>Next</span><b>{E(nx[1])}</b></a></nav></article></div>"""
            files={SIMT[q[0]][2] for q in sims if q[0] in SIMT}|({'connected.js'} if 'jwt' in [q[0] for q in sims] else set()); files=sorted(files|({'learning.js'} if 'models.js' in files else set()))
            page(l['url'],f"{l['topic']}: {l['hook']}" if len(l['topic']+l['hook'])<64 and not l['hook'].lower().startswith(l['topic'].lower()[:6]) else l['hook'],l['lead']+' '+l['learn'],body,'../',scripts=(['sim.js']+['sims/'+f for f in files]) if files else (),attrs=f'data-s="{c["id"]}" data-lesson="{l["key"]}" data-url="{l["url"]}" data-title="{E(l["topic"])}"',katex='katex' in B,area=sid,
                 ld={'@context':'https://schema.org','@type':'BreadcrumbList','itemListElement':[{'@type':'ListItem','position':k+1,'name':a,'item':f'{BASE}/{b}'} for k,(a,b) in enumerate([(c['name'],c['slug']+'/'),(l['topic'],l['url'])])]} if BASE else None)
            if t.get('old'): moved(f"{sid}/{t['old']}/{l.get('old') or l['slug']}.html",l['url'])
        # practice page of the topic
        toc=[];B=''
        def add(x,title=None,h=None):
            nonlocal B; used.add(x['id']); toc.append((x['id'],title or x['title'])); B+=f'<section id="{x["id"]}"><h2>{title or x["title"]}</h2>{fix(h or x["html"],n)}</section>'
        A=list(secs.values()); find=lambda s:next((x for x in A if x['title']==s),None)
        rule=find('One-page rule sheet')
        if rule: add(rule,'Review sheet')
        for x in A:
            if x['title'] in('The connection map','Interview rapid-fire'): add(x)
        rule=rule or find('Interview rapid-fire')
        rows=[(strip(a),strip(b).rstrip('.')) for a,b in re.findall(r'<tr><t[hd][^>]*>(.*?)</t[hd]><td>(.*?)</td></tr>',rule['html'],flags=re.S) if 'katex' not in a+b and '<svg' not in a+b]
        rows=[(a,b) for a,b in rows if 2<=len(a)<=26 and 13<=len(b)<=74 and not words(a)&words(b)]
        if len(rows)>4 and n not in S.get('nopairs',[]): PAIRS.append(dict(t=t['title'],c=c['id'],u=base+pr,r=rows))
        st=find('Self-test'); used.add(st['id']); toc.append(('self-test','Self-test')); q,a=st['lists'][0],st['lists'][1]
        if len(q)!=len(a): err.append(f'topic {n}: self-test has {len(q)} questions and {len(a)} answers')
        B+='<section id="self-test"><h2>Self-test</h2><p>Say the answer first, then look.</p>'
        for k,(x,y) in enumerate(zip(q,a)):
            i=f'{"" if sid=="cs" else sid+"-"}m{n:02d}-{st.get("v","t")}{k}'; x,y=fix(x,n),fix(y,n)
            B+=f'<div class="qa" data-i="{i}"><p class="q">{x}</p><div class="ans" hidden><p>{y}</p></div><div class="row"><button type="button" data-a="show">Show answer</button></div></div>'
            CARDS.append(dict(i=i,k='quiz',q=x,a=y,s=c['id'],u=base+pr+'#self-test',t=t['title']))
        B+='</section>'
        for x in A:
            if x['title'].startswith('Mini project'):
                if x['id'] in where: p=where[x['id']]; toc.append(('project','Build something')); B+=f'<section id="project"><h2>Build something</h2><p>The project is part of the lesson <a href="{p["slug"]}.html#{x["id"]}">{E(p["topic"])}</a>.</p></section>'
                else: add(x,x['title'].replace('Mini project','Build something'))
            elif x['title'] in('Worked problems','Practice problems, solved','Practice ladder','Interview questions, answered'): add(x)
        add(find('Where this plugs into the series'),'Where these ideas appear again'); how=find('How to use this module'); used.add(how['id'])
        nm={re.sub(r'\W','',strip(x['title']).lower()):x['id'] for x in A}
        def sit(m):
            o=[]
            for z in re.split(r', (?=[A-Z])|; ',m[2]):
                k=re.sub(r'\W','',strip(z).lower()); i=nm.get(k) or next((v for a,v in nm.items() if len(k)>4 and k in a),None)
                o.append(f'<a href="{where[i]["slug"]}.html#{i}">{z}</a>' if i in where else f'<a href="#{i}">{z}</a>' if i and i in [a for a,_ in toc] else z)
            return f'<tr><td>{m[1]}</td><td>{", ".join(o)}</td></tr>'
        tb=re.search(r'<div class="scroll"><table>.*?</table></div>',how['html'],re.S)
        if tb: B+='<section id="find"><h2>Find it fast</h2>'+re.sub(r'<tr><td>(.*?)</td><td>(.*?)</td></tr>',sit,fix(tb[0],n)).replace('Go to</th>','Read</th>')+'</section>'; toc.append(('find','Find it fast'))
        INDEX.append(dict(t=f"{t['title']}: practice",w='Review sheet, self-test, project',u=base+pr,x='rule review sheet cheat sheet self-test mini project worked problems '+strip(rule['html'])[:900],k=1))
        nt=c['topics'][tp+1] if (tp:=c['topics'].index(n))+1<len(c['topics']) else None
        nx=(by[nt][0]['slug']+'.html','Next topic',T[nt]['title']) if nt else ('../'+CO[c['next']]['slug']+'/index.html','You reached the end. A good next course',CO[c['next']]['name']) if c.get('next') in CO else ('../courses.html','You reached the end','All courses')
        pg=f'<nav class="pager" aria-label="Previous and next"><a href="{by[n][-1]["slug"]}.html"><span>Previous</span><b>{E(by[n][-1]["topic"])}</b></a><a class="nx" href="{nx[0]}"><span>{nx[1]}</span><b>{E(nx[2])}</b></a></nav>'
        page(base+pr,f"{t['title']}: review sheet and practice",f"One-page review sheet, self-test and practice for {t['title']}.",f"""<div class="learn"><aside class="toc"><nav aria-label="On this page"><b>On this page</b>{''.join(f'<a href="#{a}">{b}</a>' for a,b in toc)}<b>Lessons</b>{''.join(f'<a href="{q["slug"]}.html">{E(q["topic"])}</a>' for q in by[n])}</nav></aside>
<header class="head">{crumb}<h1>Practice: {E(t['title'])}</h1><p class="lead">{"Everything worth remembering on one page. Then test yourself, and build something with it." if any(x["title"].startswith("Mini project") for x in A) else "Everything worth remembering on one page. Then test yourself."}</p></header><article class="prose">{B}{pg}</article></div>""",'../',attrs=f'data-s="{c["id"]}"',katex='katex' in B,area=sid)
        if t.get('old'): moved(f"{sid}/{t['old']}/practice.html",base+pr); moved(f"{sid}/{t['old']}/index.html",base+'index.html#'+t['slug'])
        miss=set(secs)-used
        if miss: err.append(f'topic {n}: sections shown nowhere: {sorted(miss)}')
        TOT['lessons']+=len(by[n]); TOT['programs']+=json.dumps(MODS[n]).count('data-run')+json.dumps(MODS[n]).count(' data-py')
    # course pages
    for c in S['courses']:
        handbook(sid,c,by,T)
        ls=[l for n in c['topics'] for l in by[n]]; ns=sum(l['c']==c['id'] for _,l,_ in SIMS); hrs=sum(T[n]['hours'] for n in c['topics']); nq=sum(len(l['qs']) for l in ls)
        c.update(_n=len(ls),_h=hrs,_k=' '.join(l['key'] for l in ls),_s=ns)
        tt=''.join(f"""<section class="topic" id="{T[n]['slug']}">{f'<h2>{E(T[n]["title"])}</h2><p class="muted">{E(T[n]["about"])}</p>' if len(c['topics'])>1 else '<h2>Lessons</h2>'}<ol class="lessons">{''.join(f'<li data-l="{l["key"]}"><a href="{l["slug"]}.html"><i class="cellm"></i><span><b>{E(l["topic"])}</b><small>{E(l["lead"])}</small></span></a></li>' for l in by[n])}<li class="pr"><a href="{T[n]['slug']}-practice.html"><i class="cellm"></i><span><b>Practice</b><small>{'Review sheet, self-test and a project' if sid=='ml' and n!=1 else 'The map, rapid-fire answers and a self-test' if sid=='ml' else 'Review sheet, self-test, worked problems and a project'}</small></span></a></li></ol></section>""" for n in c['topics'])
        hp=[CO[h] for h in c.get('helps',[]) if h in CO]
        side=f"""<aside class="cside"><div class="cov">{cover(c['id'])}</div><p class="prg" data-ls="{c['_k']}"><span class="pbar"><i></i></span><span class="cnt">{lessoncount(len(ls))}</span></p><a class="btn fill" id="cstart" data-order="{' '.join(l['key']+':'+l['slug'] for l in ls)}" href="{ls[0]['slug']}.html">Start the course</a><a class="btn" href="../practice.html#{c['id']}">Practise this course</a>{f'<a class="btn" href="handbook.html">Revision handbook</a>' if (C/sid/"handbook"/f"{c['id']}.json").exists() else ""}
<dl><div><dt>Study time</dt><dd>about {hrs} hours with exercises</dd></div><div><dt>Simulations</dt><dd>{ns}</dd></div><div><dt>Quick questions</dt><dd>{nq}</dd></div><div><dt>Before you start</dt><dd>{'Nothing needed. ' + ' and '.join(f'<a href="../{h["slug"]}/index.html">{E(h["name"])}</a>' for h in hp)+' will make it easier.' if hp else 'Nothing needed.'}</dd></div></dl></aside>"""
        page(c['slug']+'/index.html',c['name'],c['about'],f"""<div class="band"><div class="in course"><div class="chead"><p class="crumb"><a href="../{AREA[sid]["url"]}">{AREA[sid]["name"]}</a></p><h1>{E(c['name'])}</h1><p class="lead">{E(c['about'])}</p><h2 class="h4">When you finish, you can</h2><ul class="can">{''.join(f'<li>{E(x)}</li>' for x in c['learn'])}</ul></div>{side}<div class="ctop">{tt}</div></div></div>""",'../',attrs=f'data-s="{c["id"]}"',area=sid,
            ld={'@context':'https://schema.org','@type':'Course','name':c['name'],'description':c['about'],'url':f"{BASE}/{c['slug']}/",'isAccessibleForFree':True,'inLanguage':'en','provider':{'@type':'Organization','name':site['name'],'url':BASE+'/'},'offers':{'@type':'Offer','category':'Free','price':0,'priceCurrency':'INR'},'hasCourseInstance':{'@type':'CourseInstance','courseMode':'Online','courseWorkload':f'PT{hrs}H'}} if BASE else None)
        INDEX.append(dict(t=c['name'],w='Course',u=c['slug']+'/index.html',x=c['about']+' '+' '.join(c['learn']),k=6))
        for n in c['topics']: INDEX.append(dict(t=T[n]['title'],w='Topic, '+c['name'],u=c['slug']+'/index.html#'+T[n]['slug'],x=T[n]['about'],k=4))
    if sid=='cs': moved('cs/index.html','paths.html'); moved('cs/simulations.html','simulations.html')
for s in SER: series(s)
TOT['online']=sum(x.read_text(encoding='utf-8').count(' data-run>') for x in D.rglob('*.html'))
def book(c,root=''): return f"""<a class="book" data-area="{c['sid']}" data-s="{c['id']}" data-ls="{c['_k']}" href="{root}{c['slug']}/index.html"><span class="cov">{cover(c['id'])}</span><b>{E(c['name'])}</b><small>{E(c['about'])}</small><span class="pbar"><i></i></span><span class="cnt">{lessoncount(c['_n'])}, {c['_h']} hours</span></a>"""
def shelf(sid,plan=False): return '<div class="shelf">'+''.join(book(c) for c in SER[sid]['courses'])+''.join(f'<div class="book soon"><span class="cov">{cover(p["id"])}</span><b>{E(p["name"])}</b><small>In preparation. It will be a course of its own, like the others.</small></div>' for p in PLAN if plan)+'</div>'
idea='feedback.html?kind=idea' if ON else 'about.html'
page('courses.html','Courses',f"{len(ALLC)} free courses in computer science and machine learning. Each one stands alone, so start with any of them.",f"""<div class="band"><div class="in"><h1>Courses</h1><p class="lead">Each course stands on its own. Start with the one you need today.</p>{''.join(f'<section class="arow" data-area="{k}"><h2><a href="{AREA[k]["url"]}">{AREA[k]["name"]}</a></h2>{shelf(k)}</section>' for k in SER)}<p class="muted" style="margin-top:34px">Missing a subject? <a href="{idea}">Suggest a course</a>.</p></div></div>""",'',cur='courses.html')
def pathrows(only=None): return [(p,S) for k,S in SER.items() for p in S['paths'] if only in(None,k)]
def ph(p,S): return sum(S['_T'][n]['hours'] for n in p['topics'])
def goals(k): return f'<fieldset class="goalset" data-area="{k}"><legend>{AREA[k]["name"]}</legend>'+''.join(f'<label class="goal"><input type="radio" name="goal" value="{p["id"]}" data-m="{" ".join(k+str(n) for n in p["topics"])}"{" checked" if k=="cs" and i==0 else ""}><span><b>{E(p["name"])}</b><small>{E(p["about"])}</small></span></label>' for i,(p,S) in enumerate(pathrows(k)))+'</fieldset>'
lines=''.join(f"""<li class="st" data-area="{k}" data-m="{k}{n}" data-h="{t['hours']}" data-s="{t['course']}" data-ls="{' '.join(l['key'] for l in S['_by'][n])}"><i></i><div><h3><a href="{CO[t['course']]['slug']}/index.html#{t['slug']}">{E(t['title'])}</a></h3><p>{E(CO[t['course']]['name'])}</p><div class="dots">{''.join(f'<a data-l="{l["key"]}" href="{l["url"]}">{E(l["topic"])}</a>' for l in S['_by'][n])}</div></div></li>""" for k,S in SER.items() for n,t in S['_T'].items())
page('paths.html','Paths','Pick a goal and get a week-by-week estimate: coding interviews, core CS rounds, backend, system design, machine learning, LLMs and agents.',f"""<div class="band"><div class="in"><h1>Paths</h1><p class="lead">Preparing for something? Pick it, say how many hours you have, and follow the line.</p><div class="goals">{''.join(goals(k) for k in SER)}</div><div class="planner"><label for="hrs">Hours a week: <b id="hv">10</b></label><input type="range" id="hrs" min="2" max="50" value="10"><p id="plan" aria-live="polite"></p></div><ol class="line">{lines}</ol></div></div>""",'',cur='paths.html')
g=''
for c in ALLC:
    it=[(i,l,a) for i,l,a in SIMS if l['c']==c['id']]
    if it: g+=f'<section class="simg" data-s="{c["id"]}" data-area="{c["sid"]}"><h2>{E(c["name"])}</h2><div class="simlist">'+''.join(f'<a href="{l["url"]}{"#"+a if a else ""}"><b>{E(SIMT[i][0])}</b><small>{E(SIMT[i][1])}</small></a>' for i,l,a in it)+'</div></section>'
for i,l,a in SIMS: INDEX.append(dict(t=SIMT[i][0],w='Simulation, '+l['topic'],u=l['url']+('#'+a if a else ''),x=SIMT[i][1],k=2))
page('simulations.html','Simulations',f'{len(SIMS)} interactive simulations of computer science and machine learning ideas.',f'<div class="band"><div class="in"><h1>Simulations</h1><p class="lead">{len(SIMS)} things to try. Most take your own input, and each one sits inside the lesson that explains it.</p><input class="field" id="sf" type="search" placeholder="Filter: tree, cache, lock" aria-label="Filter simulations"><p class="seg fit" id="sarea"><button type="button" data-v="" aria-pressed="true">All</button>{''.join(f'<button type="button" id="{k}" data-v="{k}" aria-pressed="false">{AREA[k]["name"]}</button>' for k in SER)}</p>{g}</div></div>','',cur='simulations.html')
def demo(L):
    L=[(i,n) for i,n in L if i in SIMT]
    return f"""<div class="demo"><div class="tabs" role="group" aria-label="Choose a simulation">{''.join(f'<button type="button" data-demo="{i}" data-f="{SIMT[i][2]}" data-t="{E(SIMT[i][0])}" data-d="{E(SIMT[i][1])}" aria-pressed="{"true" if k==0 else "false"}">{E(n)}</button>' for k,(i,n) in enumerate(L))}</div>{simbox(L[0][0],True)}</div>"""
def routes(k): return '<table class="routes">'+''.join(f'<tr><td><a href="paths.html#{p["id"]}">{E(p["name"])}</a><small>{E(p["about"])}</small></td><td>{ph(p,S)} hours</td></tr>' for p,S in pathrows(k))+'</table>'
def nums(k): S=SER[k]; return sum(c['_n'] for c in S['courses']),sum(l['key'].startswith('ml-')==(k=='ml') for _,l,_ in SIMS)
TELL=dict(cs=('How computers work, and how to build with them: algorithms, systems, networks, databases, web and design.','Computer Science','From a single bit to a system that serves millions. Each course starts with something you can try, then gives the reason, then the code.',[('sorting','Sorting'),('deadlock','Deadlock'),('tcp','TCP'),('btree','Database index'),('eventloop','Event loop')]),
 ml=('How machines learn from data: maths, models, deep learning, language models and agents.','Machine Learning','From one straight line to agents you can trust. The programs were really run, so the numbers you read are the ones they printed.',[('gd','Gradient descent'),('fit','Overfitting'),('kmeans','k-means'),('split','Decision tree'),('knn','Neighbours')]))
for k,S in SER.items():
    nl,ns=nums(k); t=TELL[k]
    page(AREA[k]['url'],AREA[k]['name'],f"{len(S['courses'])} free {AREA[k]['name'].lower()} courses with {nl} short lessons and {ns} simulations. {t[0]}",f"""<div class="ahead"><div class="in hero"><div><h1>{t[1]}</h1><p class="lead">{t[2]}</p><p class="anum"><b>{len(S['courses'])}</b> courses <b>{nl}</b> lessons <b>{ns}</b> simulations</p><nav class="alinks" aria-label="In this area"><a href="#courses">Courses</a><a href="#paths">Paths</a><a href="simulations.html#{k}">Simulations</a><a href="practice.html#{k}">Practice</a><a href="handbooks.html#{k}">Handbooks</a></nav></div>{demo(t[3])}</div></div>
<div class="band" id="courses"><div class="in"><h2>Courses</h2><p class="muted subt">Each one stands alone. None of them asks you to finish another first.</p>{shelf(k)}</div></div>
<div class="band rule" id="paths"><div class="in split"><div><h2>Not sure where to begin?</h2><p class="muted subt">A path picks topics from several courses and plans them into your week.</p></div>{routes(k)}</div></div>""",'',cur=AREA[k]['url'],scripts=['sim.js','sims/'+SIMT[t[3][0][0]][2]],area=k,
      ld={'@context':'https://schema.org','@type':'ItemList','name':AREA[k]['name']+' courses','itemListElement':[{'@type':'ListItem','position':q+1,'url':f"{BASE}/{c['slug']}/",'name':c['name']} for q,c in enumerate(S['courses'])]} if BASE else None)
    INDEX.append(dict(t=AREA[k]['name'],w='All courses of this area',u=AREA[k]['url'],x=t[0]+' '+k,k=7))
def door(k):
    S=SER[k]; nl,ns=nums(k)
    return f"""<section class="door" data-area="{k}"><h2><a href="{AREA[k]['url']}">{AREA[k]['name']}</a></h2><p>{E(TELL[k][0])}</p><ul>{''.join(f'<li><a href="{c["slug"]}/index.html">{E(c["name"])}</a></li>' for c in S['courses'])}</ul><p class="dn">{nl} lessons, {ns} simulations</p><a class="btn" href="{AREA[k]['url']}">Open {AREA[k]['name']}</a></section>"""
for v in VIDS:
    if 'url' not in v: err.append(f"video {v['id']} names a lesson that does not exist: {v['lesson']}")
SUB=f'<a class="btn fill" href="{YT}?sub_confirmation=1" rel="noopener">Subscribe on YouTube</a>' if YT else ''
HOMEV=f"""<div class="band rule" id="videos"><div class="in"><div class="vtop"><div><h2>Prefer to watch?</h2><p>Short videos, about 6 to 13 minutes each, that follow the lessons one by one. Some are uploaded already, and the rest are coming soon on our channel.</p></div><div class="row">{SUB}<a class="btn" href="videos.html">See the videos</a></div></div><ul class="vids">{''.join(vcard(v) for v in list({x['c']['id']:x for x in VIDS}.values())[-4:])}</ul></div></div>
""" if VIDS else ''
if VIDS:
    gr=[]
    for v in VIDS:
        if not gr or gr[-1][0] is not v['c']: gr.append((v['c'],[]))
        gr[-1][1].append(v)
    page('videos.html','Videos','Short videos on computer science and machine learning, each next to its lesson.',f"""<div class="band"><div class="in"><div class="vtop"><div><h1>Videos</h1><p class="lead">Each video follows one lesson. Watch it, then try the simulation and the questions on the lesson page. Some are uploaded already, and the rest are coming soon.</p></div><div class="row">{SUB}{f'<a class="btn" href="{YT}" rel="noopener">Open the channel</a>' if YT else ''}</div></div>
{''.join(f'<section class="vsec"><h2><a href="{c["slug"]}/index.html">{E(c["name"])}</a></h2><ul class="vids">'+''.join(vcard(v) for v in L)+'</ul></section>' for c,L in gr)}</div></div>""",'','videos.html')
page('index.html',f"{site['name']}: computer science and machine learning you can see",f"Free courses in computer science and machine learning with {len(SIMS)} interactive simulations, {TOT['lessons']} short lessons, real programs and daily practice.",f"""<div class="band"><div class="in hero"><div><h1>Hard ideas make sense once you see them move</h1><p class="lead">Free courses in computer science and machine learning. Each idea starts with something you can try, then the reason it works, then real code with its real output.</p><div class="row"><a class="btn fill" id="cont" href="#doors">Choose a subject</a><a class="btn" href="practice.html">Today’s challenge</a></div></div>{demo([('grid','Find a path'),('gd','Learn a weight'),('sorting','Sort'),('kmeans','Find groups'),('btree','Database index')])}</div></div>
<div class="band doors" id="doors"><div class="in">{''.join(door(k) for k in SER)}</div></div>
{HOMEV}<div class="band rule tint"><div class="in ask"><div><h2>One question from today’s challenge</h2><p>There are eight a day for each subject, new every morning. They are situations and small programs, the kind you meet at work or in an interview. What you miss comes back until you know it.</p><a class="btn" href="practice.html">Take today’s challenge</a></div><div id="onehome"></div></div></div>
<div class="band rule"><div class="in split"><div><h2>Preparing for something?</h2><p class="muted subt">A path picks topics from several courses and plans them into your week.</p></div><div>{''.join(f'<h3 class="rh">{AREA[k]["name"]}</h3>'+routes(k) for k in SER)}</div></div></div>
<div class="band rule"><div class="in split"><div><h2>What comes next</h2></div><div class="plain"><p>The aim is one place for every subject around computing, taught the same way: see it, understand it, run it, remember it. New courses join as they are finished.</p><p><a href="{idea}">Suggest a course</a> or read <a href="about.html">how the site works</a>.</p></div></div></div>""",'',scripts=['sim.js','sims/'+SIMT['grid'][2]],head=f'<meta name="claude:search" content="CSE Concepts, a learning platform with two areas, computer science and machine learning, {len(ALLC)} independent courses, {TOT["lessons"]} lessons and {len(SIMS)} interactive simulations of algorithms, operating systems, networks, databases, system design, gradient descent, clustering, neural networks, language models and agents. Learners pick a course, step through visualisations, read lessons with code, run Python in the page, take a daily challenge, match pairs, revise with handbooks and follow goal paths. Navy and gold brand, light reading pages with colour and font settings. Similar to a course platform, tutorial site or algorithm visualiser.">',
  ld={'@context':'https://schema.org','@type':'WebSite','name':site['name'],'url':BASE+'/'} if BASE else None)
HB=[c for c in ALLC if c.get('_hb')]
def hbrows(k): return ''.join(f'<li data-s="{c["id"]}"><a class="hbl" href="{c["slug"]}/handbook.html"><span class="cov">{cover(c["id"])}</span><span><b>{E(c["name"])}</b><small>{E(c["_hb"]["line"])}</small></span></a><div><ol class="tape mini" data-plan="{c["id"]}"><li></li><li></li><li></li><li></li><li></li></ol>'+(f'<a data-pdf href="assets/handbooks/{c["slug"]}.pdf" download="CSE-Concepts-{c["slug"]}-handbook.pdf">PDF</a>' if (H/'src/static/handbooks'/(c['slug']+'.pdf')).exists() else '')+'</div></li>' for c in HB if c['sid']==k)
page('handbooks.html','Revision handbooks','A short handbook for every course: the story, one line per lesson, formulas, traps and a plan to remember it.',f"""<div class="band"><div class="in"><h1>Revise</h1><p class="lead">Every course has a small handbook: its story, one line from each lesson, the formulas, the traps, and a test for each thing you should now be able to do.</p>
<p id="hbdue" class="note" hidden></p>
{''.join(f'<section class="arow" id="{k}" data-area="{k}"><h2>{AREA[k]["name"]}</h2><ul class="hbs">'+hbrows(k)+'</ul></section>' for k in SER if any(c['sid']==k for c in HB))}
<section class="how"><h2>How to remember a whole course</h2><ol><li><b>Learn the story first.</b> Six to eight words in order. If you can say them, you can find everything else.</li><li><b>Hide the answers and say them aloud.</b> Trying to recall is what makes it stay. Reading again only feels like learning.</li><li><b>Write the formulas on blank paper.</b> For each one, say when you would use it.</li><li><b>Do the tests at the end.</b> They are small tasks, one for each outcome of the course.</li><li><b>Come back after 1, 3, 7, 16 and 35 days.</b> Ten minutes each time. Start the plan in a handbook and it will tell you the day.</li></ol></section></div></div>""",'',cur='handbooks.html')
page('about.html','About','What CSE Concepts is, how lessons are made, and what it stores.',f"""<div class="band"><div class="in"><h1>About {E(site['name'])}</h1><div class="prose about"><p class="lead">A free place to learn computer science and machine learning by seeing them work.</p>
<section><h2>How a lesson works</h2><p>It opens with a simulation or a puzzle, because a good question makes the answer stick. Then comes the reason, a program with the output it really printed, and what you would say about it in an interview. The short version of each lesson takes about two minutes, for the day before an exam.</p></section>
<section><h2>Courses are independent</h2><p>You can begin with any course. When a lesson uses an idea from somewhere else, it links to it, and you decide whether to follow. Paths are there for people who want a plan.</p></section>
<section><h2>Practice that remembers for you</h2><p>Questions you miss return the next day. Those you know come back after 1, 3, 7, 16 and 35 days, just before you would forget them.</p></section>
<section><h2>What it knows about you</h2><p>There is no advertising and no tracking script. {"You can read, run and practise everything without an account; progress then stays in your own browser. If you sign in, your progress and your chats with the study partner are kept in your account so that they follow you to other devices." if ON else "Progress, notes and settings are kept by your own browser, on your device. Clearing the browser’s data removes them, so copy your progress from the Practice page now and then."} The <a href="privacy.html">privacy page</a> has the details.</p></section>
{'<section><h2>The study partner</h2><p>Press Ask on any page. It answers from the lessons here and shows which ones it used. When the lessons do not cover something, it says so and gives a general answer. It can also quiz you and tell you what to revise.</p></section>' if ON else ''}
<section><h2>Mistakes and ideas</h2><p>Found something wrong or unclear? <a href="feedback.html?kind=mistake">Tell us</a>. You can also <a href="{idea}">suggest a course</a>. No account is needed.</p></section></div></div></div>""",'',cur='about.html')
if ON:
    page('feedback.html','Tell us','Report a mistake, suggest a course or ask a question about the site.',f'''<div class="band"><div class="in acct"><h1>Tell us</h1><p class="lead">A mistake in a lesson, a course you want, or anything else about the site. Only the person who runs the site can read this.</p>
<form id="fb" data-url="{E(SB['url'])}" data-key="{E(SB['key'])}"><label>What is it about?<select name="kind"><option value="mistake">A mistake</option><option value="idea">An idea for a course</option><option value="other">Something else</option></select></label><label>Page, if it is about one<input name="page" maxlength="200" autocomplete="off"></label><label>Your message<textarea name="body" required minlength="5" maxlength="2000"></textarea></label><label class="hp" aria-hidden="true">Leave this empty<input name="site2" tabindex="-1" autocomplete="off"></label><p class="muted sm">No name or email is needed. Leave out private details, because we cannot reply to you.</p><button class="btn fill">Send</button><p class="msg" role="status"></p></form></div></div>''','',attrs='data-quiet="1"',after='<script src="assets/feedback.js"></script>')
page('privacy.html','Privacy and rules','What CSE Concepts stores, where it goes, and how to delete it.',f"""<div class="band"><div class="in"><h1>Privacy and rules</h1><div class="prose about">
<section><h2>Without an account</h2><p>Progress, notes and settings are kept by your own browser, on your device. We cannot see them. There is no advertising and no tracking script.</p></section>
{f"""<section><h2>With an account</h2><p>You can sign in with Google{" or with an email and password" if SB.get("email_login") else ""}. We then store your name, your email address, your progress and notes, and your chats with the study partner. They are kept in a database at Supabase, and only you can open them. We use them to run the site: to save your progress, to answer you and to count the daily limit. From Google we receive your name, email address and profile picture link, and nothing else from your Google account. We do not sell or share this data, and we do not use it for advertising.</p></section>
<section><h2>Your questions to the study partner</h2><p>Your question, the last few messages of that chat and matching passages from our lessons are sent to an AI service, which writes the answer. We use free plans of Google Gemini and Groq, and sometimes DeepSeek. Your name and email are not sent. <b>On its free plan Google may use questions to improve its products, and people may read them. So do not write anything private in a question</b>, such as names, phone numbers, passwords or health details.</p><p>The person who runs the site can see questions that were marked “Not right”, or that no lesson could answer, without names, to improve the lessons.</p></section>
<section><h2>Delete or take your data</h2><p>On the <a href="account.html">account page</a> you can download everything, delete your chats, or delete the account. Deleting the account removes your profile, progress and chats at once. Backups at the hosting company disappear on their own schedule.</p></section>""" if ON else ""}
<section><h2>Other services the site uses</h2><p>The site is hosted on GitHub Pages, which keeps ordinary server logs. “Run it” on a Python program downloads Python from the jsDelivr network and runs it on your own device. “Edit and run” opens Compiler Explorer. Videos load from YouTube only when you press the button.</p></section>
<section><h2>Rules</h2><p>Use the site to learn. Do not try to break it, use other people’s accounts, or send automatic questions. AI answers can be wrong: check them against the lesson before an exam or real work. If you are under 18, ask a parent or guardian before you make an account. The lessons are offered as they are, without a guarantee.</p></section>
<section><h2>Questions</h2><p>Use the <a href="feedback.html?kind=other">message form</a>. Only the person who runs the site can read it. We keep your message and the page it is about. To stop spam we also keep a code made from your internet address; it cannot be turned back into the address and it changes every day.</p></section></div></div></div>""",'')
if ON:
    page('account.html','Your account','Sign in to keep your progress on every device and to use the study partner.','<div class="band"><div class="in acct"><h1>Your account</h1><p class="lead">Sign in to ask the study partner and to keep your progress on every device. Lessons and practice stay open without an account.</p><div id="account"><p class="wait">One moment</p></div></div></div>','',attrs='data-quiet="1"',head='<meta name="robots" content="noindex">')
    page('admin.html','Admin','For the person who runs the site.','<div class="band"><div class="in acct wideacct"><h1>Admin</h1><div id="admin"><p class="wait">One moment</p></div></div></div>','',attrs='data-quiet="1"',head='<meta name="robots" content="noindex">',after='<script src="assets/admin.js"></script>')
opts=''.join(f'<optgroup label="{AREA[k]["name"]}"><option value="{k}">All of {AREA[k]["name"]}</option>'+''.join(f'<option value="{c["id"]}">{E(c["name"])}</option>' for c in S['courses'])+'</optgroup>' for k,S in SER.items())
page('practice.html','Practice','A daily challenge, quick quizzes, predict-the-output, matching pairs, spoken interview drills and spaced review.',f"""<div class="band"><div class="in"><div id="lobby"><div class="phead"><div><h1>Practice</h1><p class="lead">Ten minutes a day beats three hours on Sunday.</p></div><div class="streak"><div class="tape" id="week" aria-hidden="true"></div><p id="streak"></p></div></div>
<h2 class="h4">Today’s challenge</h2><div class="dailies">{''.join(f'<button type="button" class="daily" data-play="daily" data-a="{k}" data-area="{k}"><span><b>{AREA[k]["name"]}</b><small>Eight questions, new every day.</small></span><em>Start</em></button>' for k in SER)}</div>
<label class="cf" for="sub">Practise from <select id="sub" class="field"><option value="all">all courses</option>{opts}</select></label>
<div class="games"><button type="button" data-play="quiz"><b>Quick quiz</b><small>Ten situations. What would you do?</small></button><button type="button" data-play="code"><b>What does it print?</b><small>Read a short program and call the output.</small></button><button type="button" data-play="pairs"><b>Match the pairs</b><small>Five ideas, five meanings, against the clock.</small></button><button type="button" data-play="talk"><b>Explain it aloud</b><small>Two minutes on one question, like a real interview.</small></button><button type="button" data-play="due"><b>Review</b><small class="due"></small></button></div>
<p id="hbdue" class="note" hidden></p><div class="prow"><section class="prog2"><h2>Your last 12 weeks</h2><div id="heat"></div><p id="stat" class="muted"></p></section><section class="prog2"><h2>How strong you are</h2><div id="strong"></div></section></div>
<section class="prog2"><h2>My notes</h2><div id="allnotes"></div></section>
<details class="xfer"><summary>Move my progress and notes to another device</summary><p>Copy the text on this device, paste it on the other one, then press "Add progress".</p><textarea id="code" rows="4" aria-label="Progress code"></textarea><div class="row" style="margin-top:10px"><button type="button" class="pill" id="export">Copy my progress</button><button type="button" class="pill" id="import">Add progress</button><span id="moved" aria-live="polite"></span></div></details></div>
<div id="play" hidden><div class="pbarrow"><button type="button" class="txt" id="quit">← All practice</button><span id="pname"></span><span id="pos"></span></div><div class="tape" id="ptape" aria-hidden="true"></div><div id="deck" aria-live="polite"></div></div></div></div>""",'',scripts=['practice.js'],cur='practice.html',katex=True)
ids=[c['i'] for c in CARDS+QS]; dup={i for i in ids if ids.count(i)>1} if len(ids)<9999 else set()
if dup: err.append(f'duplicate card ids: {sorted(dup)[:5]}')
js=lambda n,o:'window.%s=%s;'%(n,json.dumps(o,ensure_ascii=False,separators=(',',':')).replace('</','<\\/').replace('\u2028',' '))
(D/'assets/cards.js').write_text(js('CARDS',CARDS),encoding='utf-8'); (D/'assets/index.js').write_text(js('INDEX',INDEX),encoding='utf-8'); (D/'assets/questions.js').write_text(js('QS',QS)+js('PAIRS',PAIRS)+js('COURSES',{c['id']:c['name'] for c in ALLC})+js('AREAS',{c['id']:c['sid'] for c in ALLC}),encoding='utf-8')
page('404.html','Page not found','This page does not exist.','<div class="band"><div class="in"><h1>This page does not exist</h1><p class="lead">It may have moved. Try the <a href="'+(BASE+'/' if BASE else '')+'courses.html">courses</a>, or press / to search.</p></div></div>',BASE+'/' if BASE else '')
for c in ALLC:
    ls=[l for n in c['topics'] for l in SER[c['sid']]['_by'][n]]
    know('course-'+c['id'],'course-'+c['id'],c['sid'],c['name'],c['name']+' (whole course)','What the course teaches',c['slug']+'/index.html',f"The course {c['name']} on CSE Concepts. {c['about']} After it you can: "+'; '.join(c['learn'])+'. Lessons in order: '+'; '.join(l['topic'] for l in ls)+'.')
for f in sorted((C/'extra').glob('*.json')) if (C/'extra').exists() else []:   # made by tools/pdf_to_kb.py
    for r in J(f): know(r['id'],r['lesson'],r['area'],r['course'],r['topic'],r['section'],r['url'],r['body'])
v=[r['id'] for r in KB]
if len(set(v))<len(v): err.append('two passages of the knowledge base share an id')
(D/'assets/kb.json').write_text(json.dumps(KB,ensure_ascii=False,separators=(',',':')),encoding='utf-8')
(D/'manifest.webmanifest').write_text(json.dumps(dict(name=site['name'],short_name='CSE Concepts',start_url='index.html',scope='./',display='standalone',background_color='#ffffff',theme_color='#111827',icons=[dict(src=f'assets/icon-{n}.png',sizes=f'{n}x{n}',type='image/png') for n in (192,512)])),encoding='utf-8')
(D/'sw.js').write_text((H/'src/sw.js').read_text().replace('@@V@@',datetime.datetime.now().strftime('%Y%m%d%H%M')),encoding='utf-8'); (D/'.nojekyll').write_text('')
CLEAN=lambda p:re.sub(r'(^|/)index\.html$',r'\1',p)
if BASE:
    now=datetime.date.today().isoformat(); (D/'sitemap.xml').write_text('<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'+''.join(f'<url><loc>{BASE}/{CLEAN(p)}</loc><lastmod>{now}</lastmod></url>' for p in pages if p not in('404.html','account.html','admin.html'))+'</urlset>'); (D/'robots.txt').write_text(f'User-agent: *\nAllow: /\nSitemap: {BASE}/sitemap.xml\n')
# checks: every internal link and anchor must exist
anch={p:set(re.findall(r'\bid="([^"]+)"',(D/p).read_text(encoding='utf-8'))) for p in pages}
for p in pages:
    if p=='404.html': continue
    t=re.sub(r'<pre.*?</pre>|<script.*?</script>','',(D/p).read_text(encoding='utf-8'),flags=re.S)
    if '@@' in t: err.append(f'{p}: unresolved marker')
    for u in set(re.findall(r'(?:href|src)="([^"]*)"',t)):
        if re.match(r'https?:|mailto:|#$',u): continue
        f,_,a=u.partition('#'); f=f.split('?')[0]; q=(D/p).parent/f if f else D/p
        if not q.exists(): err.append(f'{p}: broken link {u}'); continue
        k=str(q.resolve().relative_to(D.resolve()))
        if a and k in anch and a not in anch[k] and k not in('paths.html','practice.html'): err.append(f'{p}: missing anchor {u}')
print(len(KB),'passages for the assistant',end=', '); print(json.dumps(TOT),len(SIMS),'simulations,',len(QS),'questions,',len(PAIRS),'pair sets,',len(CARDS),'cards,',len(pages),'pages,',len(stubs),'old addresses kept')
print('\n'.join(['PROBLEMS:']+err[:40]) if err else 'No problems found.'); sys.exit(bool(err))
