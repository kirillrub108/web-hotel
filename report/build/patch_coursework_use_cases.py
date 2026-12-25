from __future__ import annotations

from copy import deepcopy
from pathlib import Path
import shutil

from lxml import etree

ROOT = Path(__file__).resolve().parents[2]
WORK = ROOT / "report" / "work_coursework" / "unpacked"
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


def para_id(p):
    return p.get(W14 + "paraId")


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


def insert_items_after(anchor, items):
    current = anchor
    for text in items:
        new_p = deepcopy(anchor)
        new_p.attrib.pop(W14 + "paraId", None)
        new_p.attrib.pop(W14 + "textId", None)
        replace_text(new_p, text)
        current.addnext(new_p)
        current = new_p
    return current


parser = etree.XMLParser(remove_blank_text=False)
tree = etree.parse(str(DOC), parser)
root = tree.getroot()

replacements = {
    "310A69F2": "Общая диаграмма вариантов использования и декомпозиция ключевого варианта использования представлены на рисунках 7–8, а полные диаграммы по ролям — на рисунках 9–11. Общая диаграмма определяет границу системы, роли пользователей и доступные им функции; декомпозиция раскрывает обязательные и альтернативные ветви бронирования; ролевые диаграммы детализируют функции каждой роли и взаимодействие с системными актёрами и внешним почтовым сервисом. Общая и ролевые модели выполнены в Graphviz [6], декомпозиционная — в PlantUML [23] по нотации UML [24].",
    "4F064C04": "На общей диаграмме (рисунок 7) двенадцать укрупнённых вариантов использования сгруппированы в три колонки: действия гостя, общие действия и администрирование. Посетитель инициирует просмотр публичных сведений, регистрацию с подтверждением электронной почты, вход и восстановление доступа. Зарегистрированный пользователь связан с просмотром публичных сведений и работой с профилем, включая смену пароля и выход. Гость и администратор — его специализации, поэтому наследуют только эти общие функции и не наследуют функции друг друга. Гостю непосредственно доступны четыре варианта: бронирование номера, работа с собственными бронями, заказ и отмена услуг, выбор времени уборки. Администратору — обработка заявок и журнала брони, ведение клиентской базы, управление акциями, номерами и услугами, обработка заказов услуг и графика уборки. Укрупнённые варианты использования детализированы перечнями ниже и ролевыми диаграммами на рисунках 9–11. Внешний сервис Resend показан вторичным актёром там, где сценарий отправляет письмо. По образцу контрольной работы браузер, Nuxt/Nitro, FastAPI, PostgreSQL и БД Kivana показаны системными актёрами со стереотипом «system» на общей, декомпозиционной и всех ролевых диаграммах. Граница на схемах ограничивает функциональную модель приложения, поэтому технические участники взаимодействия вынесены за неё. Для читаемости приведены характерные ассоциации системных актёров; полная цепочка размещения и обмена данными раскрыта отдельно на диаграмме размещения (рисунок 6).",
    "61D6965E": "Просмотр карточки номера;",
    "005382AC": "Расчёт стоимости проживания на выбранные даты;",
    "1EC8B0E4": "Просмотр каталога дополнительных услуг;",
    "1436DB59": "Просмотр контактов и политики обработки персональных данных;",
    "17898FE5": "Регистрация;",
    "1361FE44": "Подтверждение электронной почты;",
    "6962A783": "Просмотр сведений о гостинице и каталогов;",
    "08C13BCA": "Бронирование номера с обязательным расчётом стоимости и условным применением промокода;",
    "781F56C6": "Просмотр списка своих броней;",
    "6550D214": "Просмотр брони и истории изменения её статуса;",
    "689835AF": "Отмена брони;",
    "32507469": "Заказ дополнительной услуги к подтверждённой брони;",
    "538EA0F5": "Отмена заказа дополнительной услуги;",
    "21C1B56A": "Выбор времени ежедневной уборки;",
    "1F597841": "Просмотр персональных и общих акций;",
    "7C558C2F": "Просмотр заявок и броней с отбором по статусу, деталей брони и журнала её событий;",
    "78EFE88C": "Подтверждение заявки;",
    "26B93E45": "Отклонение заявки с указанием причины;",
    "2B9696D6": "Отмена брони с указанием причины;",
    "4B256B4E": "Ведение клиентской базы: CRM-статус (обычный, VIP, заблокирован) и заметка о клиенте;",
    "759267D3": "Управление акциями и промокодами;",
    "0CA5F75A": "Редактирование номеров: цены, описания и доступности для бронирования;",
    "560EE82C": "Управление каталогом услуг;",
    "14EDCDD5": "Обработка заказов услуг и изменение их статусов;",
    "757F5ADC": "Для декомпозиции выбран центральный процесс системы — «Бронирование номера» (рисунок 8). В базовый сценарий по отношению «include» включены выбор номера и параметров проживания, проверка доступности номера и дат, а также расчёт стоимости проживания: эти части обязательны при каждом оформлении заявки. Применение промокода расширяет расчёт стоимости по «extend» только при указании промокода. Автоматическое решение и ручное рассмотрение также связаны с основным вариантом по «extend», но имеют разные условия: автоматическое решение выполняется, когда заявка не требует ручной проверки, а ручное рассмотрение — когда заявка получает статус pending. Это альтернативные расширения сценария, а не специализации варианта использования; администратор связан только с ручным рассмотрением. Снимок цены, запись событий, создание задач уборки и уведомления остаются техническими шагами реализации; их последовательность раскрыта на диаграмме деятельности (рисунок 12), а обработка администратором — на рисунке 14.",
    "65464C17": "Детальные ролевые диаграммы на рисунках 9–11 соответствуют приведённым выше перечням функций. На каждой схеме граница системы отделяет варианты использования от актёров. Каждая ассоциация пользовательской роли проведена отдельной сплошной линией без разветвляющихся шин; отношения «include» и «extend» показаны пунктирными стрелками с направлением на включаемый или расширяемый вариант. Системные актёры вынесены за границу функциональной модели, а Resend участвует только в сценариях, при которых отправляется письмо.",
}

for value, text in replacements.items():
    replace_text(by_id(root, value), text)

insert_items_after(by_id(root, "1361FE44"), ["Вход в систему;", "Восстановление пароля."])
insert_items_after(by_id(root, "1F597841"), ["Редактирование профиля;", "Смена пароля;", "Выход из системы."])
insert_items_after(by_id(root, "14EDCDD5"), [
    "Ведение графика уборки номеров и статусов задач;",
    "Просмотр сведений о гостинице и каталогов;",
    "Редактирование профиля;",
    "Смена пароля;",
    "Выход из системы.",
])

image_map = {
    "rId17": ("05_uc_general.png", 16.0, 13.05),
    "rId18": ("06_uc_booking.png", 16.0, 12.73),
    "rId61": ("05a_uc_visitor.png", 15.6, 15.61),
    "rId62": ("05b_uc_guest.png", 15.0, 17.64),
    "rId63": ("05c_uc_admin.png", 16.2, 21.16),
}
media_targets = {
    "rId17": "image7.png",
    "rId18": "image8.png",
    "rId61": "image46.png",
    "rId62": "image47.png",
    "rId63": "image48.png",
}

for rid, (source, width_cm, height_cm) in image_map.items():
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
    shutil.copyfile(DIAGRAMS / source, WORK / "word" / "media" / media_targets[rid])

# All list insertions and image edits are written together only after every target resolves.
tree.write(str(DOC), xml_declaration=True, encoding="UTF-8", standalone=True)
print(f"Updated {len(replacements)} paragraphs, inserted 10 list items, replaced {len(image_map)} diagrams")
