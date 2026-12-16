from pathlib import Path
from collections import Counter
import re
from docx import Document
from docx.oxml.ns import qn
from docx.table import Table
from docx.text.paragraph import Paragraph

ROOT = Path(r'C:/Users/Kirill/Desktop/web-hotel/report/work_full_review')
DOC = ROOT / 'baseline.docx'
doc = Document(DOC)
body = doc.element.body
blocks = []
for child in body.iterchildren():
    if child.tag == qn('w:p'):
        p = Paragraph(child, doc)
        blocks.append(('p', p))
    elif child.tag == qn('w:tbl'):
        blocks.append(('t', Table(child, doc)))

lines = []
figure_no = 0
last_image = None
all_text = '\n'.join(p.text for kind, obj in blocks if kind == 'p' for p in [obj])
for i, (kind, obj) in enumerate(blocks):
    if kind != 'p':
        continue
    p = obj
    drawings = p._p.xpath('.//w:drawing | .//w:pict')
    if drawings:
        images = []
        for blip in p._p.xpath('.//a:blip'):
            rid = blip.get(qn('r:embed'))
            if rid and rid in doc.part.rels:
                images.append(doc.part.rels[rid].target_ref)
        extents = [(int(x.get('cx')), int(x.get('cy'))) for x in p._p.xpath('.//wp:extent')]
        last_image = (i, images, extents)
        lines.append(f'IMAGE block={i} paraId={p._p.get(qn("w14:paraId"))} images={images} extents={extents}')
    style = p.style.name if p.style else ''
    if style == 'Подпись к иллюстрации':
        figure_no += 1
        lines.append(f'FIGURE {figure_no:02d} block={i} paraId={p._p.get(qn("w14:paraId"))} caption={p.text!r} prev={last_image}')

refs = Counter(int(x) for x in re.findall(r'рисун(?:ке|ок|ка|ков|ки|ку|ком)?\s+(\d+)', all_text, re.I))
trefs = Counter(int(x) for x in re.findall(r'таблиц(?:е|а|ы|у|ой)?\s+(\d+)', all_text, re.I))
srefs = Counter(int(x) for x in re.findall(r'\[(\d+)\]', all_text))
lines += ['', f'FIGURE_REFS={sorted(refs.items())}', f'TABLE_REFS={sorted(trefs.items())}', f'SOURCE_REFS={sorted(srefs.items())}', '']
for i, (kind, obj) in enumerate(blocks):
    if kind == 'p':
        text = obj.text.strip()
        style = obj.style.name if obj.style else ''
        if style in ('heading 1','heading 2','heading 3','Структурный элемент') or style.startswith('Подпись'):
            lines.append(f'{i:03d} {style} #{obj._p.get(qn("w14:paraId"))}: {text}')

(ROOT/'figure_map.txt').write_text('\n'.join(lines), encoding='utf-8')
print('\n'.join(lines))
