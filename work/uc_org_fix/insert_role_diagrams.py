from copy import deepcopy
from hashlib import md5
from pathlib import Path
from shutil import copyfile
import re

from lxml import etree
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
WORK = ROOT / "work" / "uc_org_fix"
UNPACKED = WORK / "unpacked"
DOCUMENT = UNPACKED / "word" / "document.xml"
RELS = UNPACKED / "word" / "_rels" / "document.xml.rels"

NS = {
    "w": "http://schemas.openxmlformats.org/wordprocessingml/2006/main",
    "w14": "http://schemas.microsoft.com/office/word/2010/wordml",
    "wp": "http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing",
    "a": "http://schemas.openxmlformats.org/drawingml/2006/main",
    "pic": "http://schemas.openxmlformats.org/drawingml/2006/picture",
    "r": "http://schemas.openxmlformats.org/officeDocument/2006/relationships",
    "pr": "http://schemas.openxmlformats.org/package/2006/relationships",
}
W14_PARA_ID = f"{{{NS['w14']}}}paraId"
W14_TEXT_ID = f"{{{NS['w14']}}}textId"
R_EMBED = f"{{{NS['r']}}}embed"

TEXTS = {
    "310A69F2": (
        "Общая диаграмма вариантов использования и декомпозиция ключевого варианта использования представлены "
        "на рисунках\u00a07–8, а полные диаграммы по ролям — на рисунках\u00a09–11. Общая диаграмма определяет "
        "границу системы, роли пользователей и доступные им функции; декомпозиция раскрывает обязательные и "
        "альтернативные ветви бронирования; ролевые диаграммы детализируют функции каждой роли и взаимодействие "
        "с внешним почтовым сервисом. Общая и ролевые модели выполнены в Graphviz [6], декомпозиционная — в "
        "PlantUML [23] по нотации UML [24]."
    ),
    "4F064C04": (
        "На общей диаграмме (рисунок\u00a07) двенадцать укрупнённых вариантов использования сгруппированы в три "
        "колонки: действия гостя, общие действия и администрирование. Посетитель инициирует просмотр публичных "
        "сведений, регистрацию с подтверждением электронной почты, вход и восстановление доступа. "
        "Зарегистрированный пользователь связан с просмотром публичных сведений и работой с профилем, включая "
        "смену пароля и выход. Гость и администратор — его специализации, поэтому наследуют только эти общие "
        "функции и не наследуют функции друг друга. Гостю непосредственно доступны четыре варианта: бронирование "
        "номера, работа с собственными бронями, заказ и отмена услуг, выбор времени уборки. Администратору — "
        "обработка заявок и журнала брони, ведение клиентской базы, управление акциями, номерами и услугами, "
        "обработка заказов услуг и графика уборки. Укрупнённые варианты использования детализированы перечнями "
        "ниже и ролевыми диаграммами на рисунках\u00a09–11. Внешний сервис Resend показан вторичным актёром там, "
        "где сценарий отправляет письмо. PostgreSQL, таблицы БД, браузер, Nuxt/Nitro и FastAPI находятся внутри "
        "системы и не изображены внешними актёрами; для наглядности они вынесены в отдельную техническую легенду "
        "каждой ролевой диаграммы."
    ),
}

ROLE_INTRO = (
    "Детальные ролевые диаграммы на рисунках\u00a09–11 соответствуют приведённым выше перечням функций. На каждой "
    "схеме граница системы отделяет варианты использования от актёров, а общие шины ассоциаций позволяют показать "
    "все связи без пересечения овалов. Resend участвует только в сценариях, при которых отправляется письмо. "
    "Техническая легенда напоминает состав среды размещения, но не обозначает её компоненты актёрами."
)

NEW_FIGURES = [
    ("05a_uc_visitor.png", "Диаграмма вариантов использования роли «Посетитель»"),
    ("05b_uc_guest.png", "Диаграмма вариантов использования роли «Гость»"),
    ("05c_uc_admin.png", "Диаграмма вариантов использования роли «Администратор»"),
]

parser = etree.XMLParser(remove_blank_text=False)
tree = etree.parse(str(DOCUMENT), parser)
root = tree.getroot()


def para_text(paragraph):
    return "".join(paragraph.xpath(".//w:t/text()", namespaces=NS))


def set_para_text(paragraph, text):
    nodes = paragraph.xpath(".//w:t", namespaces=NS)
    assert nodes, "Paragraph has no text nodes"
    nodes[0].text = text
    nodes[0].attrib.pop("{http://www.w3.org/XML/1998/namespace}space", None)
    for node in nodes[1:]:
        node.text = ""
        node.attrib.pop("{http://www.w3.org/XML/1998/namespace}space", None)


def para_by_id(para_id):
    found = root.xpath(f"//w:p[@w14:paraId='{para_id}']", namespaces=NS)
    assert len(found) == 1, (para_id, len(found))
    return found[0]


def para_by_prefix(prefix):
    found = [p for p in root.xpath("//w:p", namespaces=NS) if para_text(p).startswith(prefix)]
    assert len(found) == 1, (prefix, len(found))
    return found[0]


def fresh_para_id(key):
    while True:
        candidate = md5(key.encode("utf-8")).hexdigest()[:8].upper()
        if not root.xpath(f"//w:p[@w14:paraId='{candidate}']", namespaces=NS):
            return candidate
        key += "_"


reference = re.compile(r"рисун(?:ок|ка|ке|ки|ков|ках)\s+\d+(?:\s*[–—-]\s*\d+)?")
shifted = []


def shift_match(match):
    value = match.group(0)
    shifted_value = re.sub(r"\d+", lambda n: str(int(n.group(0)) + 3) if int(n.group(0)) >= 9 else n.group(0), value)
    if shifted_value != value:
        shifted.append((value, shifted_value))
    return shifted_value


for text_node in root.xpath("//w:t", namespaces=NS):
    if text_node.text:
        text_node.text = reference.sub(shift_match, text_node.text)
print(f"Shifted {len(shifted)} figure references by +3")
for old, new in shifted:
    print(f"  {old} -> {new}")

for para_id, text in TEXTS.items():
    set_para_text(para_by_id(para_id), text)

role_paragraphs = [
    ("Посетитель, то есть", "Посетитель, то есть неавторизованный пользователь (рисунок\u00a09):"),
    ("Гость, то есть", "Гость, то есть зарегистрированный пользователь с ролью guest (рисунок\u00a010):"),
    ("Администратор (", "Администратор (рисунок\u00a011):"),
]
for prefix, text in role_paragraphs:
    set_para_text(para_by_prefix(prefix), text)

rels_tree = etree.parse(str(RELS), parser)
rels_root = rels_tree.getroot()
existing_rids = {rel.get("Id") for rel in rels_root}
rid_numbers = [int(match.group(1)) for rid in existing_rids if (match := re.fullmatch(r"rId(\d+)", rid))]
next_rid = max(rid_numbers, default=0) + 1
new_rids = []
for _ in NEW_FIGURES:
    while f"rId{next_rid}" in existing_rids:
        next_rid += 1
    rid = f"rId{next_rid}"
    next_rid += 1
    existing_rids.add(rid)
    new_rids.append(rid)

max_drawing_id = max(int(value) for value in root.xpath("//wp:docPr/@id", namespaces=NS))
image_template = para_by_id("31CD9F7C")
caption_template = para_by_id("386C31BD")
role_intro_template = para_by_id("757F5ADC")
insert_after = caption_template
parent = caption_template.getparent()


def insert_clone(template, key):
    clone = deepcopy(template)
    clone.set(W14_PARA_ID, fresh_para_id(key))
    clone.set(W14_TEXT_ID, "77777777")
    parent.insert(parent.index(insert_after) + 1, clone)
    return clone


role_intro = insert_clone(role_intro_template, "role-intro")
set_para_text(role_intro, ROLE_INTRO)
insert_after = role_intro

for index, ((filename, caption), rid) in enumerate(zip(NEW_FIGURES, new_rids), start=1):
    media_number = 45 + index
    media_name = f"image{media_number}.png"
    source = ROOT / "report" / "assets" / "diagrams" / filename
    destination = UNPACKED / "word" / "media" / media_name
    if destination.exists():
        assert destination.read_bytes() == source.read_bytes(), destination
    else:
        copyfile(source, destination)

    image_para = insert_clone(image_template, filename)
    blips = image_para.xpath(".//a:blip", namespaces=NS)
    assert len(blips) == 1
    blips[0].set(R_EMBED, rid)
    max_drawing_id += 1
    doc_pr = image_para.xpath(".//wp:docPr", namespaces=NS)[0]
    doc_pr.set("id", str(max_drawing_id))
    doc_pr.set("name", f"Рисунок {media_number}")
    doc_pr.set("descr", caption)
    c_nv_pr = image_para.xpath(".//pic:cNvPr", namespaces=NS)[0]
    c_nv_pr.set("name", media_name)
    c_nv_pr.set("descr", caption)

    with Image.open(source) as image:
        width_px, height_px = image.size
    width = 5040000
    height = round(width * height_px / width_px)
    extents = image_para.xpath(".//wp:extent | .//a:xfrm/a:ext", namespaces=NS)
    assert len(extents) == 2
    for extent in extents:
        extent.set("cx", str(width))
        extent.set("cy", str(height))

    insert_after = image_para
    caption_para = insert_clone(caption_template, filename + "-caption")
    set_para_text(caption_para, caption)
    insert_after = caption_para

    relationship = etree.Element(f"{{{NS['pr']}}}Relationship")
    relationship.set("Id", rid)
    relationship.set("Type", "http://schemas.openxmlformats.org/officeDocument/2006/relationships/image")
    relationship.set("Target", f"media/{media_name}")
    rels_root.append(relationship)
    print(f"Inserted {media_name} as {rid}: {width}x{height} EMU — {caption}")

assert len(root.xpath("//w:p[w:pPr/w:pStyle[@w:val='a3']]", namespaces=NS)) == 48
assert "рисунок\u00a048" in "\n".join(root.xpath("//w:t/text()", namespaces=NS))

tree.write(str(DOCUMENT), encoding="UTF-8", xml_declaration=True, standalone=True)
rels_tree.write(str(RELS), encoding="UTF-8", xml_declaration=True, standalone=True)
print("Document and relationships updated; total figure captions: 48")
