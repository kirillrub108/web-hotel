from __future__ import annotations

from copy import deepcopy
from pathlib import Path
import shutil

from lxml import etree
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
WORK = ROOT / "report" / "work_compact_layout" / "unpacked"
DIAGRAMS = ROOT / "report" / "assets" / "diagrams"
DOC = WORK / "word" / "document.xml"

NS = {
    "w": "http://schemas.openxmlformats.org/wordprocessingml/2006/main",
    "w14": "http://schemas.microsoft.com/office/word/2010/wordml",
    "r": "http://schemas.openxmlformats.org/officeDocument/2006/relationships",
    "a": "http://schemas.openxmlformats.org/drawingml/2006/main",
    "wp": "http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing",
}
W = f"{{{NS['w']}}}"
W14 = f"{{{NS['w14']}}}"


def by_id(root, value):
    found = root.xpath(f'.//w:p[@w14:paraId="{value}"]', namespaces=NS)
    if len(found) != 1:
        raise RuntimeError(f"Paragraph {value}: {len(found)} matches")
    return found[0]


def replace_text(p, text):
    rpr = None
    for run in p.xpath(".//w:r", namespaces=NS):
        candidate = run.find(W + "rPr")
        if candidate is not None:
            rpr = deepcopy(candidate)
            break
    ppr = p.find(W + "pPr")
    for child in list(p):
        if child is not ppr:
            p.remove(child)
    run = etree.SubElement(p, W + "r")
    if rpr is not None:
        run.append(rpr)
    node = etree.SubElement(run, W + "t")
    node.text = text


parser = etree.XMLParser(remove_blank_text=False)
tree = etree.parse(str(DOC), parser)
root = tree.getroot()

replacements = {
    "4F064C04": "На общей диаграмме (рисунок 7) двенадцать укрупнённых вариантов использования сгруппированы в три колонки: действия гостя, общие действия и администрирование. Посетитель инициирует просмотр публичных сведений, регистрацию с подтверждением электронной почты, вход и восстановление доступа. Зарегистрированный пользователь связан с просмотром публичных сведений и работой с профилем, включая смену пароля и выход. Гость и администратор — его специализации, поэтому наследуют только эти общие функции и не наследуют функции друг друга. Гостю непосредственно доступны четыре варианта: бронирование номера, работа с собственными бронями, заказ и отмена услуг, выбор времени уборки. Администратору — обработка заявок и журнала брони, ведение клиентской базы, управление акциями, номерами и услугами, обработка заказов услуг и графика уборки. Укрупнённые варианты использования детализированы перечнями ниже и ролевыми диаграммами на рисунках 9–11. Внешний сервис Resend показан вторичным актёром и вызывается только сервером FastAPI. По образцу контрольной работы браузер, Nuxt/Nitro, FastAPI, PostgreSQL и БД Kivana показаны системными актёрами со стереотипом «system» на общей, декомпозиционной и всех ролевых диаграммах. Граница на схемах ограничивает функциональную модель приложения, поэтому технические участники взаимодействия вынесены за неё. Для устранения повторяющихся линий техническое взаимодействие показано один раз на каждой схеме как общий путь обращения для всех вариантов использования: Браузер → Nuxt/Nitro → FastAPI → PostgreSQL 16 → БД Kivana; FastAPI → Resend при отправке письма. Пользовательские роли не обращаются напрямую к API, СУБД или базе данных. Протоколы и параметры этой цепочки раскрыты на диаграмме размещения (рисунок 6).",
    "65464C17": "Детальные ролевые диаграммы на рисунках 9–11 соответствуют приведённым выше перечням функций. На каждой схеме граница системы отделяет варианты использования от актёров. Каждая ассоциация пользовательской роли проведена отдельной сплошной линией без разветвляющихся шин; отношения «include» и «extend» показаны пунктирными стрелками с направлением на включаемый или расширяемый вариант. Системные актёры вынесены за границу функциональной модели. Их общая цепочка приведена один раз справа и относится ко всем вариантам использования схемы: браузер обращается к Nuxt/Nitro, затем к FastAPI, далее к PostgreSQL и БД Kivana; только FastAPI обращается к Resend. Повторяющиеся линии от каждого овала к каждому техническому участнику не строятся.",
}

for value, text in replacements.items():
    replace_text(by_id(root, value), text)
tree.write(str(DOC), xml_declaration=True, encoding="UTF-8", standalone=True)

image_map = {
    "rId17": ("05_uc_general.png", "image7.png", 16.0),
    "rId18": ("06_uc_booking.png", "image8.png", 16.0),
    "rId61": ("05a_uc_visitor.png", "image46.png", 15.6),
    "rId62": ("05b_uc_guest.png", "image47.png", 15.0),
    "rId63": ("05c_uc_admin.png", "image48.png", 16.0),
}

for rid, (source, target, width_cm) in image_map.items():
    source_path = DIAGRAMS / source
    with Image.open(source_path) as image:
        width_px, height_px = image.size
    height_cm = width_cm * height_px / width_px
    blips = root.xpath(f'.//a:blip[@r:embed="{rid}"]', namespaces=NS)
    if len(blips) != 1:
        raise RuntimeError(f"Image {rid}: {len(blips)} matches")
    drawing = blips[0]
    while drawing is not None and drawing.tag != W + "drawing":
        drawing = drawing.getparent()
    if drawing is None:
        raise RuntimeError(f"Drawing not found for {rid}")
    cx, cy = round(width_cm * 360000), round(height_cm * 360000)
    for extent in drawing.xpath(".//wp:extent", namespaces=NS):
        extent.set("cx", str(cx))
        extent.set("cy", str(cy))
    for extent in drawing.xpath(".//a:xfrm/a:ext", namespaces=NS):
        extent.set("cx", str(cx))
        extent.set("cy", str(cy))
    shutil.copyfile(source_path, WORK / "word" / "media" / target)
    print(f"{source}: {width_cm:.2f} × {height_cm:.2f} см")

tree.write(str(DOC), xml_declaration=True, encoding="UTF-8", standalone=True)
print(f"Updated {len(replacements)} explanations and {len(image_map)} diagrams")
