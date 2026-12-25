"""Точечные исправления document.xml без изменения оформления и остальных частей DOCX."""
from pathlib import Path
from xml.sax.saxutils import escape

from lxml import etree

ROOT = Path(r"C:/Users/Kirill/Desktop/web-hotel")
XML_PATH = ROOT / "report/work_coursework_audit/unpacked/word/document.xml"
NS = {
    "w": "http://schemas.openxmlformats.org/wordprocessingml/2006/main",
    "w14": "http://schemas.microsoft.com/office/word/2010/wordml",
}

raw = XML_PATH.read_bytes()
tree = etree.fromstring(raw)


def paragraph_by_id(para_id: str):
    found = tree.xpath("//w:p[@w14:paraId=$para_id]", namespaces=NS, para_id=para_id)
    assert len(found) == 1, (para_id, len(found))
    return found[0]


def replace_once(old: str, new: str) -> None:
    global raw
    old_xml = escape(old).encode("utf-8")
    new_xml = escape(new).encode("utf-8")
    count = raw.count(old_xml)
    assert count == 1, (old[:100], count)
    raw = raw.replace(old_xml, new_xml, 1)


def replace_text_node_once(old: str, new: str) -> None:
    global raw
    old_xml = f"<w:t>{escape(old)}</w:t>".encode("utf-8")
    new_xml = f"<w:t>{escape(new)}</w:t>".encode("utf-8")
    count = raw.count(old_xml)
    assert count == 1, (old, count)
    raw = raw.replace(old_xml, new_xml, 1)


paragraph_changes = {
    "43A69CFF": (
        "Код основных страниц представлен в приложении\u00a0Д. Код основных страниц web-приложения приведён "
        "в приложении\u00a0Д (листинги\u00a0Д.1–Д.9).",
        "Код основных страниц web-приложения приведён в приложении\u00a0Д (листинги\u00a0Д.1–Д.9).",
    ),
    "442AFF34": (
        "на Graphviz — модель организационной структуры, общая диаграмма вариантов использования и физическая схема БД",
        "на Graphviz — модель организационной структуры, общая и ролевые диаграммы вариантов использования и "
        "физическая схема БД",
    ),
    "1AB17C68": (
        "вести клиентскую базу с CRM-статусами, акции и промокоды, каталог номеров и услуг;",
        "вести клиентскую базу с CRM-статусами, акции и промокоды, редактировать цены, описания и доступность "
        "номеров, управлять каталогом услуг;",
    ),
    "251FB0CA": (
        "Листинг А.2. Содержимое файла.env.example",
        "Листинг А.2. Содержимое файла .env.example",
    ),
}

for para_id, (old_fragment, new_fragment) in paragraph_changes.items():
    paragraph = paragraph_by_id(para_id)
    text_nodes = paragraph.xpath(".//w:t", namespaces=NS)
    assert len(text_nodes) == 1, (para_id, len(text_nodes))
    old_text = text_nodes[0].text or ""
    assert old_fragment in old_text, (para_id, old_fragment)
    new_text = old_text.replace(old_fragment, new_fragment, 1)
    replace_once(old_text, new_text)

# Таблица 4 «Описание полей таблиц базы данных»: находим её по уникальной первой строке Hotels.
tables = tree.xpath("/w:document/w:body/w:tbl", namespaces=NS)
field_tables = [table for table in tables if table.xpath(".//w:t[text()='Hotels']", namespaces=NS)]
assert len(field_tables) == 1, len(field_tables)
fields_table = field_tables[0]
for old_name in ("Hotels", "Rooms", "Users", "Promos", "Services", "Sessions"):
    in_document = tree.xpath("//w:t[text()=$name]", namespaces=NS, name=old_name)
    in_fields_table = fields_table.xpath(".//w:t[text()=$name]", namespaces=NS, name=old_name)
    assert len(in_document) == len(in_fields_table) == 1, (old_name, len(in_document), len(in_fields_table))
    replace_text_node_once(old_name, old_name.lower())

# Листинг Д.2 должен повторять текущий исходник страницы каталога номеров.
source_path = ROOT / "frontend/app/pages/rooms/index.vue"
source_lines = source_path.read_text(encoding="utf-8").splitlines()
new_listing_line = next(line for line in source_lines if "<p v-if=\"rooms && status !== 'pending'\">" in line)
old_listing_line = (
    "          <p v-if=\"rooms && status !== 'pending'\">Найдено <strong>{{ rooms.length }}</strong> "
    "{{ rooms.length === 1 ? 'вариант' : 'вариантов' }}</p>"
)
assert new_listing_line != old_listing_line
replace_once(old_listing_line, new_listing_line)

XML_PATH.write_bytes(raw)
print(f"Исправлено: {len(paragraph_changes)} абзаца, 6 имён таблиц, 1 строка листинга Д.2")
