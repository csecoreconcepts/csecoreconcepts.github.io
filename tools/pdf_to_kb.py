#!/usr/bin/env python3
"""Add your own PDFs to what the study partner knows.

    pip install pypdf
    python3 tools/pdf_to_kb.py my-pdfs/            # a folder of PDFs, one topic in each
    python3 tools/pdf_to_kb.py my-pdfs/ --catalog my-pdfs/catalog.csv

catalog.csv is optional and has these columns:  file,title,area,course,url
  title   name of the topic (otherwise the PDF's own title, then the file name)
  area    cs or ml
  course  name of the course, for example Operating systems
  url     where "read more" should lead: a page of this site such as operating-systems/index.html,
          or a https://www.youtube.com/... link

The script writes content/extra/<name>.json. Commit those files, wait for the site to update, then open
admin.html and press Update. That step makes the embeddings and stores them; no key is needed here.
Only add text that may be public: the site is public.
"""
import argparse,csv,json,re,sys
from pathlib import Path
try: from pypdf import PdfReader
except ImportError: sys.exit('First run: pip install pypdf')
ap=argparse.ArgumentParser(description=__doc__,formatter_class=argparse.RawDescriptionHelpFormatter)
ap.add_argument('folder',type=Path); ap.add_argument('--catalog',type=Path); ap.add_argument('--area',default='cs',choices=('cs','ml')); a=ap.parse_args()
OUT=Path(__file__).resolve().parent.parent/'content/extra'; OUT.mkdir(parents=True,exist_ok=True)
CAT={r['file']:r for r in csv.DictReader(open(a.catalog,encoding='utf-8-sig'))} if a.catalog else {}
slug=lambda s:re.sub(r'[^a-z0-9]+','-',s.lower()).strip('-')[:48] or 'pdf'
def lines(pdf):
    """Lines with their font size; running headers, footers and page numbers are dropped."""
    pages=[]
    for p in pdf.pages:
        L=[]
        def see(t,cm,tm,font,size):
            if t.strip(): L.append((t,round(abs(size*(tm[3] or tm[0] or 1)*(cm[3] or 1)),1)))
            elif '\n' in t and L: L.append(('\n',0))
        p.extract_text(visitor_text=see); cur='';big=0;page=[]
        for t,s in L+[('\n',0)]:
            for k,x in enumerate(t.split('\n')):
                if k and cur.strip(): page.append((re.sub(r'\s+',' ',cur).strip(),big)); cur='';big=0
                cur+=x; big=max(big,s if x.strip() else 0)
        pages.append(page)
    seen={}
    for pg in pages:
        for t in {re.sub(r'\d+','#',t) for t,_ in pg[:2]+pg[-2:]}: seen[t]=seen.get(t,0)+1
    drop={t for t,n in seen.items() if n>=3 and n>=len(pages)*.4}
    return [(t,s,i+1) for i,pg in enumerate(pages) for t,s in pg if re.sub(r'\d+','#',t) not in drop and not re.fullmatch(r'[\d\s/|.-]+',t)]
n=0
for f in sorted(a.folder.rglob('*.pdf')):
    c=CAT.get(f.name,{}); r=PdfReader(f); L=lines(r)
    if sum(len(t) for t,_,_ in L)<200: print(f'SKIPPED {f.name}: it has almost no text. It may be a scan; run OCR on it first.'); continue
    title=(c.get('title') or (r.metadata.title if r.metadata else '') or f.stem.replace('-',' ').replace('_',' ')).strip(); sizes={}
    for t,s,_ in L: sizes[s]=sizes.get(s,0)+len(t)
    body=max(sizes,key=sizes.get); secs=[[title,L[0][2],[]]]
    for t,s,p in L:
        if s>body*1.13 and 3<len(t)<110 and re.search('[A-Za-z]{3}',t):
            if not secs[-1][2] and secs[-1][1]==p and len(secs)>1 : secs[-1][0]+=' '+t       # a heading on two lines
            else: secs.append([t,p,[]])
        else: secs[-1][2].append(t)
    sid=slug(f.stem); url=(c.get('url') or 'courses.html').strip(); rows=[]
    for k,(h,p,T) in enumerate(secs):
        txt=''
        for t in T:
            if txt.endswith('-') and t[:1].islower(): txt=txt[:-1]+t
            else: txt+=('\n\n' if re.search(r'[.:?!]$',txt) and len(txt.rsplit('\n\n',1)[-1])>350 else ' ')+t
        if len(txt.strip())>40: rows.append(dict(id=f'pdf-{sid}.{k}',lesson=f'pdf-{sid}'[:40].strip('-'),area=c.get('area') or a.area,course=c.get('course') or title,topic=title,section=f'{h[:150]} (page {p})',url=url,body=txt.strip()))
    (OUT/f'{sid}.json').write_text(json.dumps(rows,ensure_ascii=False,indent=1),encoding='utf-8'); n+=1; print(f'{f.name}: {title}: {len(rows)} sections')
print(n,'PDFs ready in content/extra. Commit them, then press Update on admin.html.')
