from pathlib import Path
from shutil import copyfile

from lxml import etree
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
WORK = ROOT / "work" / "uc_org_fix"
UNPACKED = WORK / "unpacked"
DOCUMENT = UNPACKED / "word" / "document.xml"

NS = {
    "w": "http://schemas.openxmlformats.org/wordprocessingml/2006/main",
    "w14": "http://schemas.microsoft.com/office/word/2010/wordml",
    "wp": "http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing",
    "a": "http://schemas.openxmlformats.org/drawingml/2006/main",
}
PARA_ID = f"{{{NS['w14']}}}paraId"

TEXTS = {
    "34561BE8": (
        "Модель организационной структуры гостиницы Kivana по нотации ARIS Org chart (Organizational chart) "
        "приведена на рисунке\u00a01. Организационные единицы и должности показаны карточками с раздельными "
        "зонами стереотипа и названия, светло-серым разделителем, белым или светло-серым фоном и тёмным контуром; "
        "использованы стереотипы «Organizational unit» и «Role». Иерархия подчинённости передана линиями сверху "
        "вниз, которые проведены по свободным участкам и не пересекают карточки. Модель построена средствами "
        "Graphviz [6]."
    ),
    "310A69F2": (
        "Общая диаграмма вариантов использования и декомпозиция ключевого варианта использования представлены "
        "на рисунках\u00a07–8. Общая диаграмма определяет границу системы, роли пользователей и доступные им "
        "функции; декомпозиция раскрывает обязательные и альтернативные ветви бронирования, не повторяя общую "
        "модель и не подменяя варианты использования техническими операциями. Общая модель выполнена в Graphviz "
        "[6], декомпозиционная — в PlantUML [23] по нотации UML [24]."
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
        "ниже. PostgreSQL, таблицы БД, браузер, Nuxt/Nitro и FastAPI находятся внутри системы и не изображены "
        "внешними актёрами."
    ),
    "757F5ADC": (
        "Для декомпозиции выбран центральный процесс системы — «Бронирование номера» (рисунок\u00a08). В базовый "
        "сценарий по отношению «include» включены выбор номера и параметров проживания, а также расчёт стоимости "
        "проживания. Применение промокода связано с расчётом стоимости по «extend» и выполняется только при "
        "указании промокода. Автоматическое решение по заявке и ручное рассмотрение заявки показаны как "
        "специализации общего варианта «Бронирование номера»: выбор ветви зависит от правил и результата проверки "
        "заявки. Проверка доступности, снимок цены, запись событий, создание задач уборки и уведомления являются "
        "техническими шагами реализации и поэтому не выделены псевдо-ВИ; их последовательность раскрыта на "
        "диаграмме деятельности (рисунок\u00a09), а обработка администратором — на рисунке\u00a011."
    ),
}

IMAGES = {
    "66795DC2": (ROOT / "report/assets/diagrams/01_org_chart.png", "image1.png", 5940000),
    "01FE22CC": (ROOT / "report/assets/diagrams/05_uc_general.png", "image7.png", 5760000),
    "31CD9F7C": (ROOT / "report/assets/diagrams/06_uc_booking.png", "image8.png", 5760000),
}

parser = etree.XMLParser(remove_blank_text=False)
tree = etree.parse(str(DOCUMENT), parser)
paragraphs = {
    p.get(PARA_ID): p
    for p in tree.xpath("//w:p[@w14:paraId]", namespaces=NS)
    if p.get(PARA_ID) in set(TEXTS) | set(IMAGES)
}
assert set(paragraphs) == set(TEXTS) | set(IMAGES), set(paragraphs)

for para_id, new_text in TEXTS.items():
    paragraph = paragraphs[para_id]
    text_nodes = paragraph.xpath(".//w:t", namespaces=NS)
    assert text_nodes, para_id
    old_text = "".join(node.text or "" for node in text_nodes)
    assert old_text.strip(), para_id
    text_nodes[0].text = new_text
    text_nodes[0].attrib.pop("{http://www.w3.org/XML/1998/namespace}space", None)
    for node in text_nodes[1:]:
        node.text = ""
        node.attrib.pop("{http://www.w3.org/XML/1998/namespace}space", None)
    print(f"TEXT {para_id}: {len(old_text)} -> {len(new_text)} chars")

for para_id, (source, media_name, width) in IMAGES.items():
    paragraph = paragraphs[para_id]
    extents = paragraph.xpath(".//wp:extent", namespaces=NS)
    inner_extents = paragraph.xpath(".//a:xfrm/a:ext", namespaces=NS)
    assert len(extents) == 1 and len(inner_extents) == 1, para_id
    with Image.open(source) as image:
        pixel_width, pixel_height = image.size
    height = round(width * pixel_height / pixel_width)
    for extent in (*extents, *inner_extents):
        extent.set("cx", str(width))
        extent.set("cy", str(height))
    destination = UNPACKED / "word" / "media" / media_name
    copyfile(source, destination)
    print(f"IMAGE {para_id}: {media_name}, {pixel_width}x{pixel_height}px, {width}x{height} EMU")

tree.write(str(DOCUMENT), encoding="UTF-8", xml_declaration=True, standalone=True)
print(f"Updated {DOCUMENT}")
