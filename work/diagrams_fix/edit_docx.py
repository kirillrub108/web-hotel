import copy
import re
import struct
from pathlib import Path
from lxml import etree

ROOT = Path("C:/Users/Kirill/Desktop/web-hotel")
WORK = ROOT / "work/diagrams_fix/edit/unpacked"
ASSETS = ROOT / "report/assets/diagrams"
W = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
W14 = "http://schemas.microsoft.com/office/word/2010/wordml"
WP = "http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing"
A = "http://schemas.openxmlformats.org/drawingml/2006/main"
R = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
PR = "http://schemas.openxmlformats.org/package/2006/relationships"
NS = {"w": W, "w14": W14, "wp": WP, "a": A, "r": R, "pr": PR}
XML_SPACE = "{http://www.w3.org/XML/1998/namespace}space"

doc_path = WORK / "word/document.xml"
parser = etree.XMLParser(remove_blank_text=False)
tree = etree.parse(str(doc_path), parser)
root = tree.getroot()
body = root.find(f"{{{W}}}body")
changes = []


def para_by_id(para_id):
    found = root.xpath(f"//w:p[@w14:paraId='{para_id}']", namespaces=NS)
    if len(found) != 1:
        raise RuntimeError(f"paragraph {para_id}: found {len(found)}")
    return found[0]


def text_of(el):
    return "".join(el.xpath(".//w:t/text()", namespaces=NS))


def make_run(template, text):
    run = etree.Element(f"{{{W}}}r")
    rpr = template.find(f"{{{W}}}rPr")
    if rpr is not None:
        run.append(copy.deepcopy(rpr))
    t = etree.SubElement(run, f"{{{W}}}t")
    if text.startswith(" ") or text.endswith(" ") or "  " in text:
        t.set(XML_SPACE, "preserve")
    t.text = text
    return run


def set_para_text(para_id, text):
    p = para_by_id(para_id) if isinstance(para_id, str) else para_id
    old = text_of(p)
    ppr = p.find(f"{{{W}}}pPr")
    template_run = p.find(f"{{{W}}}r")
    for child in list(p):
        if child is not ppr:
            p.remove(child)
    p.append(make_run(template_run, text))
    changes.append((para_id if isinstance(para_id, str) else p.get(f"{{{W14}}}paraId"), old, text))
    return p


def new_para_like(template, text):
    p = etree.Element(f"{{{W}}}p", nsmap=template.nsmap)
    for name, value in template.attrib.items():
        if name not in {f"{{{W14}}}paraId", f"{{{W14}}}textId"}:
            p.set(name, value)
    ppr = template.find(f"{{{W}}}pPr")
    if ppr is not None:
        p.append(copy.deepcopy(ppr))
    p.append(make_run(template.find(f"{{{W}}}r"), text))
    return p


def insert_after(template_para_id, texts):
    template = para_by_id(template_para_id)
    parent = template.getparent()
    index = parent.index(template) + 1
    for text in texts:
        p = new_para_like(template, text)
        parent.insert(index, p)
        index += 1
        changes.append(("insert", "", text))


def delete_para(para_id):
    p = para_by_id(para_id)
    old = text_of(p)
    p.getparent().remove(p)
    changes.append(("delete", old, ""))


def png_size(path):
    data = path.read_bytes()[:24]
    return struct.unpack(">II", data[16:24])


def replace_image(order, source_name, max_width=16.5, max_height=21.5):
    paragraphs = root.xpath("//w:p[.//a:blip]", namespaces=NS)
    p = paragraphs[order - 1]
    blip = p.xpath(".//a:blip", namespaces=NS)[0]
    rid = blip.get(f"{{{R}}}embed")
    rels = rels_tree.getroot()
    rel = rels.xpath(f"./pr:Relationship[@Id='{rid}']", namespaces=NS)[0]
    target = rel.get("Target")
    source = ASSETS / source_name
    (WORK / "word" / target).write_bytes(source.read_bytes())
    width_px, height_px = png_size(source)
    width = min(max_width, max_height * width_px / height_px)
    height = width * height_px / width_px
    cx, cy = round(width * 360000), round(height * 360000)
    for extent in p.xpath(".//wp:extent | .//a:xfrm/a:ext", namespaces=NS):
        extent.set("cx", str(cx))
        extent.set("cy", str(cy))
    changes.append((f"image{order}", target, f"{source_name} {width:.2f}x{height:.2f}cm"))


# Сохраняем relationships до замены изображений.
rels_path = WORK / "word/_rels/document.xml.rels"
rels_tree = etree.parse(str(rels_path), parser)

replace_image(1, "01_org_chart.png", max_height=7.5)
replace_image(4, "02_ie_logical.png", max_height=20)
replace_image(5, "03_db_schema.png", max_height=19)
replace_image(6, "04_deployment.png", max_height=10)
replace_image(7, "05_uc_general.png", max_height=17)
replace_image(8, "06_uc_booking.png", max_height=12)
replace_image(10, "08_act_booking.png", max_height=19)
replace_image(11, "09_act_auth.png", max_height=19)
replace_image(12, "10_act_admin.png", max_height=18)

set_para_text("4CD680F7", "Модель организационной структуры гостиницы Kivana по нотации ARIS Org chart (Organizational chart) приведена на рисунке 1. Организационные единицы и должности показаны прямоугольниками со стереотипами «Organizational unit» и «Role», иерархия подчинённости — направленными сверху вниз линиями без пересечений. Модель построена средствами Graphviz [6].")
set_para_text("7D18FC0C", "PlantUML 1.2026.8 и Graphviz 12.2.1 — средства построения диаграмм по текстовому описанию [23], [6]. На PlantUML выполнены диаграммы размещения и деятельности [24], а также логическая модель данных в нотации IE; на Graphviz — модель организационной структуры, диаграммы вариантов использования и физическая схема БД. Исходные тексты диаграмм хранятся вместе с отчётом, а логическая модель и схема БД формируются автоматически по описанию моделей SQLAlchemy.")
set_para_text("733118B8", "Для построения логической модели использован PlantUML [23]: описание модели формируется скриптом по классам моделей SQLAlchemy, поэтому диаграмма соответствует реализованной схеме данных. Первичные ключи отмечены меткой PK, внешние — FK, альтернативные (уникальные) ключи — AK. Обязательные атрибуты отмечены точкой. Связи изображены в нотации «вороньей лапки»: черта обозначает «ровно один», кружок — «ноль», трезубец — «много». Необязательность ссылки показана кружком на родительском конце связи. Модели и схемы данных приведены в приложении Г (листинги Г.1–Г.2).")
set_para_text("17CBF25E", "Схема базы данных, построенная в Graphviz [6] по моделям SQLAlchemy, представлена на рисунке 5. Для каждого поля указан тип, отметка NN означает ограничение NOT NULL, UQ — уникальное ограничение. В отличие от логической IE-модели на рисунке 4, здесь показаны физические имена таблиц и полей PostgreSQL, типы данных и связи только по реально объявленным внешним ключам.")
set_para_text("6D3CA099", "Компонентная архитектура web-приложения в виде диаграммы размещения, созданная в соответствии с языком моделирования UML [24] и выполненная в PlantUML, представлена на рисунке 6. Описание узлов, сред выполнения и артефактов приведено в таблице 5.")
set_para_text("6ABF8D4E", "Основной путь запроса на рисунке 6 пронумерован в направлении от инициатора к вызываемым узлам. При первоначальном открытии страницы браузер обращается по HTTP :3000 к Nuxt, который выполняет SSR. При клиентской навигации и действиях браузер вызывает /api/** на том же адресе. Nitro по routeRules проксирует эти запросы в FastAPI по HTTP :8000; при SSR обращение к тем же относительным маршрутам /api/** также проходит через Nitro по API_BASE=http://backend:8000. FastAPI обращается к PostgreSQL по TCP :5432 через psycopg 3. Прямого обращения браузера к БД нет.")
insert_after("6ABF8D4E", ["Alembic и seed.py показаны отдельными артефактами инициализации: команда backend выполняет alembic upgrade head && python seed.py && uvicorn. Внешний сервис Resend вызывается backend по HTTPS только при настроенной почтовой отправке; при его отсутствии письма выводятся в журнал серверного контейнера."])
set_para_text("5B4BBAEF", "Общая диаграмма вариантов использования и декомпозиция ключевого варианта использования представлены на рисунках 7–8. Обе модели выполнены в Graphviz [6] по нотации UML [24].")
set_para_text("034F55EB", "Права действующих лиц проверяются на двух уровнях. На сервере маршруты защищены зависимостями FastAPI: require_user (нужен вход), require_verified_user (нужна подтверждённая почта, без неё бронирование недоступно) и require_admin (нужна роль admin). На клиенте глобальный middleware auth.global.ts перенаправляет неавторизованного пользователя из разделов /account и /admin на страницу входа, а гостя из раздела /admin — в личный кабинет. Роль хранится в поле role таблицы users и принимает значения guest и admin. Движок правил автоматического решения находится внутри границы системы и не изображён внешним актёром.")
set_para_text("159FCBDA", "На общей диаграмме (рисунок 7) посетитель связан только с общедоступным просмотром и расчётом стоимости. Неавторизованный пользователь наследует эти возможности и самостоятельно инициирует регистрацию, подтверждение электронной почты, вход и восстановление пароля. Зарегистрированный пользователь наследует публичные функции посетителя, профиль, смену пароля и выход. Гость и администратор являются специализациями зарегистрированного пользователя, поэтому администратор не наследует функции гостя. Внутренние компоненты БД, браузер и Nitro актёрами не являются.")
set_para_text("2E5C1582", "Неавторизованный пользователь (рисунок 7):")
set_para_text("48F23584", "Гость, то есть зарегистрированный пользователь с ролью guest (рисунок 7):")
set_para_text("6498D779", "Администратор (рисунок 7):")
set_para_text("038D984B", "Общая диаграмма вариантов использования web-приложения")
insert_after("038D984B", ["Для декомпозиции выбран центральный процесс системы — «Бронирование номера», поскольку он объединяет проверки, расчёт цены, автоматические и ручные решения (рисунок 8). Обязательные проверка и расчёт, создание заявки, журналирование и уведомление связаны «include». Применение промокода, ручная проверка, подтверждение и отклонение показаны «extend» только с условиями. Самостоятельные отмена брони, заказ услуги, смена слота уборки и смена пароля на общей диаграмме связаны непосредственно с актёром, а не через extend."])
for p in body.xpath("./w:p", namespaces=NS):
    if text_of(p).startswith("Для декомпозиции выбран центральный процесс"):
        body_ppr = etree.Element(f"{{{W}}}pPr")
        etree.SubElement(body_ppr, f"{{{W}}}pStyle").set(f"{{{W}}}val", "a5*")
        p.replace(p.find(f"{{{W}}}pPr"), body_ppr)
        break
set_para_text("3DAAFE30", "Декомпозиционная диаграмма варианта использования «Бронирование номера»")

# Удаляем старую третью ДВИ и её relationship/media.
old_image = para_by_id("63E649A2")
old_rid = old_image.xpath(".//a:blip/@r:embed", namespaces=NS)[0]
old_rel = rels_tree.getroot().xpath(f"./pr:Relationship[@Id='{old_rid}']", namespaces=NS)[0]
old_target = old_rel.get("Target")
rels_tree.getroot().remove(old_rel)
media = WORK / "word" / old_target
if media.exists():
    media.unlink()
delete_para("63E649A2")
delete_para("14A3AFA9")

set_para_text("669697C5", "Диаграммы деятельности трёх ключевых вариантов использования, выполненные в PlantUML с разделением на дорожки действующих лиц, представлены на рисунках 9–11. Условные обозначения развилок и действий согласуются с ГОСТ 19.701-90 [4].")
set_para_text("3A49554E", "Бронирование номера (рисунок 9) начинается с выбора дат на карточке номера: стоимость рассчитывается сервером до отправки заявки. Перед созданием заявки сервер проверяет, что пользователь вошёл и подтвердил почту, номер доступен, число гостей не превышает вместимость, даты свободны, а у клиента менее трёх заявок на рассмотрении. Затем движок правил принимает решение: заявку заблокированного клиента отклоняет, заявку с поводом для ручной проверки (пересечение с другой заявкой, длительное проживание, крупная сумма при отсутствии прошлых проживаний, заезд в тот же день или слишком далеко, комментарий гостя) оставляет на рассмотрении, остальные подтверждает. Для VIP-клиента ограничения по длительности, сумме и сроку заезда не применяются. При подтверждении создаются задачи уборки, пересекающиеся заявки отклоняются с кодом dates_taken, переходы фиксируются в booking_events.")
set_para_text("52F9186C", "Регистрация и вход (рисунок 10) показаны как два самостоятельных сценария с отдельными начальными и конечными узлами. При регистрации сервер проверяет стойкость пароля, сохраняет его хэш Argon2id и отправляет письмо со ссылкой подтверждения. Ответ не раскрывает, занят ли адрес электронной почты: владельцу существующей учётной записи приходит отдельное письмо. Подтверждение выполняется кнопкой после перехода по ссылке и проверки одноразового токена. При входе после успешной проверки email и пароля создаётся сессия и устанавливается httpOnly-cookie.")
set_para_text("2E8FB3DA", "Обработка заявки администратором (рисунок 11) может завершиться подтверждением, отклонением или отменой. При подтверждении сервер повторно проверяет занятость дат, создаёт задачи уборки на период проживания и автоматически отклоняет пересекающиеся заявки. При отмене подтверждённой брони удаляются только плановые уборки, а заказы new и accepted переводятся в cancelled. В день выезда и после него отмена администратором недоступна. Каждый переход записывается в журнал событий, гость получает письмо об итоге.")

# Таблица узлов: добавляем сервер развёртывания и синхронизируем состав со схемой.
for table in root.xpath("//w:tbl", namespaces=NS):
    rows = table.xpath("./w:tr", namespaces=NS)
    if rows and text_of(rows[0]).replace(" ", "") == "НазваниеузлаКомпоненты":
        server_row = copy.deepcopy(rows[1])
        rows[0].addnext(server_row)
        rows = table.xpath("./w:tr", namespaces=NS)
        values = [
            ("Устройство пользователя", "«client workstation»; ОС пользователя как среда выполнения; артефакт Web-браузер (HTML/CSS/JavaScript), httpOnly-cookie сессии"),
            ("Сервер развёртывания", "«application server»; среда Docker Compose с контейнерами frontend, backend и db"),
            ("frontend (Node.js 24)", "Среда выполнения Node.js 24; Nuxt 4.5.2 (SSR и Vue 3.5) и Nitro (proxy /api/**), глобальный middleware проверки доступа"),
            ("backend (Python 3.12)", "Среда выполнения Python 3.12; Uvicorn 0.34.0 и FastAPI 0.115.6, роутеры и бизнес-правила; артефакты Alembic и seed.py для инициализации"),
            ("db (PostgreSQL 16)", "Среда выполнения PostgreSQL 16; БД Kivana с btree_gist и артефакт db-data для постоянного хранения данных"),
            ("Внешний сервис Resend", "«external service»; условный вызов HTTPS API отправки писем при настройке"),
        ]
        for row, (name, components) in zip(rows[1:], values):
            cells = row.xpath("./w:tc", namespaces=NS)
            for cell, value in zip(cells, (name, components)):
                paragraphs = cell.xpath("./w:p", namespaces=NS)
                set_para_text(paragraphs[0], value)
                for extra in paragraphs[1:]:
                    cell.remove(extra)
        changes.append(("nodes_table", "5 rows", "6 rows"))
        break
else:
    raise RuntimeError("nodes table not found")

# Только раздел 2.4: старые скриншоты 13–46 становятся 12–45.
in_interface = False
ref_re = re.compile(r"((?:рисунке|рисунках|рисунок)\s+)(\d+)(?:\s*[–-]\s*(\d+))?")
for p in body.xpath("./w:p", namespaces=NS):
    text = text_of(p)
    if text.startswith("2.4 Описание разработанного интерфейса"):
        in_interface = True
        continue
    if text == "Заключение":
        in_interface = False
    if not in_interface or not text:
        continue
    def repl(match):
        start = int(match.group(2))
        end = int(match.group(3)) if match.group(3) else None
        if not 13 <= start <= 46 or (end is not None and not 13 <= end <= 46):
            return match.group(0)
        result = match.group(1) + str(start - 1)
        if end is not None:
            result += "–" + str(end - 1)
        return result
    updated = ref_re.sub(repl, text)
    if updated != text:
        set_para_text(p, updated)

# Записываем каждую часть отдельно после завершения её пакета правок.
tree.write(str(doc_path), encoding="UTF-8", xml_declaration=True, standalone="yes")
rels_tree.write(str(rels_path), encoding="UTF-8", xml_declaration=True, standalone="yes")
log = WORK.parent / "changes.log"
with log.open("w", encoding="utf-8") as f:
    for kind, old, new in changes:
        f.write(f"{kind}\n- {old}\n+ {new}\n\n")
print(f"changes={len(changes)} log={log}")
