#!/usr/bin/env python3
"""Builds the website into dist/.   python3 build.py [--state path/to/state.json]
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
    if not f.endswith('.svg'): return 640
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
def page(path,title,desc,body,root,cur='',scripts=(),attrs='',head='',katex=False):
    nav=''.join(f'<a href="{root}{u}"{" aria-current=page" if u==cur else ""}>{t}</a>' for t,u in NAV)
    can=f'<link rel="canonical" href="{BASE}/{path}">' if BASE else ''
    up=E(path if path!='index.html' else '')
    og=f'<meta property="og:image" content="{BASE}/assets/og.png"><meta property="og:url" content="{BASE}/{up}"><meta name="twitter:card" content="summary_large_image">' if BASE else ''
    foot=(f'<p>Found a mistake? <a href="{E(site["repo"])}/issues/new?title={quote("Mistake: "+title)}">Tell me on GitHub</a>.</p>' if site.get('repo') else '')
    doc=f'''<!DOCTYPE html>
<html lang="en" data-root="{root}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{E(title)}</title>{head}<meta name="description" content="{E(desc[:300])}">{can}
<meta property="og:title" content="{E(title)}"><meta property="og:description" content="{E(desc[:200])}"><meta property="og:site_name" content="{E(site['name'])}">{og}
<link rel="icon" href="{root}assets/icon.svg" type="image/svg+xml"><link rel="apple-touch-icon" href="{root}assets/icon-192.png"><link rel="manifest" href="{root}manifest.webmanifest"><meta name="theme-color" content="#ffffff">{f'<link rel="stylesheet" href="{root}assets/katex/katex.min.css">' if katex else ''}<link rel="stylesheet" href="{root}assets/site.css">
<script>try{{const p=JSON.parse(localStorage.getItem('blueprint-for-cs')||'{{}}'),d=document.documentElement;if(['dark','light','sepia'].includes(p.theme))d.dataset.theme=p.theme;if(['s','l','xl'].includes(p.size))d.dataset.size=p.size}}catch(e){{}}</script></head>
<body {attrs}><a class="skip" href="#main">Skip to content</a>
<header class="top"><a class="logo" href="{root}index.html"><img src="{root}assets/icon.svg" alt="" width="24" height="24">{E(site['name'])}</a><nav aria-label="Main">{nav}</nav><button type="button" class="sbtn">Search <kbd>/</kbd></button>
<details class="aa"><summary aria-label="Reading settings">Aa</summary><div><span class="muted">Text size</span><div class="row" data-set="size"><button type="button" data-v="s">Small</button><button type="button" data-v="">Normal</button><button type="button" data-v="l">Large</button><button type="button" data-v="xl">Huge</button></div><span class="muted">Page</span><div class="row" data-set="theme"><button type="button" data-v="light">White</button><button type="button" data-v="sepia">Paper</button><button type="button" data-v="dark">Dark</button></div></div></details></header>
<main id="main">{body}</main>
<footer class="band foot"><div class="in"><div><p>{E(site['name'])}. Your progress and notes stay in this browser; there is no account.</p>{foot}</div><ul>{''.join(f'<li><a href="{root}{u}">{t}</a></li>' for t,u in NAV)}</ul></div></footer>
<dialog id="search" aria-label="Search"><form><input id="si" type="search" placeholder="deadlock, B+ tree, JWT" aria-label="Search all lessons" autocomplete="off"><button type="button" id="sx">Close</button></form><div id="hits"></div></dialog>
{''.join(f'<script src="{root}assets/{s}"></script>' for s in scripts)}<script src="{root}assets/app.js"></script></body></html>'''
    p=D/path; p.parent.mkdir(parents=True,exist_ok=True); p.write_text(doc,encoding='utf-8'); pages.append(path)
SER={s['id']:J(C/s['id']/'series.json') for s in site['series'] if s['status']=='live'}
MAIN=next(iter(SER)); NAV=[('Roadmap',f'{MAIN}/index.html'),('Simulations',f'{MAIN}/simulations.html'),('Practice','practice.html')]
if D.exists(): shutil.rmtree(D)
(D/'assets').mkdir(parents=True); shutil.copytree(H/'src/static',D/'assets',dirs_exist_ok=True); shutil.copytree(C/'figures',D/'assets/fig')
CARDS=[];INDEX=[];STATS={}
def simbox(i,auto=False): return f'<div class="sim" data-sim="{i}"{" data-auto" if auto else ""}><header><h3>{E(SIMT[i][0])}</h3><p>{E(SIMT[i][1])}</p></header><noscript><p class="note">This simulation needs JavaScript.</p></noscript></div>'
def series(sid):
    S=SER[sid]; L=J(C/sid/'lessons.json'); SM=J(C/sid/'sims.json'); mods={m['n']:m for m in S['modules']}; subj={s['id']:s for s in S['subjects']}; order=S['paths'][0]['modules']
    by={}; [by.setdefault(l['module'],[]).append(l) for l in L]
    for l in L: l['slug']=slug(l['topic']); l['url']=f"{sid}/{mods[l['module']]['slug']}/{l['slug']}.html"; l['key']=l['id'] if sid=='cs' else sid+'-'+l['id']
    seq=[l for n in order for l in by[n]]; total=0
    def fix(h,n,root='../../'):
        h=runnable(h)
        h=re.sub(r'<img src="@@FIG@@([^"]+)"',lambda m:f'<img src="{root}assets/fig/{m[1]}" style="--w:{figw(m[1])}px"',h)
        def m(x):
            k=int(x[1])
            if k not in mods: err.append(f'module {n}: link to missing module {k}'); return '#'
            return '../'+mods[k]['slug']+'/index.html'
        def t(x): k=int(x[1]); return f'<a title="{E(mods[k]["title"])}" href="@@M{k}@@">' if k in mods else x[0]
        return re.sub(r'@@M(\d+)@@',m,re.sub(r'<a href="@@M(\d+)@@">',t,h))
    for n in order:
        M=mods[n]; sb=subj[M['subject']]; secs={s['id']:s for s in J(C/sid/'modules'/f'{n:02d}.json')['sections']}; used=set(); base=f"{sid}/{M['slug']}/"
        where={}
        for l in by[n]:
            for s in l['sections']: where[s]=l
        pr='practice.html'
        for l in by[n]:
            T=[];B='';sims=[x.split('>') for x in SM.get(l['id'],[])]; words=0
            for x in sims:
                if x[0] not in SIMT: err.append(f"{l['id']}: unknown simulation {x[0]}")
                if len(x)>1 and x[1] not in l['sections']: err.append(f"{l['id']}: simulation {x[0]} placed in missing section {x[1]}")
            for s in l['sections']:
                if s not in secs: err.append(f"{l['id']}: missing section {s}"); continue
                x=secs[s]; used.add(s); h=fix(x['html'],n); words+=len(strip(re.sub(r'<figure class="code".*?</figure>','',h,flags=re.S)).split())+60*h.count('<figure class="code"')
                extra=''.join(simbox(q[0]) for q in sims if len(q)>1 and q[1]==s); T.append((s,x['title']))
                h=re.sub(r'<div class="scroll">','<div class="scroll k">',h,count=1)
                if not re.search(r'class="[^"]*\bk"',h): h=re.sub(r'<p>','<p class="k">',h,count=1)
                nok='' if re.search(r'class="[^"]*\bk"',h) or extra else ' class="nok"'
                B+=f'<section{nok} id="{s}"><h2>{x["title"]}</h2>{h}{extra}</section>'
                INDEX.append(dict(t=strip(x['title']),w=f"{l['topic']}, {M['title']}",u=l['url']+'#'+s,x=strip(re.sub(r'<pre.*?</pre>','',x['html'],flags=re.S))[:420]+' '+' '.join(strip(q[1]) for q in x['subs'])))
                for k,(a,b) in enumerate(x['interview']): CARDS.append(dict(i=f"{l['key']}-{s}-{k}",k='talk',q='Explain in under two minutes: '+x['title'],a='“'+a+'”',n=b,s=l['subject'],u=l['url']+'#'+s,t=l['topic']))
            INDEX.append(dict(t=l['topic'],w=f"Lesson, {M['title']}",u=l['url'],x=l['hook']+' '+l['lead']+' '+l['learn'],k=3))
            qs=''.join(f'<div class="qa" data-i="{l["key"]}-q{k}"><p class="q">{E(a)}</p><div class="ans" hidden><p>{E(b)}</p></div><div class="row"><button type="button" data-a="show">Show answer</button></div></div>' for k,(a,b) in enumerate(l['quiz']))
            for k,(a,b) in enumerate(l['quiz']): CARDS.append(dict(i=f"{l['key']}-q{k}",k='quiz',q=E(a),a=E(b),s=l['subject'],u=l['url'],t=l['topic']))
            i=seq.index(l); last=by[n][-1] is l; nx=seq[i+1] if i+1<len(seq) else None
            pv=seq[i-1] if i else None; at=lambda q:'../'+mods[q['module']]['slug']+'/'+q['slug']+'.html'
            up=(f'<a href="{at(pv)}"><span>Previous</span><b>{E(pv["topic"])}</b></a>' if pv else '')+(f'<a class="nx" href="{pr}"><span>Next</span><b>Practice and review this module</b></a>' if last else f'<a class="nx" href="{at(nx)}"><span>Next</span><b>{E(nx["topic"])}</b></a>')
            v=ytid(STATE.get(l['id']) or l.get('youtube')); mins=max(5,round(words/120)); total+=mins
            sibs=''.join(f'<a href="{q["slug"]}.html"{" aria-current=page" if q is l else ""}>{E(q["topic"])}</a>' for q in by[n])
            body=f'''<div class="band"><div class="learn"><aside class="toc"><nav aria-label="Lessons in this module"><b>{E(M['title'])}</b>{sibs}<a href="{pr}">Practice and review</a><b>On this page</b>{''.join(f'<a href="#{a}">{b}</a>' for a,b in T)}<a href="#check">Check yourself</a><a href="#notes">My notes</a></nav></aside>
<header class="head"><p class="crumb"><a href="../index.html">{E(S['name'])}</a> / <a href="index.html">{E(M['title'])}</a></p><h1>{E(l['hook'])}</h1><p class="lead">{E(l['lead'])} {E(l['learn'])}</p>
<div class="row"><button type="button" class="btn" id="quick" aria-pressed="false">Short version</button><button type="button" class="btn" id="done" data-id="{l['key']}">Mark as done</button>{f'<button type="button" class="btn" id="watch" data-v="{v}">Watch the video</button>' if v else ''}<span class="meta">{mins} minutes, or 2 for the short version</span></div></header>
<article class="prose">{''.join(simbox(q[0]) for q in sims if len(q)==1)}{B}
<section id="check"><h2>Check yourself</h2><p>Answer aloud first. If you say "not yet", the question comes back tomorrow in Practice.</p>{qs}</section>
<section id="notes"><h2>My notes</h2><p><label for="mynotes">Write it in your own words. Saved as you type, only in this browser.</label></p><textarea id="mynotes"></textarea></section>
<nav class="pager" aria-label="Previous and next lesson">{up}</nav></article></div></div>'''
            files=sorted({SIMT[q[0]][2] for q in sims if q[0] in SIMT})
            if 'jwt' in [q[0] for q in sims]: files=sorted(set(files)|{'connected.js'})
            page(l['url'],f"{l['topic']}: {l['hook']}" if len(l['topic']+l['hook'])<64 and not l['hook'].lower().startswith(l['topic'].lower()[:6]) else l['hook'],l['lead']+' '+l['learn'],body,'../../',scripts=(['sim.js']+['sims/'+f for f in files]) if files else (),attrs=f'data-s="{l["subject"]}" data-lesson="{l["key"]}" data-url="{l["url"]}" data-title="{E(l["topic"])}"',katex='katex' in B)
        # practice page
        T=[];B='';selft=None
        def add(x,title=None):
            nonlocal B; used.add(x['id']); T.append((x['id'],title or x['title'])); B+=f'<section id="{x["id"]}"><h2>{title or x["title"]}</h2>{fix(x["html"],n)}</section>'
        A=list(secs.values()); rule=next(x for x in A if x['title']=='One-page rule sheet'); add(rule,'Rule sheet')
        st=next(x for x in A if x['title']=='Self-test'); used.add(st['id']); T.append(('self-test','Self-test')); q,a=st['lists'][0],st['lists'][1]
        if len(q)!=len(a): err.append(f'module {n}: self-test has {len(q)} questions and {len(a)} answers')
        B+='<section id="self-test"><h2>Self-test</h2>'
        for k,(x,y) in enumerate(zip(q,a)):
            i=f'{"" if sid=="cs" else sid+"-"}m{n:02d}-t{k}'; x,y=fix(x,n),fix(y,n)
            B+=f'<div class="qa" data-i="{i}"><p class="q">{x}</p><div class="ans" hidden><p>{y}</p></div><div class="row"><button type="button" data-a="show">Show answer</button></div></div>'
            CARDS.append(dict(i=i,k='quiz',q=x,a=y,s=M['subject'],u=base+pr+'#self-test',t=M['title']))
        B+='</section>'
        proj=None
        for x in A:
            if x['title'].startswith('Mini project'):
                if x['id'] in where: proj=where[x['id']]; T.append(('project','Mini project')); B+=f'<section id="project"><h2>Mini project</h2><p>It is part of the lesson <a href="{proj["slug"]}.html#{x["id"]}">{E(proj["topic"])}</a>.</p></section>'
                else: add(x)
            elif x['title'] in('Worked problems','Practice problems, solved','Practice ladder','Interview questions, answered'): add(x)
        pl=next(x for x in A if x['title']=='Where this plugs into the series'); how=next(x for x in A if x['title']=='How to use this module')
        plh=re.sub(r'<td>([\d, ]+(?:to \d+)?(?: and \d+)?)</td></tr>',lambda m:'<td>'+re.sub(r'\d+',lambda d:f'<a href="@@M{d[0]}@@">{d[0]}</a>',m[1])+'</td></tr>',pl['html']).replace('<th>Volume</th>','<th>Module</th>').replace('<th>Vol.</th>','<th>Module</th>')
        pl['html']=plh; add(pl,'Where this comes back'); used.add(how['id'])
        INDEX.append(dict(t=f"{M['title']}: practice and review",w='Rule sheet, self-test, project',u=base+pr,x='rule sheet cheat sheet self-test mini project worked problems '+strip(rule['html'])[:900],k=1))
        ni=seq.index(by[n][-1])+1; nl=seq[ni] if ni<len(seq) else None
        pg=f'<nav class="pager" aria-label="Previous and next"><a href="{by[n][-1]["slug"]}.html"><span>Previous</span><b>{E(by[n][-1]["topic"])}</b></a>'+(f'<a class="nx" href="../{mods[nl["module"]]["slug"]}/{nl["slug"]}.html"><span>Next module</span><b>{E(mods[nl["module"]]["title"])}</b></a>' if nl else '')+'</nav>'
        page(base+pr,f"{M['title']}: practice and review",f"Rule sheet, self-test and project for {M['title']}.",f'''<div class="band"><div class="learn"><aside class="toc"><nav aria-label="On this page"><b>On this page</b>{''.join(f'<a href="#{a}">{b}</a>' for a,b in T)}<b>Lessons</b>{''.join(f'<a href="{q["slug"]}.html">{E(q["topic"])}</a>' for q in by[n])}</nav></aside>
<header class="head"><p class="crumb"><a href="../index.html">{E(S['name'])}</a> / <a href="index.html">{E(M['title'])}</a></p><h1>Practice and review</h1><p class="lead">The rules of {E(M['title'])} on one page. Then test yourself, then build something with it.</p></header><article class="prose">{B}{pg}</article></div></div>''','../../',attrs=f'data-s="{M["subject"]}"',katex='katex' in B)
        # module page; situations link to the lesson that answers them
        nm={re.sub(r'\W','',strip(x['title']).lower()):x['id'] for x in A}
        def sit(m):
            o=[]
            for t in re.split(r', (?=[A-Z])|; ',m[2]):
                k=re.sub(r'\W','',strip(t).lower()); i=nm.get(k) or next((v for a,v in nm.items() if len(k)>4 and k in a),None)
                o.append(f'<a href="{where[i]["slug"]}.html#{i}">{t}</a>' if i in where else f'<a href="{pr}#{i}">{t}</a>' if i and i in [a for a,_ in T] else t)
            return f'<tr><td>{m[1]}</td><td>{", ".join(o)}</td></tr>'
        hh=re.sub(r'<tr><td>(.*?)</td><td>(.*?)</td></tr>',sit,fix(how['html'],n)) if '<td>' in how['html'] else fix(how['html'],n)
        ls=''.join(f'<li data-l="{l["key"]}"><a href="{l["slug"]}.html"><span class="n">{k+1}</span><span><b>{E(l["topic"])}</b><small>{E(l["lead"])}</small></span></a></li>' for k,l in enumerate(by[n]))
        page(base+'index.html',M['title'],M['about'],f'''<div class="band"><div class="in"><p class="crumb"><a href="../index.html">{E(S['name'])}</a> / {E(sb['name'])}</p><h1>{E(M['title'])}</h1><p class="lead">{E(M['about'])}</p><p class="meta">Module {n}. {len(by[n])} lesson{'s' if len(by[n])>1 else ''}, about {M['hours']} hours with the exercises.</p>
<ol class="lessons">{ls}<li><a href="{pr}"><span class="n"></span><span><b>Practice and review</b><small>Rule sheet, self-test, worked problems and a mini project</small></span></a></li></ol>
<div class="prose" style="max-width:820px;margin-top:44px"><h2>Where to look</h2>{hh}</div></div></div>''','../../',attrs=f'data-s="{M["subject"]}"',katex='katex' in hh)
        INDEX.append(dict(t=M['title'],w='Module, '+sb['name'],u=base+'index.html',x=M['about'],k=4))
        miss=set(secs)-used
        if miss: err.append(f'module {n}: sections shown nowhere: {sorted(miss)}')
    # roadmap
    st='<ol class="line">'
    for n in order:
        M=mods[n]; keys=' '.join(l['key'] for l in by[n])
        st+=f'''<li class="st" data-m="{n}" data-h="{M['hours']}" data-s="{M['subject']}" data-ls="{keys}"><i></i><div><h3><a href="{M['slug']}/index.html">{n}. {E(M['title'])}</a></h3><p>{E(M['about'])}</p><div class="dots">{''.join(f'<a data-l="{l["key"]}" href="{M["slug"]}/{l["slug"]}.html">{E(l["topic"])}</a>' for l in by[n])}</div></div></li>'''
    st+='</ol>'
    page(f'{sid}/index.html',f"{S['name']} roadmap",f"{len(order)} modules and {len(L)} lessons in order, with routes for different goals and a study planner.",f'''<div class="band"><div class="in"><h1>Roadmap</h1><p class="lead">Pick what you are studying for. Modules you do not need disappear, and the rest stay in an order where nothing is used before it is explained.</p>
<div class="opts"><label for="goal">I am preparing for<select class="field" id="goal">{''.join(f'<option value="{p["id"]}" data-m="{" ".join(map(str,p["modules"]))}" data-a="{E(p["about"])}">{E(p["name"])}</option>' for p in S['paths'])}</select></label><label for="hrs"><span>Hours a week: <b id="hv">10</b></span><input type="range" id="hrs" min="2" max="50" value="10"></label></div><p id="abt" class="muted" style="margin:16px 0 0"></p><p id="plan" aria-live="polite" style="margin:2px 0 0;max-width:70ch"></p>
{st}</div></div>''','../',cur=f'{sid}/index.html')
    # simulations
    first={};
    for l in seq:
        for x in SM.get(l['id'],[]): first.setdefault(x.split('>')[0],l)
    g=''
    for s in S['subjects']:
        it=[(i,l) for i,l in first.items() if l['subject']==s['id']]
        if it: g+=f'<section class="simg" data-s="{s["id"]}" style="margin-top:40px"><h2>{E(s["name"])}</h2><div class="simlist">'+''.join(f'<a href="../{l["url"]}{"#"+next((x.split(">")[1] for x in SM[l["id"]] if x.startswith(i+">")),"") if any(x.startswith(i+">") for x in SM[l["id"]]) else ""}"><b>{E(SIMT[i][0])}</b><small>{E(SIMT[i][1])}</small></a>' for i,l in it)+'</div></section>'
    for i,l in first.items(): INDEX.append(dict(t=SIMT[i][0],w='Simulation, '+l['topic'],u=l['url'],x=SIMT[i][1],k=2))
    page(f'{sid}/simulations.html','Simulations',f'{len(first)} interactive simulations of computer science ideas.',f'<div class="band"><div class="in"><h1>Simulations</h1><p class="lead">All {len(first)} of them. Most take your own input, and each one sits inside the lesson that explains it.</p><input class="field" id="sf" type="search" placeholder="Filter: tree, cache, lock" aria-label="Filter simulations">{g}</div></div>','../',cur=f'{sid}/simulations.html')
    STATS[sid]=dict(modules=len(order),lessons=len(L),sims=len(first),minutes=total,programs=sum((C/sid/'modules'/f'{n:02d}.json').read_text(encoding='utf-8').count('data-run') for n in order),online=sum(x.read_text(encoding='utf-8').count(' data-run>') for x in (D/sid).rglob('*.html'))); S['_by']=by
for s in SER: series(s)
S=SER[MAIN]; Z=STATS[MAIN]; by=S['_by']; mods={m['n']:m for m in S['modules']}
def subject(s):
    ms=''.join(f'<li><a href="{MAIN}/{mods[n]["slug"]}/index.html"><span>{n}</span><span>{E(mods[n]["title"])}</span><span>{len(by[n])}</span></a></li>' for n in s['modules']); k=sum(len(by[n]) for n in s['modules'])
    return f'<section class="subj" data-s="{s["id"]}" data-ls="{" ".join(l["key"] for n in s["modules"] for l in by[n])}"><h3>{E(s["name"])}<span class="cnt">{k} lesson{"s" if k>1 else ""}</span></h3><div class="pbar"><i></i></div><ol>{ms}</ol></section>'
routes=''.join(f'<tr><td><a href="{MAIN}/index.html#{p["id"]}">{E(p["name"])}</a><br><span class="muted">{E(p["about"])}</span></td><td>{sum(mods[n]["hours"] for n in p["modules"])} hours</td></tr>' for p in S['paths'])
plan=[s for s in site['series'] if s['id'] not in SER]
page('index.html',site['name'],f"Learn computer science with {Z['sims']} simulations, {Z['lessons']} short lessons and {Z['programs']} programs with their real output.",f'''<div class="band"><div class="in hero"><div><h1>Computer science, from logic gates to system design</h1><p class="lead">{Z['lessons']} short lessons. Each one starts with something you can try, then explains why it works, shows the code with its real output, and asks you a question or two.</p><div class="row"><a class="btn fill" id="cont" href="{MAIN}/the-map/introduction.html">Start with the introduction</a><a class="btn" href="{MAIN}/index.html">See the roadmap</a></div></div>{simbox('grid',True)}</div></div>
<div class="band rule"><div class="in"><h2>Contents</h2><div class="contents">{''.join(subject(s) for s in S['subjects'])}</div></div></div>
<div class="band rule"><div class="in"><h2>Not reading all of it?</h2><p class="muted" style="max-width:62ch">These routes keep only the modules you need. The hours include exercises.</p><table class="routes" style="max-width:820px">{routes}</table></div></div>
<div class="band rule"><div class="in" style="max-width:1180px"><h2>How to use it</h2><p class="lead" style="font-size:18.5px;max-width:66ch">Play with the simulation first, even if you guess wrong. Read the full lesson once, and the short version before an interview. Questions you miss come back the next day, and the ones you know return after 1, 3, 7, 16 and 35 days. <span class="due"></span>.</p>{f'<p class="muted">{E(", ".join(s["name"] for s in plan))} is the next series.</p>' if plan else ''}</div></div>''','',scripts=['sim.js','sims/foundations.js'],head=f'<meta name="claude:search" content="A computer science learning website with a roadmap, {Z["modules"]} modules, {Z["lessons"]} lessons and {Z["sims"]} interactive simulations of algorithms, operating systems, networks, databases, security and system design. Learners pick a goal, step through visualisations, read lessons with C++ and Python code, keep notes and review flashcards. Set like a printed textbook on white pages with margin notes. Similar to a course platform, tutorial site or algorithm visualiser.">')
subs=''.join(f'<option value="{s["id"]}">{E(s["name"])}</option>' for x in SER.values() for s in x['subjects'])
page('practice.html','Practice','Spaced review, random questions and a spoken interview drill.',f'''<div class="band"><div class="in"><h1>Practice</h1><p class="lead"><span class="due"></span>. Ten minutes a day is enough.</p><div class="row"><button type="button" class="pill" data-mode="due" aria-pressed="true">Due today</button><button type="button" class="pill" data-mode="mix" aria-pressed="false">Random questions</button><button type="button" class="pill" data-mode="talk" aria-pressed="false">Interview: explain aloud</button><select id="sub" class="field" style="width:auto" aria-label="Subject"><option value="all">All subjects</option>{subs}</select></div>
<div class="row" style="justify-content:space-between;max-width:690px;margin-top:34px;padding-bottom:8px"><span id="pos" class="muted"></span><button type="button" class="pill" id="skip">Skip</button></div><div id="deck" style="min-height:230px"></div><p id="stat" class="muted"></p>
<h2 style="margin-top:44px">My notes</h2><div id="allnotes" style="max-width:690px"></div>
<details style="max-width:690px;margin-top:36px"><summary style="min-height:42px;cursor:pointer">Move my progress and notes to another device</summary><p>Copy the text on this device, paste it on the other one, then press "Add progress".</p><textarea id="code" rows="4" aria-label="Progress code"></textarea><div class="row" style="margin-top:10px"><button type="button" class="pill" id="export">Copy my progress</button><button type="button" class="pill" id="import">Add progress</button><span id="moved" aria-live="polite"></span></div></details></div></div>''','',cur='practice.html',katex=True)
ids=[c['i'] for c in CARDS]; dup={i for i in ids if ids.count(i)>1} if len(ids)<9999 else set()
if dup: err.append(f'duplicate card ids: {sorted(dup)[:5]}')
js=lambda n,o:'window.%s=%s;'%(n,json.dumps(o,ensure_ascii=False,separators=(',',':')).replace('</','<\\/').replace('\u2028',' '))
(D/'assets/cards.js').write_text(js('CARDS',CARDS),encoding='utf-8'); (D/'assets/index.js').write_text(js('INDEX',INDEX),encoding='utf-8')
page('404.html','Page not found','This page does not exist.','<div class="band"><div class="in"><h1>This page does not exist</h1><p class="lead">It may have moved. Try the roadmap or the search.</p></div></div>',BASE+'/' if BASE else '')
(D/'manifest.webmanifest').write_text(json.dumps(dict(name=site['name'],short_name='Blueprint',start_url='index.html',scope='./',display='standalone',background_color='#ffffff',theme_color='#ffffff',icons=[dict(src=f'assets/icon-{n}.png',sizes=f'{n}x{n}',type='image/png') for n in (192,512)])),encoding='utf-8')
(D/'sw.js').write_text((H/'src/sw.js').read_text().replace('@@V@@',datetime.datetime.now().strftime('%Y%m%d%H%M')),encoding='utf-8'); (D/'.nojekyll').write_text('')
if BASE:
    now=datetime.date.today().isoformat(); (D/'sitemap.xml').write_text('<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'+''.join(f'<url><loc>{BASE}/{p}</loc><lastmod>{now}</lastmod></url>' for p in pages if p!='404.html')+'</urlset>'); (D/'robots.txt').write_text(f'User-agent: *\nAllow: /\nSitemap: {BASE}/sitemap.xml\n')
# checks: every internal link and anchor must exist
anch={p:set(re.findall(r'\bid="([^"]+)"',(D/p).read_text(encoding='utf-8'))) for p in pages}
for p in pages:
    if p=='404.html': continue
    t=re.sub(r'<pre.*?</pre>|<script.*?</script>','',(D/p).read_text(encoding='utf-8'),flags=re.S)
    if '@@' in t: err.append(f'{p}: unresolved marker')
    for u in set(re.findall(r'(?:href|src)="([^"]*)"',t)):
        if re.match(r'https?:|mailto:|#$',u): continue
        f,_,a=u.partition('#'); q=(D/p).parent/f if f else D/p
        if not q.exists(): err.append(f'{p}: broken link {u}'); continue
        k=str(q.resolve().relative_to(D.resolve()))
        if a and k in anch and a not in anch[k] and not (k.endswith(f'{MAIN}/index.html')): err.append(f'{p}: missing anchor {u}')
print(json.dumps(STATS),len(CARDS),'cards,',len(pages),'pages')
print('\n'.join(['PROBLEMS:']+err[:40]) if err else 'No problems found.'); sys.exit(bool(err))
