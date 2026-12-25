import copy
import hashlib
import struct
from pathlib import Path

from docx import Document
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.text.paragraph import Paragraph

ROOT = Path("C:/Users/Kirill/Desktop/web-hotel")
WORK = ROOT / "work/diagrams_fix/simplification"
SOURCE = ROOT / "report/Курсовая_работа_Рубец_СТО_САФУ.docx"
OUTPUT = WORK / "edited.docx"
ASSETS = ROOT / "report/assets/diagrams"

doc = Document(SOURCE)
changes = []


def set_text(paragraph, text):
    old = paragraph.text
    paragraph.clear()
    paragraph.add_run(text)
    changes.append((old, text))


def replace_prefix(prefix, text):
    found = [p for p in doc.paragraphs if p.text.startswith(prefix) and p.style.name != "Рисунок"]
    assert len(found) == 1, (prefix, len(found))
    set_text(found[0], text)


def insert_after(paragraph, text, template):
    new_p = OxmlElement("w:p")
    if template._p.pPr is not None:
        new_p.append(copy.deepcopy(template._p.pPr))
    new_r = OxmlElement("w:r")
    new_t = OxmlElement("w:t")
    new_t.text = text
    new_r.append(new_t)
    new_p.append(new_r)
    paragraph._p.addnext(new_p)
    changes.append(("", text))
    return Paragraph(new_p, paragraph._parent)


replace_prefix(
    "Модель организационной структуры",
    "Модель организационной структуры гостиницы Kivana по нотации ARIS Org chart (Organizational chart) "
    "приведена на рисунке 1. Организационные единицы и должности показаны прямоугольниками со стереотипами "
    "«Organizational unit» и «Role», иерархия подчинённости — линиями сверху вниз без пересечений. "
    "Модель построена средствами Graphviz [6].",
)
replace_prefix(
    "PlantUML 1.",
    "PlantUML 1.2026.8 и Graphviz 12.2.1 — средства построения диаграмм по текстовому описанию [23], [6]. "
    "На PlantUML выполнены диаграммы размещения, деятельности и декомпозиция варианта использования [24], "
    "а также логическая модель данных в нотации IE; на Graphviz — модель организационной структуры, общая "
    "диаграмма вариантов использования и физическая схема БД. Исходные тексты диаграмм хранятся вместе с "
    "отчётом, а логическая модель и схема БД формируются автоматически по описанию моделей SQLAlchemy.",
)

caption = next(p for p in doc.paragraphs if p.text == "Диаграмма размещения компонентов web-приложения")
insert_after(
    caption,
    "Для контейнеров указаны пользовательские окружения базовых образов: frontend и db используют Alpine "
    "Linux, backend — Debian GNU/Linux (slim). Все контейнеры используют общее ядро Linux среды WSL 2 на "
    "текущем Docker-хосте с Windows; отдельных ядер ОС у контейнеров нет.",
    next(p for p in doc.paragraphs if p.text.startswith("Основной путь запроса")),
)
replace_prefix(
    "Общая диаграмма вариантов использования",
    "Общая диаграмма вариантов использования и декомпозиция ключевого варианта использования представлены "
    "на рисунках 7–8. Общая модель выполнена в Graphviz [6], декомпозиционная — в PlantUML [23] по нотации "
    "UML [24].",
)
replace_prefix(
    "На общей диаграмме",
    "На общей диаграмме (рисунок 7) функции сгруппированы в три колонки: действия гостя, общие действия и "
    "администрирование. Посетитель инициирует просмотр публичных сведений, регистрацию, подтверждение "
    "электронной почты, вход и восстановление доступа. Зарегистрированный пользователь объединяет просмотр "
    "публичных сведений, профиль, смену пароля и выход. Гость и администратор — его специализации, поэтому "
    "наследуют только эти общие функции и не наследуют функции друг друга. Укрупнённые варианты использования "
    "детализированы перечнями ниже, а внутренние компоненты БД, браузер и Nitro не изображены внешними актёрами.",
)
replace_prefix(
    "Неавторизованный пользователь",
    "Посетитель, то есть неавторизованный пользователь (рисунок 7):",
)
replace_prefix(
    "Для декомпозиции",
    "Для декомпозиции выбран центральный процесс системы — «Бронирование номера», поскольку он объединяет "
    "проверки, расчёт цены и автоматический выбор статуса (рисунок 8). Обязательные проверка параметров, "
    "расчёт и снимок цены, создание заявки, запись событий и уведомление связаны «include». Применение "
    "промокода и действия после подтверждения показаны «extend» с явными условиями. Ручная обработка заявки "
    "pending остаётся самостоятельным вариантом использования администратора на рисунке 7 и подробно "
    "рассматривается на рисунке 11, поэтому не смешивается со сценарием гостя.",
)

node_rows = {
    "Сервер развёртывания": (
        "Сервер развёртывания",
        "«application server»; Windows + Docker Desktop (WSL 2) и Docker Compose с контейнерами frontend, backend и db",
    ),
    "frontend": (
        "frontend (Alpine Linux, Node.js 24)",
        "Пользовательское окружение Alpine Linux; Node.js 24; Nuxt 4.5.2 (SSR и Vue 3.5) и Nitro (proxy /api/**)",
    ),
    "backend": (
        "backend (Debian GNU/Linux slim, Python 3.12)",
        "Пользовательское окружение Debian GNU/Linux (slim); Python 3.12; Uvicorn 0.34.0 и FastAPI 0.115.6; Alembic и seed.py",
    ),
    "db": (
        "db (Alpine Linux, PostgreSQL 16)",
        "Пользовательское окружение Alpine Linux; PostgreSQL 16; БД Kivana с btree_gist и том db-data",
    ),
}
for table in doc.tables:
    if table.cell(0, 0).text == "Название узла" and table.cell(0, 1).text == "Компоненты":
        for row in table.rows[1:]:
            row_name = row.cells[0].text
            key = "Сервер развёртывания" if row_name.startswith("Сервер развёртывания") else row_name.split(" ", 1)[0]
            if key in node_rows:
                name, components = node_rows[key]
                set_text(row.cells[0].paragraphs[0], name)
                set_text(row.cells[1].paragraphs[0], components)
        break
else:
    raise AssertionError("nodes table not found")

sizes = {6: 10, 7: 12, 8: 10}
sources = {6: "04_deployment.png", 7: "05_uc_general.png", 8: "06_uc_booking.png"}
drawings = [p for p in doc.paragraphs if p._p.xpath(".//a:blip")]
assert len(drawings) == 45
for order, filename in sources.items():
    paragraph = drawings[order - 1]
    data = (ASSETS / filename).read_bytes()
    width_px, height_px = struct.unpack(">II", data[16:24])
    width = min(16.0, sizes[order] * width_px / height_px)
    height = width * height_px / width_px
    cx, cy = round(width * 360000), round(height * 360000)
    for extent in paragraph._p.xpath(".//wp:extent | .//a:xfrm/a:ext"):
        extent.set("cx", str(cx))
        extent.set("cy", str(cy))
    blip = paragraph._p.xpath(".//a:blip")[0]
    image_part = doc.part.rels[blip.get(qn("r:embed"))].target_part
    image_part._blob = data

doc.save(OUTPUT)
check = Document(OUTPUT)
check_drawings = [p for p in check.paragraphs if p._p.xpath(".//a:blip")]
for order, filename in sources.items():
    blip = check_drawings[order - 1]._p.xpath(".//a:blip")[0]
    blob = check.part.rels[blip.get(qn("r:embed"))].target_part.blob
    assert hashlib.sha256(blob).digest() == hashlib.sha256((ASSETS / filename).read_bytes()).digest()
print(f"changes={len(changes)} output={OUTPUT}")
