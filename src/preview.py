"""Packs dist/ into about 25 files in preview/, for hosts with a low file limit. The normal site is dist/."""
import json,re,pathlib,base64,html,shutil,posixpath
H=pathlib.Path(__file__).resolve().parent.parent; D=H/'dist'; O=H/'preview'
if O.exists(): shutil.rmtree(O)
(O/'assets/sims').mkdir(parents=True)
for f in ['sim.js','app.js','practice.js','questions.js','cards.js','index.js','icon.svg','logo.svg']+['sims/'+p.name for p in (D/'assets/sims').glob('*.js')]: shutil.copy(D/'assets'/f,O/'assets'/f)
def css(p):
    t=p.read_text(encoding='utf-8'); return re.sub(r'url\((fonts/[^)]+\.woff2)\)',lambda m:'url(data:font/woff2;base64,'+base64.b64encode((p.parent/m[1]).read_bytes()).decode()+')',t)
(O/'assets/site.css').write_text(css(D/'assets/site.css')); (O/'assets/katex.css').write_text(css(D/'assets/katex/katex.min.css'))
figs=[{'n':p.name,'d':p.read_text(encoding='utf-8') if p.suffix=='.svg' else 'data:image/png;base64,'+base64.b64encode(p.read_bytes()).decode()} for p in sorted((D/'assets/fig').iterdir())]
line=lambda a:'[\n'+',\n'.join(json.dumps(x,ensure_ascii=False) for x in a)+'\n]'
(O/'assets/figs.json').write_text(line(figs),encoding='utf-8')
rid=lambda p:p[:-5].replace('/','--')
pages=[str(p.relative_to(D)) for p in D.rglob('*.html') if p.name!='404.html' and '<title>Moved' not in p.read_text(encoding='utf-8')[:200]]; G={}
for p in pages:
    t=(D/p).read_text(encoding='utf-8'); base=posixpath.dirname(p)
    body=re.search(r'<body ([^>]*)>(.*?)(?:<script src=|</body>)',t,re.S); title=html.unescape(re.search(r'<title>(.*?)</title>',t)[1])
    def ln(m):
        u=m[1]
        if re.match(r'https?:|#',u): return m[0]
        f,_,s=u.partition('#'); q=posixpath.normpath(posixpath.join(base,f))
        return f'href="#{rid(q)}"'+(f' data-sec="{s}"' if s else '') if q in pages else m[0]
    h=re.sub(r'<a [^>]*data-pdf.*?</a>','',body[2]); h=re.sub(r'href="([^"]*)"',ln,h); h=re.sub(r'src="[^"]*assets/fig/([^"]+)"',r'data-fig="\1"',h); h=re.sub(r'(src|href)="(?:\.\./)+assets/',r'\1="assets/',h)
    k='core' if '/' not in p else re.search(r'data-s="([\w-]+)"',body[1])[1]
    G.setdefault(k,[]).append(dict(id=rid(p),path=p,title=title,attrs=dict(re.findall(r'(data-[\w-]+)="([^"]*)"',body[1])),html=h))
for k,v in G.items(): (O/f'assets/pages-{k}.json').write_text(line(v),encoding='utf-8')
M={x['id']:k for k,v in G.items() for x in v}; home=next(x for x in G['core'] if x['id']=='index'); meta=re.search(r'<meta name="claude:search".*?>',(D/'index.html').read_text(encoding='utf-8'))[0]
sims=''.join(f'<script src="assets/{f}"></script>' for f in ['practice.js','sim.js']+sorted('sims/'+p.name for p in (O/'assets/sims').glob('*.js')))
EARLY=re.search(r'<script>try\{.*?</script>',(D/'index.html').read_text(encoding='utf-8'))[0]
(O/'index.html').write_text(f'''<!DOCTYPE html>
<html lang="en" data-root=""><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{html.escape(home["title"])}</title>{meta}
<link rel="icon" href="assets/icon.svg"><link rel="stylesheet" href="assets/site.css">
{EARLY}</head>
<body>{home["html"]}
{sims}
<script>
/* Preview router: each page of the site is a record in assets/pages-*.json; #name in the address picks one. */
{{
const WHERE={json.dumps(M)},SETS={{}},J=f=>fetch('assets/'+f).then(r=>{{if(!r.ok)throw Error(f);return r.json()}});
let figs,now='index',busy=0;const link=document.createElement('link');link.rel='stylesheet';link.href='assets/katex.css';document.head.append(link);
const app=()=>{{const s=document.createElement('script');s.src='assets/app.js?'+(++busy);document.body.append(s)}};
const pics=async()=>{{const L=document.querySelectorAll('[data-fig]');if(!L.length)return;figs??=J('figs.json').then(a=>new Map(a.map(x=>[x.n,x.d.startsWith('data:')?x.d:URL.createObjectURL(new Blob([x.d],{{type:'image/svg+xml'}}))])));const m=await figs;L.forEach(i=>i.src=m.get(i.dataset.fig)||'')}};
const jump=s=>{{const e=s&&document.getElementById(s);e?e.scrollIntoView():scrollTo(0,0)}};
async function go(id,sec,first){{
  if(!WHERE[id])id='index'; if(!first||id!=='index'){{
    let a;try{{a=await(SETS[WHERE[id]]??=J('pages-'+WHERE[id]+'.json'))}}catch(e){{SETS[WHERE[id]]=null;document.querySelector('main').insertAdjacentHTML('afterbegin','<p class="note">This page could not load. Check your connection and try again.</p>');return}}
    const p=a.find(x=>x.id===id),b=document.body;for(const n of[...b.getAttributeNames()])b.removeAttribute(n);for(const k in p.attrs)b.setAttribute(k,p.attrs[k]);b.innerHTML=p.html;document.title=p.title}}
  now=id;window.SEC=sec||'';document.querySelectorAll('[data-sim]').forEach(mountSim);pics();app();jump(sec)}}
document.addEventListener('click',e=>{{const a=e.target.closest('a[href]');if(!a||e.ctrlKey||e.metaKey)return;let h=a.getAttribute('href'),s=a.dataset.sec;
  if(!h.startsWith('#')){{const[f,q]=h.split('#');const id=f.replace(/\\.html$/,'').replace(/\\//g,'--');if(/^https?:/.test(h)||!WHERE[id])return;h='#'+id;s=q}}
  const id=h.slice(1);e.preventDefault();if(!WHERE[id]){{jump(id);return}}if(id===now){{jump(s);return}}pend=s||'';location.hash=id;}});
let pend='';addEventListener('hashchange',()=>{{const id=location.hash.slice(1)||'index';if(id!==now||pend){{go(id,pend);pend=''}}}});
const start=location.hash.slice(1);document.querySelectorAll('[data-sim]').forEach(e=>e.removeAttribute('data-done'));go(WHERE[start]?start:'index','',true);
}}
</script></body></html>''',encoding='utf-8')
print(sum(1 for p in O.rglob('*') if p.is_file()),'files,',round(sum(p.stat().st_size for p in O.rglob('*') if p.is_file())/1e6,1),'MB')
