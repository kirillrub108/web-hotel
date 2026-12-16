"""Точечные правки полной ревизии в подготовленном дереве DOCX."""
from pathlib import Path
import shutil
from lxml import etree

ROOT = Path(r"C:/Users/Kirill/Desktop/web-hotel")
WORK = ROOT / "report" / "work_full_review" / "unpacked"
DOC = WORK / "word" / "document.xml"
NS = {"w": "http://schemas.openxmlformats.org/wordprocessingml/2006/main"}
XML_SPACE = "{http://www.w3.org/XML/1998/namespace}space"


def paragraph_text(p):
    return "".join(p.xpath(".//w:t/text()", namespaces=NS))


def replace_in_paragraph(p, old, new):
    nodes = p.xpath(".//w:t", namespaces=NS)
    values = [n.text or "" for n in nodes]
    full = "".join(values)
    start = full.find(old)
    if start < 0:
        return False
    if full.find(old, start + 1) >= 0:
        raise RuntimeError(f"Повторный фрагмент в одном абзаце: {old}")
    end = start + len(old)
    pos = 0
    inserted = False
    for node, value in zip(nodes, values):
        node_start, node_end = pos, pos + len(value)
        pos = node_end
        if node_end <= start or node_start >= end:
            continue
        prefix = value[:max(0, start - node_start)] if node_start <= start < node_end else ""
        suffix = value[max(0, end - node_start):] if node_start < end <= node_end else ""
        node.text = prefix + (new if not inserted else "") + suffix
        inserted = True
        if node.text[:1].isspace() or node.text[-1:].isspace():
            node.set(XML_SPACE, "preserve")
    return True


parser = etree.XMLParser(remove_blank_text=False)
tree = etree.parse(str(DOC), parser)
replacements = [
    ("(подпиь)", "(подпись)", 2),
    ("«24» января 2027г.", "«24» января 2027 г.", 1),
    ("у клиента не более трёх заявок на рассмотрении", "у клиента менее трёх заявок на рассмотрении", 1),
    ('placeholder="Или введите код"', 'placeholder="Введите код"', 1),
    ('MAIL_FROM="Kivana <no-reply@kivana.ru>"', 'MAIL_FROM="Kivana <no-reply@send.kivana.ru>"', 1),
]
counts = {old: 0 for old, _, _ in replacements}
for p in tree.xpath("//w:p", namespaces=NS):
    for old, new, _ in replacements:
        if old in paragraph_text(p) and replace_in_paragraph(p, old, new):
            counts[old] += 1
for old, _, expected in replacements:
    actual = counts[old]
    if actual != expected:
        raise RuntimeError(f"{old!r}: ожидалось {expected}, изменено {actual}")
    print(f"{old} -> {actual}")
tree.write(str(DOC), xml_declaration=True, encoding="UTF-8", standalone=True)

schema = ROOT / "report" / "assets" / "diagrams" / "03_db_schema.png"
target = WORK / "word" / "media" / "report_1769187832_03_db_schema.png"
shutil.copyfile(schema, target)
print(f"Рисунок 5 заменён: {target.name}")
