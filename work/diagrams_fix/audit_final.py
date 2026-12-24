import hashlib
import re
import sys
import zipfile
from pathlib import Path
from docx import Document
from lxml import etree

path = Path(sys.argv[1])
baseline = Path("work/diagrams_fix/edit/baseline.docx")
assets = Path("report/assets/diagrams")
expected = [
    "Модель организационной структуры гостиницы Kivana",
    "Главная страница web-сайта сети AZIMUT Hotels",
    "Главная страница web-сайта сети отелей Cosmos",
    "Полная атрибутивная информационно-логическая модель данных",
    "Схема базы данных",
    "Диаграмма размещения компонентов web-приложения",
    "Общая диаграмма вариантов использования web-приложения",
    "Декомпозиционная диаграмма варианта использования «Бронирование номера»",
    "Диаграмма деятельности «Бронирование номера»",
    "Диаграмма деятельности «Регистрация и вход в систему»",
    "Диаграмма деятельности «Обработка заявки администратором»",
    "Главная страница неавторизованного пользователя",
]
errors = []
doc = Document(path)
captions = [p for p in doc.paragraphs if p.style.name == "Рисунок"]
if len(captions) != 45:
    errors.append(f"captions={len(captions)} expected45")
for index, caption in enumerate(captions, 1):
    text = caption.text
    if "\t" in text or text.endswith("."):
        errors.append(f"bad caption {index}: {text!r}")
    if re.match(r"Рисунок\s+\d+\.", text):
        errors.append(f"manual prefix in auto caption {index}: {text}")
    if index <= len(expected) and text != expected[index - 1]:
        errors.append(f"caption {index}: {text!r} != {expected[index - 1]!r}")

W = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
A = "http://schemas.openxmlformats.org/drawingml/2006/main"
R = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
NS = {"w": W, "a": A, "r": R}
with zipfile.ZipFile(path) as z:
    root = etree.fromstring(z.read("word/document.xml"))
    body = root.find(f"{{{W}}}body")
    drawings = body.xpath("./w:p[.//a:blip]", namespaces=NS)
    if len(drawings) != 45:
        errors.append(f"drawings={len(drawings)} expected45")
    media = {name: hashlib.sha256(z.read(name)).hexdigest() for name in z.namelist() if name.startswith("word/media/")}
    rels = etree.fromstring(z.read("word/_rels/document.xml.rels"))
    targets = {rel.get("Id"): rel.get("Target") for rel in rels}
    drawing_media = {}
    for order, paragraph in enumerate(drawings, 1):
        rid = paragraph.xpath(".//a:blip/@r:embed", namespaces=NS)[0]
        drawing_media[order] = media.get("word/" + targets[rid])
with zipfile.ZipFile(baseline) as z:
    for order in [2, 3] + list(range(12, 46)):
        number = order if order in {2, 3} else order + 1
        name = f"word/media/image{number}.png"
        old = hashlib.sha256(z.read(name)).hexdigest()
        if drawing_media.get(order) != old:
            errors.append(f"screenshot changed at drawing {order}: {name}")
for order, source_name in {1:"01_org_chart.png",4:"02_ie_logical.png",5:"03_db_schema.png",6:"04_deployment.png",7:"05_uc_general.png",8:"06_uc_booking.png",9:"08_act_booking.png",10:"09_act_auth.png",11:"10_act_admin.png"}.items():
    if drawing_media.get(order) != hashlib.sha256((assets / source_name).read_bytes()).hexdigest():
        errors.append(f"model image mismatch at drawing {order}: {source_name}")

ref_re = re.compile(r"(?:рисунке|рисунках|рисунок)\s+(\d+)(?:\s*[–-]\s*(\d+))?", re.I)
refs = []
for i, p in enumerate(doc.paragraphs):
    if p.style.name == "Рисунок":
        continue
    for match in ref_re.finditer(p.text):
        start = int(match.group(1))
        end = int(match.group(2)) if match.group(2) else start
        refs.append((i, start, end, p.text[:160]))
for i, start, end, text in refs:
    if not (1 <= start <= 45 and 1 <= end <= 45 and start <= end):
        errors.append(f"bad reference {start}-{end}: {text}")
for number in range(1, 46):
    positions = [i for i, start, end, _ in refs if start <= number <= end]
    if not positions:
        errors.append(f"figure {number} has no text reference")
        continue
    drawing_positions = [i for i, p in enumerate(doc.paragraphs) if p._p.xpath(".//a:blip")]
    if positions[0] > drawing_positions[number - 1]:
        errors.append(f"figure {number} first reference is after image")

interface_refs = []
in_interface = False
for p in doc.paragraphs:
    if p.text.startswith("2.4 Описание разработанного интерфейса") and p.style.name.casefold() in {"heading 2", "заголовок 2"}:
        in_interface = True
        continue
    if p.text == "Заключение":
        in_interface = False
    if in_interface and p.style.name != "Рисунок":
        interface_refs.extend(int(m.group(1)) for m in ref_re.finditer(p.text))
if interface_refs != list(range(12, 46)):
    errors.append(f"interface reference sequence: {interface_refs}")

full_text = "\n".join(p.text for p in doc.paragraphs)
for forbidden in ["Диаграмма вариантов использования неавторизованного пользователя", "Диаграмма вариантов использования гостя", "Диаграмма вариантов использования администратора", "Рисунок 6. Рисунок 6.", "ChatGPT", "искусственного интеллекта", "нейросет"]:
    if forbidden in full_text:
        errors.append(f"forbidden text: {forbidden}")
if re.search(r"\bИИ\b", full_text):
    errors.append("AI abbreviation found")

print(f"file={path}")
print(f"drawings=45 captions={len(captions)} references={len(refs)} interface_refs={len(interface_refs)}")
if errors:
    print("FAILED")
    for error in errors:
        print("-", error)
    raise SystemExit(1)
print("PASSED: model images, captions, sequential references, unchanged screenshots, no old UC variants")
