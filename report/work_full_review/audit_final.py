"""Финальная содержательная проверка DOCX после обновления полей Word."""
from collections import Counter
from io import BytesIO
from pathlib import Path
import re
from zipfile import ZipFile

from docx import Document
from docx.oxml.ns import qn
from docx.table import Table
from docx.text.paragraph import Paragraph
from PIL import Image

ROOT = Path(r"C:/Users/Kirill/Desktop/web-hotel")
DOC = ROOT / "report" / "Курсовая_работа_Рубец_проверено.docx"
doc = Document(DOC)
blocks = []
for child in doc.element.body.iterchildren():
    if child.tag == qn("w:p"):
        blocks.append(Paragraph(child, doc))
    elif child.tag == qn("w:tbl"):
        blocks.append(Table(child, doc))
paragraphs = [b for b in blocks if isinstance(b, Paragraph)]
all_text = "\n".join(p.text for p in paragraphs)
cell_text = "\n".join(p.text for t in doc.tables for row in t.rows for c in row.cells for p in c.paragraphs)
full_text = all_text + "\n" + cell_text

figures = []
for i, p in enumerate(paragraphs):
    if p.style and p.style.name == "Подпись к иллюстрации":
        previous = paragraphs[i - 1]
        blips = previous._p.xpath(".//a:blip")
        assert len(blips) == 1, (len(figures) + 1, p.text)
        rid = blips[0].get(qn("r:embed"))
        image_part = doc.part.rels[rid].target_part
        image = Image.open(BytesIO(image_part.blob))
        figures.append((p.text, image.size))
assert len(figures) == 46, len(figures)
assert figures[0] == ("Модель организационной структуры гостиницы Kivana", (1800, 760)), figures[0]
assert figures[4] == ("Схема базы данных", (1603, 1754)), figures[4]
assert figures[40] == ("Карточка клиента", (1366, 2011)), figures[40]

refs = Counter(int(x) for x in re.findall(r"рисун(?:ке|ок|ка|ков|ки|ку|ком)?\s+(\d+)", all_text, re.I))
assert [(n, refs[n]) for n in range(1, 47)] == [(n, 1) for n in range(1, 47)], sorted(refs.items())
trefs = Counter(int(x) for x in re.findall(r"таблиц(?:е|а|ы|у|ой)?\s+(\d+)", all_text, re.I))
assert all(trefs[n] >= 1 for n in range(1, 6)), sorted(trefs.items())
srefs = Counter(int(x) for x in re.findall(r"\[(\d+)\]", all_text))
assert all(srefs[n] >= 1 for n in range(1, 25)), sorted(srefs.items())

listings = [p.text for p in paragraphs if p.style and p.style.name == "Подпись к листингу"]
assert len(listings) == 28, len(listings)
assert len(doc.inline_shapes) == 46, len(doc.inline_shapes)

for bad in ("подпиь", "2027г.", "не более трёх заявок", 'placeholder="Или введите код"', 'MAIL_FROM="Kivana <no-reply@kivana.ru>"'):
    assert bad not in full_text, bad
for good in ("(подпись)", "«24» января 2027 г.", "менее трёх заявок на рассмотрении", 'placeholder="Введите код"', 'MAIL_FROM="Kivana <no-reply@send.kivana.ru>"'):
    assert good in full_text, good
for marker in ("{fig:", "{tab:", "{ref:", "TODO", "FIXME"):
    assert marker not in full_text, marker

toc = [p.text for p in paragraphs if p.style and p.style.name.lower().startswith("toc") and "\t" in p.text]
assert len(toc) == 21, len(toc)
assert any("ПРИЛОЖЕНИЕ Д" in p for p in toc)
assert all(re.search(r"\d+\s*$", p) for p in toc if p.strip()), toc

with ZipFile(DOC) as z:
    assert z.testzip() is None

lines = [
    f"DOCX: {DOC}",
    f"Figures: {len(figures)}; images: {len(doc.inline_shapes)}; listings: {len(listings)}; TOC entries: {len(toc)}",
    "Figure 1: " + repr(figures[0]),
    "Figure 5: " + repr(figures[4]),
    "Figure 41: " + repr(figures[40]),
    "All figure references 1–46: exactly once",
    "All table references 1–5 and source references 1–24: present",
    "Known text defects: absent; expected corrections: present",
    "ZIP integrity: OK",
]
out = ROOT / "report" / "work_full_review" / "final_audit.txt"
out.write_text("\n".join(lines) + "\n", encoding="utf-8")
print("\n".join(lines))
