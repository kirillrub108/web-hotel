from pathlib import Path
from docx import Document
from docx.oxml import OxmlElement
from docx.oxml.ns import qn

ROOT = Path(__file__).resolve().parent
target = ROOT / "Курсовая_работа_Рубец_СТО_САФУ.docx"
doc = Document(target)

# Заголовки уже содержат правильные номера. Отключаем автонумерацию стилей,
# чтобы при открытии Word номер не отображался дважды.
for name in ("Heading 1", "Heading 2", "Heading 3", "Heading 4"):
    style = doc.styles[name]
    ppr = style.element.pPr
    if ppr is not None and ppr.numPr is not None:
        ppr.remove(ppr.numPr)
    style.base_style = doc.styles["Normal"]
for p in doc.paragraphs:
    if p.style.name in {"Heading 1", "Heading 2", "Heading 3", "Heading 4"}:
        ppr = p._p.pPr
        if ppr is not None and ppr.numPr is not None:
            ppr.remove(ppr.numPr)

# Внутренняя таблица титульного оформления должна помещаться в ячейку
# внешней таблицы. Обрабатываются и верхнеуровневые, и вложенные таблицы.
scaled = 0
for tbl in list(doc.element.body.iter(qn("w:tbl"))):
    grid = tbl.find(qn("w:tblGrid"))
    if grid is None:
        continue
    columns = list(grid.iterchildren(qn("w:gridCol")))
    widths = [int(col.get(qn("w:w"), "0")) for col in columns]
    if not widths or not sum(widths):
        continue
    tbl_pr = tbl.find(qn("w:tblPr"))
    tbl_w = tbl_pr.find(qn("w:tblW"))
    declared = int(tbl_w.get(qn("w:w"), "0")) if tbl_w is not None else 0
    tbl_ind = tbl_pr.find(qn("w:tblInd"))
    indent = int(tbl_ind.get(qn("w:w"), "0")) if tbl_ind is not None else 0
    limit = 9070
    parent = tbl.getparent()
    if parent is not None and parent.tag == qn("w:tc"):
        host_w = parent.find("w:tcPr/w:tcW", {"w": "http://schemas.openxmlformats.org/wordprocessingml/2006/main"})
        if host_w is not None and host_w.get(qn("w:w"), "").isdigit():
            limit = min(limit, max(1, int(host_w.get(qn("w:w"))) - 20))
    if max(declared, sum(widths)) + indent <= limit:
        continue
    total = sum(widths)
    new_widths = [max(1, round(w * limit / total)) for w in widths]
    new_widths[-1] += limit - sum(new_widths)
    for col, width in zip(columns, new_widths):
        col.set(qn("w:w"), str(width))
    if tbl_w is None:
        tbl_w = OxmlElement("w:tblW")
        tbl_pr.insert(0, tbl_w)
    tbl_w.set(qn("w:type"), "dxa")
    tbl_w.set(qn("w:w"), str(limit))
    if tbl_ind is not None:
        tbl_ind.set(qn("w:w"), "0")
    for row in tbl.findall(qn("w:tr")):
        column_index = 0
        for tc in row.findall(qn("w:tc")):
            tc_pr = tc.find(qn("w:tcPr"))
            span_el = tc_pr.find(qn("w:gridSpan")) if tc_pr is not None else None
            span = int(span_el.get(qn("w:val"))) if span_el is not None else 1
            width = sum(new_widths[column_index:column_index + span])
            tc_w = tc_pr.find(qn("w:tcW")) if tc_pr is not None else None
            if tc_w is not None:
                tc_w.set(qn("w:type"), "dxa")
                tc_w.set(qn("w:w"), str(width))
            column_index += span
    scaled += 1

# Колонтитул оглавления скопирован из основного колонтитула. Назначаем
# его абзацам новые paraId, уникальные во всех частях документа.
para_id = "{http://schemas.microsoft.com/office/word/2010/wordml}paraId"
seen = {p.get(para_id) for p in doc.element.body.iter(qn("w:p")) if p.get(para_id)}
next_id = 0x7F100000
reassigned = 0
for part in doc.part.package.parts:
    if not str(part.partname).startswith("/word/"):
        continue
    root = getattr(part, "_element", None)
    if root is None or root is doc.element:
        continue
    for p in root.iter(qn("w:p")):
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

assert reassigned == 2, reassigned
doc.save(target)
print(f"Вложенных таблиц уменьшено: {scaled}; идентификаторов исправлено: {reassigned}")
