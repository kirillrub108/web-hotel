from pathlib import Path
from docx import Document
from docx.oxml.ns import qn
from docx.table import Table
from docx.text.paragraph import Paragraph
import re, difflib

work=Path(r'C:/Users/Kirill/Desktop/web-hotel/report/work_full_review')
project=Path(r'C:/Users/Kirill/Desktop/web-hotel')
doc=Document(work/'baseline.docx')
blocks=[]
for ch in doc.element.body.iterchildren():
    if ch.tag==qn('w:p'): blocks.append(Paragraph(ch,doc))
    elif ch.tag==qn('w:tbl'): blocks.append(Table(ch,doc))
results=[]
for i,b in enumerate(blocks):
    if not isinstance(b,Paragraph) or not b.style or b.style.name!='Подпись к листингу': continue
    caption=b.text
    m=re.search(r'Содержимое файла\s+(.+)$',caption)
    if m: rel=m.group(1).strip()
    else:
        m=re.search(r'\((frontend/[^)]+)\)',caption)
        rel=m.group(1) if m else None
    table=next((x for x in blocks[i+1:] if isinstance(x,Table)),None)
    if not table: continue
    listing='\n'.join(p.text for cell in table._cells for p in cell.paragraphs)
    # Table has one cell; remove accidental duplication caused by merged-cell abstraction if any.
    source=(project/rel).read_text(encoding='utf-8').rstrip('\n') if rel and (project/rel).is_file() else None
    if source is None:
        results.append(f'{caption}\n  SOURCE NOT FOUND: {rel}\n')
        continue
    # Redactions in the report are intentional.
    norm=lambda s: '\n'.join('***' if line.strip().endswith(': ***') else line for line in s.splitlines())
    a=listing.replace('\r\n','\n').rstrip('\n')
    src=source.replace('\r\n','\n')
    ok=a==src
    if not ok:
        aa=a.splitlines(); ss=src.splitlines()
        redacted=all((x.strip()=='***' and (':' in y)) or x==y for x,y in zip(aa,ss)) and len(aa)==len(ss)
        ok=redacted
    results.append(f'{caption}\n  path={rel}; listing_lines={len(a.splitlines())}; source_lines={len(src.splitlines())}; match={ok}')
    if not ok:
        diff='\n'.join(list(difflib.unified_diff(src.splitlines(),a.splitlines(),fromfile='project',tofile='document',n=1))[:35])
        results.append(diff)
(work/'listing_compare.txt').write_text('\n'.join(results),encoding='utf-8')
print('\n'.join(results))
