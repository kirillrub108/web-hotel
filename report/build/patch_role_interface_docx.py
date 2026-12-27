"""Заменяет общие ДВИ на шесть ролевых схем, сохраняя остальной DOCX."""
from __future__ import annotations

from copy import deepcopy
from pathlib import Path
import hashlib
import shutil

from lxml import etree
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
WORK = ROOT / "work" / "coursework_uc" / "unpacked"
WORD = WORK / "word"
DIAGRAMS = ROOT / "assets" / "diagrams"

W = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
W14 = "http://schemas.microsoft.com/office/word/2010/wordml"
WP = "http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing"
A = "http://schemas.openxmlformats.org/drawingml/2006/main"
PIC = "http://schemas.openxmlformats.org/drawingml/2006/picture"
R = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
PR = "http://schemas.openxmlformats.org/package/2006/relationships"
NS = {"w": W, "w14": W14, "wp": WP, "a": A, "pic": PIC, "r": R, "pr": PR}
XML_SPACE = "{http://www.w3.org/XML/1998/namespace}space"


def qn(ns: str, name: str) -> str:
    return f"{{{ns}}}{name}"


def parse(path: Path):
    return etree.parse(str(path))


def save(tree, path: Path) -> None:
    tree.write(str(path), encoding="UTF-8", xml_declaration=True, standalone=True)


def para(tree, para_id: str):
    found = tree.xpath(f"//w:p[@w14:paraId='{para_id}']", namespaces=NS)
    assert len(found) == 1, (para_id, len(found))
    return found[0]


def text_of(p) -> str:
    return "".join(p.xpath(".//w:t/text()", namespaces=NS))


PPR_ORDER = (
    "pStyle", "keepNext", "keepLines", "pageBreakBefore", "framePr", "widowControl",
    "numPr", "suppressLineNumbers", "pBdr", "shd", "tabs", "suppressAutoHyphens",
    "kinsoku", "wordWrap", "overflowPunct", "topLinePunct", "autoSpaceDE", "autoSpaceDN",
    "bidi", "adjustRightInd", "snapToGrid", "spacing", "ind", "contextualSpacing",
    "mirrorIndents", "suppressOverlap", "jc", "textDirection", "textAlignment",
    "textboxTightWrap", "outlineLvl", "divId", "cnfStyle", "rPr", "sectPr", "pPrChange",
)


def ppr(p):
    found = p.find(qn(W, "pPr"))
    if found is None:
        found = etree.Element(qn(W, "pPr"))
        p.insert(0, found)
    return found


def insert_ppr(ppr_el, child) -> None:
    tag = etree.QName(child).localname
    position = PPR_ORDER.index(tag)
    for i, existing in enumerate(ppr_el):
        name = etree.QName(existing).localname
        if name in PPR_ORDER and PPR_ORDER.index(name) > position:
            ppr_el.insert(i, child)
            return
    ppr_el.append(child)


def set_flag(p, name: str) -> None:
    props = ppr(p)
    if props.find(qn(W, name)) is None:
        insert_ppr(props, etree.Element(qn(W, name)))


def set_num(p, num_id: int) -> None:
    props = ppr(p)
    old = props.find(qn(W, "numPr"))
    if old is not None:
        props.remove(old)
    num_pr = etree.Element(qn(W, "numPr"))
    ilvl = etree.SubElement(num_pr, qn(W, "ilvl"))
    ilvl.set(qn(W, "val"), "0")
    num = etree.SubElement(num_pr, qn(W, "numId"))
    num.set(qn(W, "val"), str(num_id))
    insert_ppr(props, num_pr)


def set_text(p, text: str) -> None:
    old_rpr = None
    for run in p.xpath(".//w:r[w:t]", namespaces=NS):
        rpr = run.find(qn(W, "rPr"))
        if rpr is not None:
            old_rpr = deepcopy(rpr)
        break
    for child in list(p):
        if child.tag != qn(W, "pPr"):
            p.remove(child)
    run = etree.SubElement(p, qn(W, "r"))
    if old_rpr is not None:
        run.append(old_rpr)
    node = etree.SubElement(run, qn(W, "t"))
    node.set(XML_SPACE, "preserve")
    node.text = text


def set_drawing(p, image_name: str, title: str, max_height_cm: float | None = None) -> None:
    source = DIAGRAMS / image_name
    assert source.is_file(), source
    with Image.open(source) as im:
        width_px, height_px = im.size
    width_emu = round(16.0 * 360000)
    height_emu = round(width_emu * height_px / width_px)
    if max_height_cm is not None and height_emu > round(max_height_cm * 360000):
        height_emu = round(max_height_cm * 360000)
        width_emu = round(height_emu * width_px / height_px)
    drawings = p.xpath(".//w:drawing", namespaces=NS)
    assert len(drawings) == 1, (image_name, len(drawings))
    drawing = drawings[0]
    for extent in drawing.xpath(".//wp:extent | .//a:xfrm/a:ext", namespaces=NS):
        extent.set("cx", str(width_emu))
        extent.set("cy", str(height_emu))
    for doc_pr in drawing.xpath(".//wp:docPr", namespaces=NS):
        doc_pr.set("name", title)
        doc_pr.set("descr", title)
    for pic_pr in drawing.xpath(".//pic:cNvPr", namespaces=NS):
        pic_pr.set("name", image_name)
        pic_pr.set("descr", title)
    for stale in p.xpath(".//w:lastRenderedPageBreak", namespaces=NS):
        stale.getparent().remove(stale)
    set_flag(p, "keepNext")
    # Естественная пагинация не оставляет больших пустых областей перед рисунками.
    print(f"{image_name}: {width_emu / 360000:.2f} × {height_emu / 360000:.2f} см")


def set_literal_caption(p, text: str) -> None:
    set_text(p, text)
    set_num(p, 0)  # Отключает автономер стиля a3; номер с буквой записан явно.


def main() -> None:
    doc_path = WORD / "document.xml"
    rels_path = WORD / "_rels" / "document.xml.rels"
    numbering_path = WORD / "numbering.xml"
    settings_path = WORD / "settings.xml"
    doc = parse(doc_path)
    rels = parse(rels_path)
    numbering = parse(numbering_path)
    settings = parse(settings_path)

    replacements = {
        "5B811D8F": "Диаграммы вариантов использования представлены отдельно для ролей «Посетитель», «Гость» и «Администратор» на рисунках 7а–7в. Декомпозиция варианта использования «Бронирование номера» также выполнена отдельно для каждой роли на рисунках 8а–8в. Каждая схема показывает границу функциональной модели, конкретную роль, доступные ей варианты использования и отвечающие за них элементы интерфейса. Общая объединённая диаграмма и обобщения ролей не используются. Модели подготовлены в нотации UML [24] с применением PlantUML [23].",
        "5A9B6AEF": "На рисунках 7а–7в каждый вариант использования соединён сплошной линией с собственным элементом интерфейса: страницей, формой, блоком, диалогом или кнопкой. Кружок обозначает такой элемент интерфейса, а пунктирная стрелка от браузера показывает обращение именно к нему. Таким образом, для каждого овала однозначно видно, какой элемент web-приложения обеспечивает выполнение соответствующего варианта использования. Браузер, Nuxt/Nitro, FastAPI, PostgreSQL 16 и БД Kivana вынесены за границу функциональной модели и обозначены системными актёрами со стереотипом «system»; FastAPI также взаимодействует с внешним почтовым сервисом Resend. Связи технических участников показывают реализацию обращений и не заменяют варианты использования. Пользовательские роли не обращаются напрямую к API, СУБД или базе данных. Протоколы и параметры взаимодействия раскрыты на диаграмме размещения (рисунок 6).",
        "176234C2": "Посетитель, то есть неавторизованный пользователь (рисунок 7а):",
        "5D8E0756": "Просмотр цены за ночь и условий бронирования;",
        "7EDE942F": "Гость, то есть зарегистрированный пользователь с ролью guest (рисунок 7б):",
        "0E3F05C8": "Администратор (рисунок 7в):",
        "08FD9977": "Декомпозиция варианта использования «Бронирование номера» представлена тремя самостоятельными схемами (рисунки 8а–8в), по одной для каждой роли. На рисунке 8а посетитель выбирает номер и получает доступ к бронированию через регистрацию либо вход; при необходимости подтверждает электронную почту. Непосредственно заявку он не отправляет. На рисунке 8б для гостя обязательные выбор номера и параметров проживания, проверка доступности и расчёт стоимости включены в базовый сценарий отношением «include». Применение промокода расширяет расчёт только при указании промокода, а автоматическое решение расширяет бронирование, если ручная проверка не требуется. На рисунке 8в администратор просматривает заявку и журнал событий; подтверждение, отклонение и отмена показаны условными расширениями обработки заявки. Снимок цены, запись событий, создание задач уборки и уведомления остаются техническими шагами реализации; их последовательность раскрыта на диаграммах деятельности (рисунки 12 и 14).",
        "21548480": "На всех шести схемах ассоциации роли проведены отдельными сплошными линиями без разветвляющихся шин. Каждый вариант использования соединён со своим элементом интерфейса, а браузер — пунктирной стрелкой с тем же элементом. Отношения «include» и «extend» направлены соответственно к включаемому и расширяемому варианту использования; условия расширений подписаны непосредственно у связей. Наследование и обобщение ролей, общие обобщающие пути обращения для всех вариантов использования и объединённые диаграммы для нескольких ролей не применяются. Технические участники соединены отдельными связями: браузер обращается к Nuxt/Nitro, затем к FastAPI, далее к PostgreSQL и БД Kivana; только FastAPI обращается к Resend.",
    }
    for para_id, text in replacements.items():
        p = para(doc, para_id)
        assert text_of(p), para_id
        set_text(p, text)

    image_specs = {
        "61AECE4D": ("07a_uc_visitor_interface.png", "Диаграмма вариантов использования роли «Посетитель»", 22.5),
        "426BF6A5": ("07b_uc_guest_interface.png", "Диаграмма вариантов использования роли «Гость»", 22.5),
        "70EB787D": ("07c_uc_admin_interface.png", "Диаграмма вариантов использования роли «Администратор»", 22.5),
        "03F51731": ("08a_booking_visitor.png", "Получение доступа к бронированию номера посетителем", None),
        "33A462AF": ("08b_booking_guest.png", "Декомпозиция бронирования номера для гостя", None),
    }
    media_targets = {
        "07a_uc_visitor_interface.png": "image7.png",
        "07b_uc_guest_interface.png": "image9.png",
        "07c_uc_admin_interface.png": "image10.png",
        "08a_booking_visitor.png": "image8.png",
        "08b_booking_guest.png": "image11.png",
        "08c_booking_admin.png": "image49.png",
    }
    for para_id, (image_name, title, max_height) in image_specs.items():
        set_drawing(para(doc, para_id), image_name, title, max_height)

    # Проверяем исходное соответствие связей до клонирования и перемещения.
    expected_rids = {
        "61AECE4D": "rId17", "03F51731": "rId18", "426BF6A5": "rId19",
        "70EB787D": "rId20", "33A462AF": "rId21",
    }
    for para_id, rid in expected_rids.items():
        embeds = para(doc, para_id).xpath(".//a:blip/@r:embed", namespaces=NS)
        assert embeds == [rid], (para_id, embeds)

    admin_image = deepcopy(para(doc, "03F51731"))
    admin_image.set(qn(W14, "paraId"), "8C000001")
    admin_image.set(qn(W14, "textId"), "8C000002")
    admin_caption = deepcopy(para(doc, "6C8765AD"))
    admin_caption.set(qn(W14, "paraId"), "8C000003")
    admin_caption.set(qn(W14, "textId"), "8C000004")
    blips = admin_image.xpath(".//a:blip", namespaces=NS)
    assert len(blips) == 1
    blips[0].set(qn(R, "embed"), "rId64")
    used_drawing_ids = [int(x) for x in doc.xpath("//wp:docPr/@id", namespaces=NS) if x.isdigit()]
    new_drawing_id = str(max(used_drawing_ids) + 1)
    for doc_pr in admin_image.xpath(".//wp:docPr", namespaces=NS):
        doc_pr.set("id", new_drawing_id)
    for pic_pr in admin_image.xpath(".//pic:cNvPr", namespaces=NS):
        pic_pr.set("id", new_drawing_id)
    set_drawing(admin_image, "08c_booking_admin.png", "Обработка заявки на бронирование администратором")

    captions = {
        "0A2D5AB5": "Рисунок 7а. Диаграмма вариантов использования роли «Посетитель»",
        "42E1F11B": "Рисунок 7б. Диаграмма вариантов использования роли «Гость»",
        "147A51E4": "Рисунок 7в. Диаграмма вариантов использования роли «Администратор»",
        "6C8765AD": "Рисунок 8а. Получение доступа к варианту использования «Бронирование номера» посетителем",
        "446A98A8": "Рисунок 8б. Декомпозиция варианта использования «Бронирование номера» для гостя",
    }
    for para_id, text in captions.items():
        set_literal_caption(para(doc, para_id), text)
    set_literal_caption(admin_caption, "Рисунок 8в. Декомпозиция варианта использования «Бронирование номера» для администратора")

    # Единый порядок: перечни, 7а–7в, пояснение, 8а–8в, заключение, диаграммы деятельности.
    body = doc.find(f".//{qn(W, 'body')}")
    assert body is not None
    ordered_ids = [
        "61AECE4D", "0A2D5AB5", "426BF6A5", "42E1F11B", "70EB787D", "147A51E4",
        "08FD9977", "03F51731", "6C8765AD", "33A462AF", "446A98A8", "21548480",
    ]
    moving = [para(doc, para_id) for para_id in ordered_ids]
    anchor = para(doc, "486F5101")
    for element in moving:
        body.remove(element)
    insert_at = body.index(anchor)
    sequence = moving[:11] + [admin_image, admin_caption, moving[11]]
    for offset, element in enumerate(sequence):
        body.insert(insert_at + offset, element)

    # Связь и медиа для добавленной схемы администратора.
    rel_root = rels.getroot()
    assert not rel_root.xpath("./pr:Relationship[@Id='rId64']", namespaces=NS)
    assert not (WORD / "media" / "image49.png").exists()
    relation = etree.SubElement(rel_root, qn(PR, "Relationship"))
    relation.set("Id", "rId64")
    relation.set("Type", "http://schemas.openxmlformats.org/officeDocument/2006/relationships/image")
    relation.set("Target", "media/image49.png")
    for source_name, target_name in media_targets.items():
        shutil.copyfile(DIAGRAMS / source_name, WORD / "media" / target_name)

    # Продолжение автонумерации: отдельный abstractNum начинается с 12.
    # Начальное значение в abstractNum одинаково понимают Word и средства просмотра.
    num_root = numbering.getroot()
    num_ids = [int(x) for x in num_root.xpath("./w:num/@w:numId", namespaces=NS)]
    continuation_id = max(num_ids) + 1
    abstract_ids = [int(x) for x in num_root.xpath("./w:abstractNum/@w:abstractNumId", namespaces=NS)]
    continuation_abstract_id = max(abstract_ids) + 1
    source_abstract = num_root.xpath("./w:abstractNum[@w:abstractNumId='29']", namespaces=NS)[0]
    continuation_abstract = deepcopy(source_abstract)
    continuation_abstract.set(qn(W, "abstractNumId"), str(continuation_abstract_id))
    nsid = continuation_abstract.find(qn(W, "nsid"))
    if nsid is not None:
        nsid.set(qn(W, "val"), "7A7A7A41")
    lvl_start = continuation_abstract.find(f"{qn(W, 'lvl')}/{qn(W, 'start')}")
    assert lvl_start is not None
    lvl_start.set(qn(W, "val"), "12")
    first_num = num_root.find(qn(W, "num"))
    assert first_num is not None
    num_root.insert(num_root.index(first_num), continuation_abstract)
    num = etree.Element(qn(W, "num"))
    num.set(qn(W, "numId"), str(continuation_id))
    abstract = etree.SubElement(num, qn(W, "abstractNumId"))
    abstract.set(qn(W, "val"), str(continuation_abstract_id))
    cleanup = num_root.find(qn(W, "numIdMacAtCleanup"))
    if cleanup is None:
        num_root.append(num)
    else:
        num_root.insert(num_root.index(cleanup), num)
    caption_12 = para(doc, "0D687F1A")
    following = caption_12.xpath("following::w:p[w:pPr/w:pStyle[@w:val='a3']]", namespaces=NS)
    set_num(caption_12, continuation_id)
    for caption in following:
        set_num(caption, continuation_id)

    # Word обновит оглавление и перекрёстные поля при открытии документа.
    settings_root = settings.getroot()
    old_update = settings_root.find(qn(W, "updateFields"))
    if old_update is not None:
        settings_root.remove(old_update)
    update = etree.Element(qn(W, "updateFields"))
    update.set(qn(W, "val"), "true")
    footnote_pr = settings_root.find(qn(W, "footnotePr"))
    if footnote_pr is not None:
        settings_root.insert(settings_root.index(footnote_pr), update)
    else:
        settings_root.append(update)

    save(doc, doc_path)
    save(rels, rels_path)
    save(numbering, numbering_path)
    save(settings, settings_path)

    # Самопроверка содержимого и порядка после записи.
    check = parse(doc_path)
    all_text = "\n".join(check.xpath("//w:t/text()", namespaces=NS))
    assert "Общий путь обращения" not in all_text
    assert "общий путь обращения" not in all_text
    assert "рисунках 9–11" not in all_text
    assert "рисунках\xa09–11" not in all_text
    for caption_text in [*captions.values(), text_of(admin_caption)]:
        assert caption_text in all_text, caption_text
    actual_order = []
    for p in check.xpath("//w:body/w:p", namespaces=NS):
        embeds = p.xpath(".//a:blip/@r:embed", namespaces=NS)
        if embeds and embeds[0] in {"rId17", "rId19", "rId20", "rId18", "rId21", "rId64"}:
            actual_order.append(embeds[0])
    assert actual_order == ["rId17", "rId19", "rId20", "rId18", "rId21", "rId64"], actual_order
    for source_name, target_name in media_targets.items():
        source_hash = hashlib.sha256((DIAGRAMS / source_name).read_bytes()).hexdigest()
        target_hash = hashlib.sha256((WORD / "media" / target_name).read_bytes()).hexdigest()
        assert source_hash == target_hash, source_name
    print(f"Готово: 6 схем; продолжение нумерации numId={continuation_id}; обновление полей включено.")


if __name__ == "__main__":
    main()
