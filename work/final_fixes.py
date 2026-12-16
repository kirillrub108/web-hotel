from pathlib import Path
import re

from docx import Document
from docx.oxml.ns import qn

ROOT = Path(__file__).resolve().parent
target = ROOT / "Курсовая_работа_Рубец_СТО_САФУ.docx"
doc = Document(target)

# Номера уже создаются многоуровневым списком стилей Heading 1–3.
# Удаляем только текстовый дубль номера, сохраняя закладки и поля TOC.
for p in doc.paragraphs:
    if p.style.name not in {"Heading 1", "Heading 2", "Heading 3", "Heading 4"}:
        continue
    m = re.match(r"^\s*\d+(?:\.\d+)*[  ]+", p.text)
    if not m:
        continue
    left = m.end()
    for node in p._p.iter(qn("w:t")):
        text = node.text or ""
        if left >= len(text):
            node.text = ""
            left -= len(text)
        else:
            node.text = text[left:]
            left = 0
        if left == 0:
            break

# Убираем математические знаки из обычного пояснительного текста.
old = "к расчёту 3 ночи × 6 800 ₽ = 20 400 ₽ добавлена скидка 2 040 ₽, итог — 18 360 ₽"
new = "стоимость трёх ночей по 6 800 ₽ составляет 20 400 ₽, скидка составляет 2 040 ₽, итог — 18 360 ₽"
for p in doc.paragraphs:
    if old not in p.text:
        continue
    for run in p.runs:
        if old in run.text:
            run.text = run.text.replace(old, new)
            break
    else:
        p.text = p.text.replace(old, new)

# Пять таблиц основной части масштабируются пропорционально под ширину
# текстового поля 16 см (A4, поля 3 и 2 см).
headers = {
    "Категория",
    "Критерий",
    "Наименование сущности",
    "Наименование таблицы",
    "Название узла",
}
target_width = 9070  # twips
changed = 0
for table in doc.tables:
    if not table.rows or table.cell(0, 0).text.strip() not in headers:
        continue
    grid = list(table._tbl.tblGrid.iterchildren(qn("w:gridCol")))
    widths = [int(col.get(qn("w:w"))) for col in grid]
    total = sum(widths)
    scaled = [max(1, round(w * target_width / total)) for w in widths]
    scaled[-1] += target_width - sum(scaled)
    for col, width in zip(grid, scaled):
        col.set(qn("w:w"), str(width))
    tbl_pr = table._tbl.tblPr
    tbl_w = tbl_pr.first_child_found_in("w:tblW")
    if tbl_w is None:
        tbl_w = tbl_pr._add_tblW()
    tbl_w.set(qn("w:type"), "dxa")
    tbl_w.set(qn("w:w"), str(target_width))
    for row in table._tbl.tr_lst:
        column_index = 0
        for tc in row.tc_lst:
            tc_pr = tc.get_or_add_tcPr()
            span_el = tc_pr.find(qn("w:gridSpan"))
            span = int(span_el.get(qn("w:val"))) if span_el is not None else 1
            width = sum(scaled[column_index:column_index + span])
            tc_w = tc_pr.first_child_found_in("w:tcW")
            if tc_w is None:
                tc_w = tc_pr._add_tcW()
            tc_w.set(qn("w:type"), "dxa")
            tc_w.set(qn("w:w"), str(width))
            column_index += span
    table.autofit = False
    changed += 1
assert changed == 5, changed

doc.save(target)
print(f"Исправлено заголовков и таблиц; таблиц масштабировано: {changed}")
