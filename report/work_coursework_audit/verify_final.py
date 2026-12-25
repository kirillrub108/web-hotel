"""Финальная проверка: исходник не изменён, а в копии изменены только запланированные тексты."""
from collections import Counter
from hashlib import sha256
from pathlib import Path
from zipfile import ZipFile

from lxml import etree

ROOT = Path(r"C:/Users/Kirill/Desktop/web-hotel")
REPORT = ROOT / "report"
WORK = REPORT / "work_coursework_audit"
SOURCE = REPORT / "Курсовая_работа_Рубец_СТО_САФУ.docx"
BASELINE = WORK / "baseline.docx"
FINAL = REPORT / "Курсовая_работа_Рубец_СТО_САФУ_проверено.docx"
NS = {
    "w": "http://schemas.openxmlformats.org/wordprocessingml/2006/main",
    "w14": "http://schemas.microsoft.com/office/word/2010/wordml",
    "a": "http://schemas.openxmlformats.org/drawingml/2006/main",
}


def digest(path: Path) -> str:
    return sha256(path.read_bytes()).hexdigest()


with ZipFile(SOURCE) as source_zip, ZipFile(BASELINE) as baseline_zip, ZipFile(FINAL) as final_zip:
    assert source_zip.testzip() is None
    assert baseline_zip.testzip() is None
    assert final_zip.testzip() is None
    assert source_zip.namelist() == baseline_zip.namelist(), "Исходный DOCX отличается от исходной рабочей копии"
    for name in source_zip.namelist():
        assert source_zip.read(name) == baseline_zip.read(name), f"Исходный DOCX изменён: {name}"
    assert baseline_zip.namelist() == final_zip.namelist(), "Изменился состав частей DOCX"
    changed_parts = [name for name in baseline_zip.namelist() if baseline_zip.read(name) != final_zip.read(name)]
    assert changed_parts == ["word/document.xml"], changed_parts
    base_xml = baseline_zip.read("word/document.xml")
    final_xml = final_zip.read("word/document.xml")

base_tree = etree.fromstring(base_xml)
final_tree = etree.fromstring(final_xml)
base_texts = base_tree.xpath("//w:t", namespaces=NS)
final_texts = final_tree.xpath("//w:t", namespaces=NS)
assert len(base_texts) == len(final_texts)
actual_changes = Counter((old.text or "", new.text or "") for old, new in zip(base_texts, final_texts) if old.text != new.text)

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
expected_changes = Counter()
for para_id, (old_fragment, new_fragment) in paragraph_changes.items():
    old_para = base_tree.xpath("//w:p[@w14:paraId=$para_id]", namespaces=NS, para_id=para_id)
    new_para = final_tree.xpath("//w:p[@w14:paraId=$para_id]", namespaces=NS, para_id=para_id)
    assert len(old_para) == len(new_para) == 1
    old_text = "".join(old_para[0].xpath(".//w:t/text()", namespaces=NS))
    new_text = "".join(new_para[0].xpath(".//w:t/text()", namespaces=NS))
    assert old_fragment in old_text and old_fragment not in new_text
    assert new_text == old_text.replace(old_fragment, new_fragment, 1)
    expected_changes[(old_text, new_text)] += 1

for old_name in ("Hotels", "Rooms", "Users", "Promos", "Services", "Sessions"):
    expected_changes[(old_name, old_name.lower())] += 1

old_listing_line = (
    "          <p v-if=\"rooms && status !== 'pending'\">Найдено <strong>{{ rooms.length }}</strong> "
    "{{ rooms.length === 1 ? 'вариант' : 'вариантов' }}</p>"
)
source_lines = (ROOT / "frontend/app/pages/rooms/index.vue").read_text(encoding="utf-8").splitlines()
new_listing_line = next(line for line in source_lines if "<p v-if=\"rooms && status !== 'pending'\">" in line)
expected_changes[(old_listing_line, new_listing_line)] += 1

assert actual_changes == expected_changes, (actual_changes - expected_changes, expected_changes - actual_changes)
assert sum(actual_changes.values()) == 11

# Структура, рисунки и связи изображений не менялись.
for xpath in ("//w:p", "//w:tbl", "//w:drawing", "//a:blip"):
    assert len(base_tree.xpath(xpath, namespaces=NS)) == len(final_tree.xpath(xpath, namespaces=NS)), xpath
assert base_tree.xpath("//a:blip/@r:embed", namespaces={**NS, "r": "http://schemas.openxmlformats.org/officeDocument/2006/relationships"}) == final_tree.xpath("//a:blip/@r:embed", namespaces={**NS, "r": "http://schemas.openxmlformats.org/officeDocument/2006/relationships"})

report = "\n".join([
    "Финальная проверка пройдена.",
    "Исходный DOCX не изменён.",
    "Изменённые части пакета: word/document.xml (только 11 запланированных текстовых замен).",
    "Изображения, диаграммы, стили, отношения и остальные части DOCX идентичны исходнику.",
    f"SHA-256 исходника: {digest(SOURCE)}",
    f"SHA-256 результата: {digest(FINAL)}",
    f"Размер результата: {FINAL.stat().st_size} байт",
]) + "\n"
(WORK / "final_verification.txt").write_text(report, encoding="utf-8")
print(report)
