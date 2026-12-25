"""Opens every built page at phone and desktop width: script errors, sideways scroll, dead simulations."""
import sys,pathlib,http.server,threading,functools
from playwright.sync_api import sync_playwright
D=pathlib.Path(__file__).resolve().parent.parent/'dist'
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(s,*a): pass
srv=http.server.ThreadingHTTPServer(('127.0.0.1',8123),functools.partial(Q,directory=str(D))); threading.Thread(target=srv.serve_forever,daemon=True).start()
pages=sorted(str(p.relative_to(D)) for p in D.rglob('*.html') if '<title>Moved</title>' not in p.read_text(encoding='utf-8')[:200]); bad=0
with sync_playwright() as p:
    b=p.chromium.launch()
    for w,h in((360,780),(1280,860)):
        c=b.new_context(viewport=dict(width=w,height=h)); g=c.new_page(); E=[]
        g.on('pageerror',lambda e:E.append('error '+str(e)[:160])); g.on('console',lambda m:E.append('console '+m.text[:160]) if m.type=='error' else None); g.on('response',lambda r:E.append(f'{r.status} {r.url}') if r.status>399 else None)
        for u in pages:
            if u=='404.html': continue
            E.clear(); g.goto('http://127.0.0.1:8123/'+u); g.wait_for_timeout(40)
            r=g.evaluate('''()=>{const W=innerWidth,o=[];if(document.documentElement.scrollWidth>W)for(const e of document.querySelectorAll('main *')){const b=e.getBoundingClientRect();if(b.right>W+1&&!e.closest('.scroll,pre,.plate,.stage,.disp,.katex')){o.push(e.tagName+'.'+e.className+' '+Math.round(b.right));if(o.length>2)break}}
              const dead=[...document.querySelectorAll('[data-sim]')].filter(s=>!s.querySelector('.stage')?.innerHTML.trim()||/does not work/.test(s.querySelector('.note')?.textContent)).map(s=>s.dataset.sim);return{sw:document.documentElement.scrollWidth,o,dead}}''')
            if E or r['sw']>w or r['dead']: bad+=1; print(w,u,E[:2],r)
        c.close()
    b.close()
print(len(pages),'pages checked twice,',bad,'with problems')
