import ctypes
import json
from pathlib import Path

import win32com.client
from PIL import Image

from speech_content import SLIDES

ROOT = Path(__file__).resolve().parents[2]
WORK = ROOT / "work/presentation"
ASSETS = WORK / "assets"
MEDIA = WORK / "media"
REPORT = ROOT / "report/assets"
OUTPUT = ROOT / "docs/defense/Презентация_Kivana_Рубец.pptx"
DURATIONS = json.loads((MEDIA / "durations.json").read_text(encoding="utf-8"))

W, H = 960, 540
DARK = 0x303B18
GREEN = 0x475A23
ACCENT = 0x5B7D3E
MINT = 0xEBF1E8
PALE = 0xEFF4F6
WHITE = 0xFFFFFF
INK = 0x25291E
GRAY = 0x61655B
LINE = 0xCFD7CA
GOLD = 0x35658A
RED = 0x424B8A
FONT = "Manrope"
MONO = "Consolas"

presentation = None
manifest = []


def rgb(hex_value):
    value = hex_value.lstrip("#")
    return int(value[4:6] + value[2:4] + value[0:2], 16)


def register_fonts():
    user32 = ctypes.windll.gdi32
    for path in (ROOT / "frontend/public/fonts").glob("manrope-*.ttf"):
        user32.AddFontResourceW(str(path))


def data(number):
    return SLIDES[number - 1]


def set_text(shape, text, size=16, color=INK, bold=False, align=1, font=FONT, margins=10, valign=1):
    frame = shape.TextFrame
    frame.MarginLeft = margins
    frame.MarginRight = margins
    frame.MarginTop = margins
    frame.MarginBottom = margins
    try:
        frame.WordWrap = -1
    except Exception:
        pass
    frame.VerticalAnchor = valign
    try:
        frame.AutoSize = 0
    except Exception:
        pass
    text_range = frame.TextRange
    text_range.Text = text
    text_range.Font.Name = font
    text_range.Font.Size = size
    text_range.Font.Bold = -1 if bold else 0
    text_range.Font.Color.RGB = color
    text_range.ParagraphFormat.Alignment = align
    text_range.ParagraphFormat.SpaceAfter = 3
    return shape


def fit_text(shape, min_size=7):
    for _ in range(20):
        frame = shape.TextFrame2
        available_height = shape.Height - frame.MarginTop - frame.MarginBottom
        available_width = shape.Width - frame.MarginLeft - frame.MarginRight
        if frame.TextRange.BoundHeight <= available_height and frame.TextRange.BoundWidth <= available_width:
            return
        text_range = shape.TextFrame.TextRange
        for index in range(1, text_range.Paragraphs().Count + 1):
            paragraph = text_range.Paragraphs(index, 1)
            paragraph.Font.Size = max(min_size, paragraph.Font.Size * 0.92)
    frame = shape.TextFrame2
    available_height = shape.Height - frame.MarginTop - frame.MarginBottom
    available_width = shape.Width - frame.MarginLeft - frame.MarginRight
    raise ValueError(
        f"Текст не помещается: {shape.Name}; "
        f"bound={frame.TextRange.BoundWidth:.1f}x{frame.TextRange.BoundHeight:.1f}, "
        f"available={available_width:.1f}x{available_height:.1f}"
    )


def text(slide, value, x, y, w, h, size=16, color=INK, bold=False, align=1, font=FONT, margins=0, valign=1):
    shape = slide.Shapes.AddTextbox(1, x, y, w, h)
    set_text(shape, value, size, color, bold, align, font, margins, valign)
    shape.Width = w
    shape.Height = h
    fit_text(shape)
    return shape


def rect(slide, x, y, w, h, fill=WHITE, line=LINE, radius=True):
    shape = slide.Shapes.AddShape(5 if radius else 1, x, y, w, h)
    shape.Fill.ForeColor.RGB = fill
    shape.Fill.Solid()
    if line is None:
        shape.Line.Visible = 0
    else:
        shape.Line.Visible = -1
        shape.Line.ForeColor.RGB = line
        shape.Line.Weight = 0.8
    return shape


def card(slide, title, body, x, y, w, h, *, fill=WHITE, title_color=GREEN, body_color=INK, size=15, title_size=17, font=FONT, align=1):
    shape = rect(slide, x, y, w, h, fill)
    value = f"{title}\n{body}" if body else title
    set_text(shape, value, size=size, color=body_color, align=align, font=font, margins=14, valign=1)
    first = shape.TextFrame.TextRange.Paragraphs(1, 1)
    first.Font.Size = title_size
    first.Font.Bold = -1
    first.Font.Color.RGB = title_color
    first.ParagraphFormat.SpaceAfter = 8
    fit_text(shape, min_size=8)
    return shape


def metric(slide, value, label, x, y, w, h, fill=MINT):
    shape = rect(slide, x, y, w, h, fill, None)
    set_text(shape, f"{value}\n{label}", size=10, color=GRAY, align=2, margins=8, valign=3)
    first = shape.TextFrame.TextRange.Paragraphs(1, 1)
    first.Font.Size = 24
    first.Font.Bold = -1
    first.Font.Color.RGB = GREEN
    fit_text(shape, min_size=8)
    return shape


def picture(slide, path, x, y, w, h):
    path = Path(path)
    with Image.open(path) as image:
        iw, ih = image.size
    scale = min(w / iw, h / ih)
    pw, ph = iw * scale, ih * scale
    pic = slide.Shapes.AddPicture(str(path), 0, -1, x + (w - pw) / 2, y + (h - ph) / 2, pw, ph)
    return pic


def picture_card(slide, path, x, y, w, h, padding=8):
    background = rect(slide, x, y, w, h, WHITE)
    pic = picture(slide, path, x + padding, y + padding, w - 2 * padding, h - 2 * padding)
    return [background, pic]


def table(slide, rows, x, y, w, h, widths=None, font_size=12):
    shape = slide.Shapes.AddTable(len(rows), len(rows[0]), x, y, w, h)
    tab = shape.Table
    if widths:
        for index, width in enumerate(widths, 1):
            tab.Columns(index).Width = width
    for r, row in enumerate(rows, 1):
        for c, value in enumerate(row, 1):
            cell = tab.Cell(r, c)
            cell.Shape.Fill.ForeColor.RGB = GREEN if r == 1 else (WHITE if r % 2 else MINT)
            set_text(cell.Shape, str(value), size=font_size, color=WHITE if r == 1 else INK, bold=r == 1 or c == 1, align=1 if c == 1 else 2, margins=7, valign=3)
            fit_text(cell.Shape, min_size=8)
    return shape


def new_slide(number, *, dark=False):
    slide = presentation.Slides.Add(presentation.Slides.Count + 1, 12)
    slide.FollowMasterBackground = 0
    slide.Background.Fill.Solid()
    slide.Background.Fill.ForeColor.RGB = DARK if dark else PALE
    item = data(number)
    if number not in (1, 20, 21):
        text(slide, item["section"].upper(), 44, 18, 760, 18, size=8.5, color=ACCENT, bold=True)
        text(slide, item["title"], 44, 39, 870, 40, size=25, color=WHITE if dark else DARK, bold=True)
        rect(slide, 44, 82, 872, 2, ACCENT, None, False)
        text(slide, f"{number:02d} / {len(SLIDES):02d}", 854, 514, 62, 14, size=8, color=GRAY, align=3)
        text(slide, f"Источник: {item['source']}", 44, 510, 790, 22, size=6.5, color=GRAY)
    transition = slide.SlideShowTransition
    transition.EntryEffect = 3849
    transition.Duration = 0.45
    transition.AdvanceOnClick = -1
    transition.AdvanceOnTime = 0
    manifest.append({"slide": number, "effects": [], "transition": "FadeSmoothly"})
    return slide


def reveal(slide, number, key, shapes, effect=10):
    shapes = shapes if isinstance(shapes, list) else [shapes]
    names = []
    for index, target in enumerate(shapes, 1):
        target.Name = f"s{number:02d}_{key}_{index}"
        trigger = 1 if index == 1 else 2
        animation = slide.TimeLine.MainSequence.AddEffect(target, effect, 0, trigger)
        animation.Timing.Duration = 0.4
        names.append(target.Name)
    manifest[-1]["effects"].append({"shapes": names, "effect": effect, "trigger": "OnPageClick"})


def notes(slide, number):
    item = data(number)
    lines = [f"Слайд {number}. {item['title']}"]
    for step in item["steps"]:
        lines.append(f"КЛИК — {step['action']}")
        if step["say"]:
            lines.append(step["say"])
    lines.append(f"Источник: {item['source']}")
    slide.NotesPage.Shapes.Placeholders(2).TextFrame.TextRange.Text = "\n".join(lines)


def slide01():
    n = 1
    slide = new_slide(n, dark=True)
    text(slide, "KIVANA · ГОСТИНИЦА · ЯРОСЛАВЛЬ", 52, 42, 500, 24, size=12, color=rgb("B9D8C3"), bold=True)
    title = text(slide, "Разработка\nweb-приложения\nгостиницы", 52, 112, 510, 190, size=34, color=WHITE, bold=True)
    subtitle = text(slide, "Курсовая работа · 10–12 минут\nРеальный сайт · модель данных · видеодемонстрации", 54, 322, 480, 70, size=16, color=rgb("D8E6DC"))
    author = card(slide, "Рубец Кирилл Сергеевич", "Группа 521428\nРуководитель: Водовозова Юлия Александровна\nСАФУ · Северодвинск · 2027", 52, 408, 510, 100, fill=rgb("294E40"), title_color=rgb("C7E3CF"), body_color=WHITE, size=11, title_size=14)
    images = picture_card(slide, ASSETS / "01_home_guest.png", 600, 110, 315, 330, padding=10)
    label = text(slide, "Kivana — бронирование, кабинет гостя и админка", 610, 455, 295, 42, size=11, color=rgb("D8E6DC"), align=2)
    reveal(slide, n, "title", [title, subtitle] + images + [label])
    reveal(slide, n, "author", author)
    notes(slide, n)


def slide02():
    n = 2
    slide = new_slide(n)
    tasks = [
        card(slide, "01 · Предметная область", "Исследовать гостиницу, роли и бизнес-процессы", 48, 106, 270, 168, size=13, title_size=16),
        card(slide, "02 · Инструменты", "Выбрать backend, frontend, БД и средства моделирования", 345, 106, 270, 168, size=13, title_size=16),
        card(slide, "03 · Аналоги", "Сравнить AZIMUT Hotels и Cosmos, определить полезные решения", 642, 106, 270, 168, size=13, title_size=16),
        card(slide, "04 · Проектирование", "Спецификация, модель данных, UML и архитектура приложения", 48, 302, 415, 176, size=13, title_size=16),
        card(slide, "05 · Реализация", "Разработать и проверить интерфейс web-приложения", 497, 302, 415, 176, fill=MINT, size=13, title_size=16),
    ]
    reveal(slide, n, "tasks", tasks)
    notes(slide, n)


def slide03():
    n = 3
    slide = new_slide(n)
    org = picture_card(slide, REPORT / "diagrams/01_org_chart.png", 48, 100, 864, 254)
    roles = [
        card(slide, "Посетитель", "Каталоги · регистрация\nвход · восстановление", 48, 382, 270, 100, size=12, title_size=15),
        card(slide, "Гость", "Брони · услуги · акции\nвремя уборки · профиль", 345, 382, 270, 100, size=12, title_size=15),
        card(slide, "Администратор", "Заявки · CRM · контент\nзаказы · график уборки", 642, 382, 270, 100, size=12, title_size=15),
    ]
    reveal(slide, n, "org", org)
    reveal(slide, n, "roles", roles)
    notes(slide, n)


def slide04():
    n = 4
    slide = new_slide(n)
    rows = [
        ["Категория", "Гостей", "м²", "Комнат", "₽ / ночь"],
        ["Эконом", "1", "14", "1", "2 900"],
        ["Стандарт", "2", "22", "1", "4 500"],
        ["Студия", "2", "28", "1", "5 600"],
        ["Семейный", "4", "34", "2", "6 800"],
        ["Люкс", "2", "42", "2", "9 900"],
        ["Апартаменты", "5", "60", "3", "12 500"],
    ]
    rooms_table = table(slide, rows, 48, 105, 510, 270, widths=[185, 75, 60, 85, 105], font_size=11)
    typed = card(slide, "room_count · integer NOT NULL", "Миграция 0006: 1 / 1 / 1 / 2 / 2 / 3\nCHECK (room_count >= 1) · API: 1–20\nФильтр каталога работает по этому полю", 590, 105, 322, 142, size=12, title_size=14, font=MONO)
    reveal(slide, n, "rooms", [rooms_table, typed])
    category = card(slide, "Категория = строка rooms (name + slug)", "Отдельную таблицу категорий и дублирующее поле category не создаём.\nseed.py: только новые slug · POST /api/admin/rooms: новая категория\nPATCH: цена, room_count, описание, доступность (+ image) · POST …/images: фото", 48, 400, 864, 96, size=10.5, title_size=12)
    reveal(slide, n, "category", category)
    notes(slide, n)


def slide05():
    n = 5
    slide = new_slide(n)
    columns = [
        ("AZIMUT Hotels", REPORT / "screens/analog_1.png", "Сеть отелей\nПоиск · акции · лояльность"),
        ("Cosmos", REPORT / "screens/analog_2.png", "Сеть отелей\nПромокод · личный кабинет"),
        ("Kivana", ASSETS / "01_home_guest.png", "Одна гостиница\nБез выбора города и отеля"),
    ]
    analog_shapes = []
    for index, (name, path, caption) in enumerate(columns):
        x = 48 + index * 296
        analog_shapes.extend(picture_card(slide, path, x, 104, 272, 158))
        analog_shapes.append(card(slide, name, caption, x, 274, 272, 90, size=11.5, title_size=14))
    difference = card(slide, "Что добавлено в Kivana", "Автоматическое решение по заявке · история статусов\nЗаказ еды и услуг к брони · выбор времени уборки · персональные акции", 48, 392, 864, 88, fill=MINT, size=14, title_size=15)
    reveal(slide, n, "analogs", analog_shapes)
    reveal(slide, n, "difference", difference)
    notes(slide, n)


def slide06():
    n = 6
    slide = new_slide(n)
    deployment = picture_card(slide, REPORT / "diagrams/04_deployment.png", 48, 94, 864, 372)
    stack = text(slide, "Python 3.12 · FastAPI · SQLAlchemy 2.0 · Nuxt 4.5.2 · Vue 3.5 · TypeScript 5.9\nPostgreSQL 16 · 6 миграций · 3 контейнера Docker Compose · идемпотентный seed", 52, 474, 856, 30, size=10.5, color=GREEN, align=2)
    reveal(slide, n, "deployment", deployment)
    reveal(slide, n, "stack", stack)
    notes(slide, n)


def slide07():
    n = 7
    slide = new_slide(n)
    full_ie = picture_card(slide, WORK / "diagrams/02_ie_full.png", 48, 90, 864, 400, padding=2)
    keys = text(slide, "11 сущностей · все атрибуты · 13 связей с именами FK · линии не пересекаются", 52, 494, 852, 14, size=9, color=GRAY)
    reveal(slide, n, "ie", full_ie)
    reveal(slide, n, "keys", keys)
    notes(slide, n)


def slide08():
    n = 8
    slide = new_slide(n)
    formula = card(slide, "calculate_price · единая функция", "nights = (check_out - check_in).days\nsubtotal = nights * price_per_night\ndiscount = promo_discount(...)\ntotal = subtotal - discount", 48, 104, 500, 174, size=14, title_size=14, font=MONO)
    example = card(slide, "Пример: «Стандарт», 2 ночи", "2 × 4 500 ₽ − 0 ₽ = 9 000 ₽\nКотировка /quote и submit_booking используют одну calculate_price", 48, 302, 500, 100, fill=MINT, size=14, title_size=15)
    snapshot = card(slide, "Снимок в bookings", "nights · price_per_night\ndiscount · total_price\n\nИзменение rooms.price_per_night\nне пересчитывает старую бронь", 580, 104, 332, 202, size=15, title_size=16, font=MONO)
    no_season = card(slide, "Граница текущей модели", "Один базовый тариф на все ночи брони.\nСезонного календаря посуточных цен нет.\nСкидка и итог также сохранены снимком — test_booking_keeps_discount_snapshot", 580, 330, 332, 150, size=11.5, title_size=14)
    reveal(slide, n, "formula", [formula, example])
    reveal(slide, n, "snapshot", [snapshot, no_season])
    notes(slide, n)


def slide09():
    n = 9
    slide = new_slide(n)
    full_schema = picture_card(slide, WORK / "diagrams/03_db_full.png", 48, 90, 864, 400, padding=2)
    integrity = text(slide, "bookings_no_overlap: EXCLUDE по room_id и daterange только для confirmed · [check_in, check_out)\n11 таблиц · 13 связей с именами FK · линии не пересекаются", 52, 489, 852, 20, size=8.5, color=GRAY)
    reveal(slide, n, "exclude", full_schema)
    reveal(slide, n, "dates", integrity)
    notes(slide, n)


def slide10():
    n = 10
    slide = new_slide(n)
    groups = [
        card(slide, "Автоподтверждение · 1", "auto_ok\nДаты свободны — решение системы", 48, 104, 270, 116, size=11.5, title_size=14, font=MONO),
        card(slide, "Ручной разбор · 6", "pending_conflict · long_stay\nhigh_total · same_day\nfar_future · has_comment", 345, 104, 270, 116, size=11.5, title_size=14, font=MONO),
        card(slide, "Отказ / снятие · 3", "client_blocked\nexpired · dates_taken", 642, 104, 270, 116, size=11.5, title_size=14, font=MONO),
    ]
    storage = card(slide, "Где хранится", "bookings.reason_codes + reason_text\n→ последнее решение\nbooking_events.reason_codes + reason_text\n→ каждый переход, журнал не редактируется", 48, 250, 415, 162, size=12, title_size=15, font=MONO)
    visibility = card(slide, "Кто что видит", "Гость: только reasons — готовые русские фразы\nАдмин: reasons + reason_codes\nclient_blocked гостю показан нейтральным текстом\nРучное решение: коды очищаются, текст админа сохраняется", 490, 250, 422, 162, size=11.5, title_size=15)
    note = text(slide, "При отказе и отмене администратором reason_text обязателен (минимум 3 символа).", 54, 442, 850, 32, size=11, color=GRAY)
    reveal(slide, n, "groups", groups)
    reveal(slide, n, "visibility", [storage, visibility, note])
    notes(slide, n)


def slide11():
    n = 11
    slide = new_slide(n)
    enums = card(slide, "StrEnum → String(10) + CHECK", "HousekeepingKind: daily, checkout\nHousekeepingSlot: morning, day, evening, dnd\nHousekeepingStatus: planned, done, skipped\n\nPydantic и API отклоняют неизвестное значение.\nPostgreSQL CHECK защищает даже прямой SQL.", 48, 104, 390, 210, size=12, title_size=14, font=MONO)
    ie_source = card(slide, "Исходник IE · строки 132–142, 170–171", "Код брони <<FK>> · Код номера <<FK>>\nВид уборки · Время уборки · Статус\nАтрибуты kind / slot / status — без <<FK>>\n\nbookings ||--o{ housekeeping_tasks\nrooms ||--o{ housekeeping_tasks}", 48, 334, 390, 150, fill=MINT, size=10, title_size=12, font=MONO)
    proof_text = "AST-ПРОВЕРКА ИСХОДНИКОВ\n15 StrEnum · 14 CHECK IN · 6 миграций\n11 таблиц в upgrade · 11 сущностей IE\nbookings_status_check:\n  pending, confirmed, declined, cancelled\nSELF-CHECK OK"
    proof = card(slide, "Реальный вывод model_check.txt", proof_text, 466, 104, 446, 190, fill=rgb("23382F"), title_color=rgb("B9D8C3"), body_color=WHITE, size=12, title_size=13, font=MONO)
    live = card(slide, "Живая PostgreSQL · psql", "Таблицы: hotels, rooms, users, bookings, booking_events, promos,\nservices, service_orders, housekeeping_tasks, sessions, email_tokens\n+ alembic_version. Таблиц housekeeping_kinds / booking_statuses нет.", 466, 314, 446, 150, fill=MINT, size=10.5, title_size=13, font=MONO)
    reveal(slide, n, "enums", [enums, ie_source])
    reveal(slide, n, "proof", [proof, live])
    notes(slide, n)


def slide12():
    n = 12
    slide = new_slide(n)
    why = [
        card(slide, "1 · Значения управляют кодом", "daily / checkout — разные даты и правила\ndnd — отдельный блок доски\nBookingStatus — матрица переходов\nINSERT в справочник не заменит релиз", 48, 108, 270, 196, size=12, title_size=14),
        card(slide, "2 · Целостность уже есть", "StrEnum + Pydantic\nCHECK в PostgreSQL\nTypeScript union + подписи\nНет лишних FK и JOIN", 345, 108, 270, 196, size=12, title_size=14),
        card(slide, "3 · CHECK проще менять", "PG ENUM: пересоздание типа\nString + CHECK: обычная миграция\n0003: new → pending,\nдобавлен declined", 642, 108, 270, 196, size=12, title_size=14),
    ]
    contrast = card(slide, "Когда таблица-справочник нужна: services", "У услуги собственные редактируемые поля: title, description, price, is_active, sort_order.\nservice_orders.service_id → services.id · ON DELETE RESTRICT.\nКатегория и единица цены услуги — снова StrEnum + CHECK, а не отдельные таблицы.", 48, 336, 864, 142, fill=MINT, size=12.5, title_size=15)
    reveal(slide, n, "why", why)
    reveal(slide, n, "contrast", contrast)
    notes(slide, n)


def slide13():
    n = 13
    slide = new_slide(n)
    full_ie = picture_card(slide, WORK / "diagrams/02_ie_full.png", 48, 96, 616, 310, padding=2)
    links = text(slide, "rooms ||--o{ housekeeping_tasks → какой номер убираем (room_id)\nbookings ||--o{ housekeeping_tasks → план проживания (booking_id)", 48, 414, 600, 60, size=11.5, color=GREEN, font=MONO)
    current = card(slide, "В коде сейчас", "Прямой FK room_id уже есть.\nНомер по смыслу убирается и без брони.\nНо booking_id NOT NULL: задачи создаются\nтолько при переходе в confirmed.", 680, 96, 232, 144, size=11, title_size=14)
    development = card(slide, "Предложение по развитию", "booking_id → NULL для ручной уборки\nСоздание задачи по room_id и дате\nУчёт внеброневых задач на доске\nОтдельный UNIQUE для записей с NULL", 680, 258, 232, 216, fill=rgb("F3EBDD"), title_color=GOLD, size=11, title_size=14)
    reveal(slide, n, "housekeeping", full_ie + [links])
    reveal(slide, n, "development", [current, development])
    notes(slide, n)


def slide14():
    n = 14
    slide = new_slide(n)
    usecase = picture_card(slide, REPORT / "diagrams/08b_booking_guest.png", 48, 96, 490, 390)
    relations = card(slide, "<<include>> и <<extend>>", "include — обязательные шаги:\nвыбор · доступность · расчёт · решение\n\nextend — если промокод указан:\nприменение промокода → расчёт", 562, 104, 350, 154, size=11.5, title_size=14, font=MONO)
    lifecycle = card(slide, "booking_lifecycle.change_status", "pending → confirmed / declined / cancelled\n\nЕдиная точка переходов:\nсобытие + письмо + уборки + заказы", 562, 282, 350, 180, fill=MINT, size=11.5, title_size=13, font=MONO)
    reveal(slide, n, "usecase", usecase)
    reveal(slide, n, "relations", [relations, lifecycle])
    notes(slide, n)


def slide15():
    n = 15
    slide = new_slide(n)
    activity = picture_card(slide, REPORT / "diagrams/08_act_booking.png", 278, 94, 404, 396)
    lanes = card(slide, "Дорожки процесса", "Гость:\nдаты · гости · контакты\nпромокод · заявка · статус\n\nWeb-приложение:\nрасчёт · проверки · решение", 48, 104, 204, 160, size=11.5, title_size=14)
    outcomes = card(slide, "Три результата решения", "declined — отказ\npending — ручная проверка\nconfirmed — подтверждение\n\nПри confirmed создаются\nзадачи уборки.", 48, 288, 204, 186, fill=MINT, size=11.5, title_size=13)
    lifecycle = card(slide, "Единый change_status", "booking_lifecycle\n\nКаждый переход:\nсобытие · письмо\nуборки · заказы\n\nСхема показана\nполностью.", 708, 164, 204, 228, size=11.5, title_size=13, font=MONO)
    reveal(slide, n, "activity", activity)
    reveal(slide, n, "decisions", [lanes, outcomes, lifecycle])
    notes(slide, n)


def video_slide(n, key, video_name, caption):
    slide = new_slide(n)
    media_path = MEDIA / video_name
    media = slide.Shapes.AddMediaObject2(str(media_path), 0, -1, 0, 0, 960, 540)
    media.Name = f"s{n:02d}_{key}_media"
    media.AnimationSettings.PlaySettings.PlayOnEntry = 0
    poster = slide.Shapes.AddPicture(str(MEDIA / f"{media_path.stem}_preview.jpg"), 0, -1, 0, 0, 960, 540)
    poster.Name = f"s{n:02d}_{key}_poster"
    intro = text(slide, f"{caption} · {DURATIONS[video_name]:.1f} с", 120, 498, 720, 14, size=9.5, color=WHITE, align=2)
    reveal(slide, n, f"{key}_intro", intro)
    play = slide.TimeLine.MainSequence.AddEffect(media, 83, 0, 1)
    play.Timing.Duration = 0.4
    hide = slide.TimeLine.MainSequence.AddEffect(poster, 10, 0, 2)
    hide.Timing.Duration = 0.2
    hide.Exit = -1
    manifest[-1]["effects"].append({"shapes": [media.Name, poster.Name], "effect": "play+exit", "trigger": "OnPageClick"})
    notes(slide, n)


def slide16():
    video_slide(16, "booking", "booking.mp4", "Семейный · 3 ночи · KIVANA-10")


def slide17():
    video_slide(17, "admin", "admin_booking.mp4", "Заявка с комментарием → подтверждение администратором")


def slide18():
    video_slide(18, "service", "services_housekeeping.mp4", "Сырники × 2 · «Не беспокоить» · заказ и доска уборок")


def slide19():
    n = 19
    slide = new_slide(n)
    guest = picture_card(slide, MEDIA / "booking_preview.jpg", 48, 104, 415, 210)
    admin = picture_card(slide, MEDIA / "admin_booking_preview.jpg", 497, 104, 415, 210)
    security = card(slide, "Доступ и интерфейс", "httpOnly-cookie · Argon2id · подтверждение email\nrequire_user / require_verified_user / require_admin\nЧужие объекты кабинета: 404 · Manrope и фото — локально", 48, 342, 415, 150, size=11, title_size=14)
    tests = card(slide, "Автоматические проверки", "pytest: 371 passed · правила, статусы, снимки цен, права, фото\nnode:test: склонение счётчика каталога · production build — успешно\nРабочий сайт проверен на реальных сценариях", 497, 342, 415, 150, fill=MINT, size=11, title_size=14)
    reveal(slide, n, "interface", guest + admin + [security])
    reveal(slide, n, "tests", tests)
    notes(slide, n)


def slide20():
    n = 20
    slide = new_slide(n, dark=True)
    text(slide, "ЗАКЛЮЧЕНИЕ", 52, 38, 400, 22, size=11, color=rgb("B9D8C3"), bold=True)
    results = card(slide, "Итоги курсовой работы", "Предметная область, аналоги и инструменты исследованы\n11 сущностей · 6 миграций · ограничения целостности\nОрганизационная, IE, физическая и UML-модели\nБронирование · промокоды · история · услуги · уборка\nКабинет гостя и разделы администратора реализованы", 52, 90, 580, 350, fill=rgb("294E40"), title_color=rgb("C7E3CF"), body_color=WHITE, size=15, title_size=20)
    results.TextFrame.VerticalAnchor = 3
    metrics = [
        metric(slide, "21", "слайд по отчёту", 662, 90, 250, 160, fill=MINT),
        metric(slide, "3", "видео с рабочего сайта", 662, 280, 250, 160, fill=MINT),
    ]
    reveal(slide, n, "results", [results] + metrics)
    notes(slide, n)


def slide21():
    n = 21
    slide = new_slide(n, dark=True)
    rect(slide, 100, 140, 760, 260, rgb("294E40"), ACCENT)
    rect(slide, 380, 172, 200, 4, rgb("B9D8C3"), None, False)
    thanks = text(slide, "Спасибо за внимание!", 140, 238, 680, 82, size=36, color=WHITE, bold=True, align=2, valign=3)
    rect(slide, 420, 340, 120, 4, rgb("B9D8C3"), None, False)
    reveal(slide, n, "thanks", thanks)
    notes(slide, n)


def build():
    global presentation
    register_fonts()
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    powerpoint = win32com.client.gencache.EnsureDispatch("PowerPoint.Application")
    powerpoint.Visible = -1
    presentation = powerpoint.Presentations.Add()
    presentation.PageSetup.SlideWidth = W
    presentation.PageSetup.SlideHeight = H
    try:
        for builder in (slide01, slide02, slide03, slide04, slide05, slide06, slide07, slide08, slide09, slide10,
                        slide11, slide12, slide13, slide14, slide15, slide16, slide17, slide18, slide19, slide20, slide21):
            builder()
        assert presentation.Slides.Count == len(SLIDES)
        for slide in presentation.Slides:
            click_groups = sum(effect.Timing.TriggerType == 1 for effect in slide.TimeLine.MainSequence)
            expected = sum(step["kind"] in ("reveal", "video") for step in data(slide.SlideIndex)["steps"])
            assert click_groups == expected, f"Слайд {slide.SlideIndex}: групп кликов {click_groups}, ожидалось {expected}"
            assert slide.SlideShowTransition.EntryEffect == 3849
        presentation.EmbedTrueTypeFonts = -1
        presentation.SaveAs(str(OUTPUT), 24)
        (WORK / "ppt_manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
        print(f"PPTX: {OUTPUT}")
        print(f"Slides: {len(manifest)}; transitions: {len(manifest)}; click effects: {sum(len(x['effects']) for x in manifest)}")
        print(f"Embedded videos: {', '.join(DURATIONS)}")
    finally:
        if presentation is not None:
            presentation.Close()
        powerpoint.Quit()


if __name__ == "__main__":
    build()
