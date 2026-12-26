"""Makes the PDF of every handbook from the built site. Run: python3 build.py, python3 src/handbook_pdf.py, python3 build.py
Needs playwright with Chromium, and fonttools with brotli (fixed-weight fonts make small, sharp PDFs)."""
import base64,http.server,io,pathlib,threading,functools
from playwright.sync_api import sync_playwright
H=pathlib.Path(__file__).resolve().parent.parent; D=H/'dist'; O=H/'src/static/handbooks'; O.mkdir(exist_ok=True)
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*a): pass
S=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Q,directory=str(D))); threading.Thread(target=S.serve_forever,daemon=True).start()
logo=(D/'assets/logo.svg').read_text(encoding='utf-8').replace('<symbol id="l" viewBox="0 0 143 29">','<svg viewBox="0 0 143 29" color="#111827">').split('</symbol>')[0].split('<svg viewBox',1)[1]
logo='<svg xmlns="http://www.w3.org/2000/svg" viewBox'+logo+'</svg>'
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont
def face(name,src,w):
    f=TTFont(H/'src/static/fonts'/src); f=instantiateVariableFont(f,{a.axisTag:(w if a.axisTag=='wght' else 12 if a.axisTag=='opsz' else a.defaultValue) for a in f['fvar'].axes}); f.flavor=None; o=io.BytesIO(); f.save(o)
    return f'@font-face{{font-family:{name};font-weight:{w};src:url(data:font/ttf;base64,{base64.b64encode(o.getvalue()).decode()})}}'
CSS=''.join([face('PS','literata.woff2',400),face('PS','literata.woff2',600),face('PU','sans.woff2',400),face('PU','sans.woff2',600)])+':root{--serif:PS,serif;--sans:PU,sans-serif}'
with sync_playwright() as p:
    b=p.chromium.launch(); g=b.new_page()
    for f in sorted(D.glob('*/handbook.html')):
        g.goto(f'http://127.0.0.1:{S.server_port}/{f.parent.name}/handbook.html'); g.add_style_tag(content=CSS); g.wait_for_function('document.fonts.ready'); g.wait_for_timeout(300)
        g.evaluate("l=>{const d=document.createElement('div');d.style.cssText='width:38mm;margin-bottom:9pt';d.innerHTML=l;document.querySelector('.hb .in').prepend(d);document.querySelectorAll('.hb a').forEach(a=>a.replaceWith(...a.childNodes))}",logo)
        name=g.inner_text('h1')
        g.pdf(path=str(O/f'{f.parent.name}.pdf'),prefer_css_page_size=True,print_background=True,display_header_footer=True,header_template='<i></i>',footer_template=f'<div style="font:8px Liberation Sans,Arial;color:#565f6d;width:100%;padding:0 14mm;display:flex;justify-content:space-between"><span>{name}, csecoreconcepts.github.io</span><span class="pageNumber"></span></div>')
    b.close()
