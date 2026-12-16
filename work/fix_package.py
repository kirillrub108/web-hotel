from pathlib import Path
from docx import Document
from docx.oxml.ns import qn

ROOT = Path(__file__).resolve().parent
target = ROOT / "Курсовая_работа_Рубец_СТО_САФУ.docx"
doc = Document(target)

# Уникальные внутренние идентификаторы абзацев Word.
para_id = "{http://schemas.microsoft.com/office/word/2010/wordml}paraId"
seen = set()
next_id = 0x7F000000
reassigned = 0
for p in doc.element.body.iter(qn("w:p")):
    value = p.get(para_id)
    if value is None:
        continue
    if value not in seen:
        seen.add(value)
        continue
    while f"{next_id:08X}" in seen:
        next_id += 1
    value = f"{next_id:08X}"
    next_id += 1
    p.set(para_id, value)
    seen.add(value)
    reassigned += 1

# Все слишком широкие таблицы (включая рамки листингов) пропорционально
# уменьшаются до текстового поля 16 см; узкие таблицы не изменяются.
target_width = 9070
scaled_tables = 0
for table in doc.tables:
    grid = list(table._tbl.tblGrid.iterchildren(qn("w:gridCol")))
    widths = [int(col.get(qn("w:w"), "0")) for col in grid]
    if not widths or not sum(widths):
        continue
    tbl_pr = table._tbl.tblPr
    tbl_w = tbl_pr.first_child_found_in("w:tblW")
    declared = int(tbl_w.get(qn("w:w"), "0")) if tbl_w is not None else 0
    tbl_ind = tbl_pr.first_child_found_in("w:tblInd")
    indent = int(tbl_ind.get(qn("w:w"), "0")) if tbl_ind is not None else 0
    if max(declared, sum(widths)) + indent <= target_width:
        continue
    total = sum(widths)
    scaled = [max(1, round(w * target_width / total)) for w in widths]
    scaled[-1] += target_width - sum(scaled)
    for col, width in zip(grid, scaled):
        col.set(qn("w:w"), str(width))
    if tbl_w is None:
        tbl_w = tbl_pr._add_tblW()
    tbl_w.set(qn("w:type"), "dxa")
    tbl_w.set(qn("w:w"), str(target_width))
    if tbl_ind is not None:
        tbl_ind.set(qn("w:w"), "0")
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
    scaled_tables += 1

doc.save(target)
print(f"Идентификаторов исправлено: {reassigned}; таблиц уменьшено: {scaled_tables}")
