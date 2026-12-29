"""Ролевые ДВИ с интерфейсами и отдельные декомпозиции бронирования.

Модель задаётся данными ниже, проверяется семантически, сохраняется в PlantUML
и отрисовывается локально в PNG без передачи исходников внешнему сервису.
"""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
import math

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, Ellipse, FancyArrowPatch, Rectangle
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "assets" / "diagrams"

LINE = "#303030"
TECH = "#555555"
WHITE = "#ffffff"


@dataclass(frozen=True)
class UC:
    alias: str
    label: str
    interface: str


@dataclass(frozen=True)
class Dependency:
    source: str
    target: str
    kind: str  # include | extend
    condition: str = ""


@dataclass(frozen=True)
class Diagram:
    filename: str
    role: str
    title: str
    cases: tuple[UC, ...]
    dependencies: tuple[Dependency, ...] = ()
    decomposition: bool = False


ROLE_DIAGRAMS = (
    Diagram(
        "07a_uc_visitor_interface",
        "Посетитель",
        "Web-приложение Kivana — роль «Посетитель»",
        (
            UC("home", "Просмотр главной\nстраницы", "Страница\n«Главная»"),
            UC("rooms", "Просмотр и фильтрация\nкаталога номеров", "Страница «Номера»,\nфильтры каталога"),
            UC("room", "Просмотр карточки\nномера", "Страница\n«Номер»"),
            UC("price", "Расчёт стоимости\nпроживания", "Блок «Стоимость\nпроживания»"),
            UC("services", "Просмотр каталога\nдополнительных услуг", "Страница\n«Услуги»"),
            UC("contacts", "Просмотр контактов\nи политики данных", "Страницы «Контакты»\nи «Политика»"),
            UC("register", "Регистрация", "Форма\n«Регистрация»"),
            UC("verify", "Подтверждение\nэлектронной почты", "Страница\n«Подтверждение email»"),
            UC("login", "Вход в систему", "Форма\n«Вход»"),
            UC("recovery", "Восстановление\nпароля", "Страницы\n«Восстановление»\nи «Сброс пароля»"),
        ),
    ),
    Diagram(
        "07b_uc_guest_interface",
        "Гость",
        "Web-приложение Kivana — роль «Гость»",
        (
            UC("public", "Просмотр сведений\nи каталогов", "Публичные страницы\nи навигация"),
            UC("booking", "Бронирование номера", "Форма\n«Бронирование»"),
            UC("bookings", "Просмотр списка\nсобственных броней", "Страница\n«Мои брони»"),
            UC("details", "Просмотр брони\nи истории статусов", "Страница «Бронь»\nи блок «История»"),
            UC("cancel", "Отмена брони", "Блок\n«Отмена брони»"),
            UC("order", "Заказ дополнительной\nуслуги к брони", "Форма\n«Новый заказ»"),
            UC("cancel_order", "Отмена заказа\nдополнительной услуги", "Список заказов,\nкнопка «Отменить»"),
            UC("cleaning", "Выбор времени\nежедневной уборки", "Блок «Уборка»,\nформа времени"),
            UC("promos", "Просмотр персональных\nи общих акций", "Блок\n«Ваши предложения»"),
            UC("profile", "Редактирование\nпрофиля", "Форма\n«Профиль»"),
            UC("password", "Смена пароля", "Форма\n«Смена пароля»"),
            UC("logout", "Выход из системы", "Кнопка\n«Выйти из аккаунта»"),
        ),
    ),
    Diagram(
        "07c_uc_admin_interface",
        "Администратор",
        "Web-приложение Kivana — роль «Администратор»",
        (
            UC("requests", "Просмотр заявок, брони\nи журнала событий", "Страница «Заявки»\nи блок «История»"),
            UC("confirm", "Подтверждение заявки", "Диалог\n«Подтверждение»"),
            UC("reject", "Отклонение заявки", "Диалог\n«Отклонение»"),
            UC("cancel", "Отмена брони", "Диалог\n«Отмена брони»"),
            UC("clients", "Ведение клиентской базы:\nCRM-статус и заметки", "Страницы «Клиенты»\nи «Клиент»"),
            UC("promos", "Управление акциями\nи промокодами", "Страница «Акции»\nи форма акции"),
            UC("rooms", "Создание и редактирование\nкатегорий номеров", "Страница «Номера»,\nкнопка «Новый номер»\nи форма номера"),
            UC("services", "Управление каталогом\nуслуг", "Страница «Услуги»\nи форма услуги"),
            UC("orders", "Обработка заказов\nи изменение их статусов", "Страница\n«Заказы услуг»"),
            UC("cleaning", "Ведение графика уборки\nи статусов задач", "Страница\n«Уборка»"),
            UC("public", "Просмотр сведений\nи каталогов", "Публичные страницы\nи навигация"),
            UC("profile", "Редактирование\nпрофиля", "Форма\n«Профиль»"),
            UC("password", "Смена пароля", "Форма\n«Смена пароля»"),
            UC("logout", "Выход из системы", "Кнопка\n«Выйти»"),
        ),
    ),
)


DECOMPOSITIONS = (
    Diagram(
        "08a_booking_visitor",
        "Посетитель",
        "Получение доступа к ВИ «Бронирование номера» — роль «Посетитель»",
        (
            UC("access", "Подготовка\nк бронированию номера", "Страница «Номер»,\nблок доступа"),
            UC("selection", "Выбор номера", "Страницы «Номера»\nи «Номер»"),
            UC("register", "Регистрация", "Форма\n«Регистрация»"),
            UC("login", "Вход в систему", "Форма\n«Вход»"),
            UC("verify", "Подтверждение\nэлектронной почты", "Страница\n«Подтверждение email»"),
        ),
        (
            Dependency("access", "selection", "include"),
            Dependency("register", "access", "extend", "нет аккаунта"),
            Dependency("login", "access", "extend", "аккаунт существует"),
            Dependency("verify", "access", "extend", "email не подтверждён"),
        ),
        True,
    ),
    Diagram(
        "08b_booking_guest",
        "Гость",
        "Декомпозиция ВИ «Бронирование номера» — роль «Гость»",
        (
            UC("booking", "Бронирование\nномера", "Форма\n«Бронирование»"),
            UC("selection", "Выбор номера\nи параметров проживания", "Страница «Номер»,\nполя дат и гостей"),
            UC("availability", "Проверка доступности\nномера и дат", "Блок проверки\nдоступности"),
            UC("quote", "Расчёт стоимости\nпроживания", "Блок\n«Стоимость»"),
            UC("promo", "Применение\nпромокода", "Поле «Промокод»\nи кнопка «Применить»"),
            UC("automatic", "Автоматическое решение\nпо заявке", "Блок\n«Заявка отправлена»"),
        ),
        (
            Dependency("booking", "selection", "include"),
            Dependency("booking", "availability", "include"),
            Dependency("booking", "quote", "include"),
            Dependency("promo", "quote", "extend", "промокод указан"),
            Dependency("booking", "automatic", "include"),
        ),
        True,
    ),
    Diagram(
        "08c_booking_admin",
        "Администратор",
        "Обработка ВИ «Бронирование номера» — роль «Администратор»",
        (
            UC("review", "Обработка заявки\nна бронирование", "Страница\n«Заявки»"),
            UC("details", "Просмотр заявки\nи журнала событий", "Строка заявки\nи блок «История»"),
            UC("confirm", "Подтверждение\nзаявки", "Диалог\n«Подтверждение»"),
            UC("decline", "Отклонение\nзаявки", "Диалог\n«Отклонение»"),
            UC("cancel", "Отмена брони", "Диалог\n«Отмена брони»"),
        ),
        (
            Dependency("review", "details", "include"),
            Dependency("confirm", "review", "extend", "статус pending"),
            Dependency("decline", "review", "extend", "статус pending"),
            Dependency("cancel", "review", "extend", "допустим срок\nотмены"),
        ),
        True,
    ),
)


def validate(diagram: Diagram) -> None:
    aliases = [case.alias for case in diagram.cases]
    assert len(aliases) == len(set(aliases)), diagram.filename
    assert all(case.label.strip() and case.interface.strip() for case in diagram.cases)
    assert "Общий путь" not in diagram.title
    known = set(aliases)
    for dep in diagram.dependencies:
        assert dep.source in known and dep.target in known, (diagram.filename, dep)
        assert dep.kind in {"include", "extend"}
        assert dep.source != dep.target
        if dep.kind == "extend":
            assert dep.condition, (diagram.filename, dep)
    if diagram.decomposition:
        main = diagram.cases[0].alias
        assert all(dep.source != main or dep.kind == "include" for dep in diagram.dependencies)
        assert all(dep.target != main or dep.kind == "extend" for dep in diagram.dependencies)


def puml(diagram: Diagram) -> str:
    lines = [
        "@startuml",
        "left to right direction",
        "skinparam monochrome true",
        "skinparam defaultFontName Arial",
        "skinparam defaultFontSize 16",
        "skinparam linetype ortho",
        f'actor "{diagram.role}" as user',
        'actor "<<system>>\\nБраузер" as browser',
        'actor "<<system>>\\nNuxt/Nitro\\nweb-сервер" as nuxt',
        'actor "<<system>>\\nFastAPI\\nсервер приложений" as api',
        'actor "<<system>>\\nPostgreSQL 16\\nСУБД" as dbms',
        'actor "<<system>>\\nБД Kivana" as db',
        'actor "<<system>>\\nResend\\nпочтовый сервис" as resend',
        f'rectangle "{diagram.title}" {{',
    ]
    for case in diagram.cases:
        label = case.label.replace("\n", "\\n")
        interface = case.interface.replace("\n", "\\n")
        lines.append(f'  usecase "{label}" as {case.alias}')
        lines.append(f'  interface "{interface}" as I_{case.alias}')
    lines.append("}")
    for case in diagram.cases:
        lines.append(f"{case.alias} -- I_{case.alias}")
        lines.append(f"browser ..> I_{case.alias}")
    if diagram.decomposition:
        lines.append(f"user -- {diagram.cases[0].alias}")
    else:
        lines.extend(f"user -- {case.alias}" for case in diagram.cases)
    for dep in diagram.dependencies:
        label = f"<<{dep.kind}>>"
        if dep.condition:
            condition = dep.condition.replace("\n", "\\n")
            label += f"\\n[{condition}]"
        lines.append(f"{dep.source} ..> {dep.target} : {label}")
    lines.extend(
        (
            "browser ..> nuxt : HTTP",
            "nuxt ..> api : HTTP /api/**",
            "api ..> dbms : TCP :5432",
            "dbms ..> db : SQL",
            "api ..> resend : HTTPS",
            "@enduml",
            "",
        )
    )
    return "\n".join(lines)


def ellipse_point(case: UC, pos: dict[str, tuple[float, float, float, float]], toward: tuple[float, float]):
    x, y, w, h = pos[case.alias]
    dx, dy = toward[0] - x, toward[1] - y
    scale = 1.0 / math.sqrt((dx / (w / 2)) ** 2 + (dy / (h / 2)) ** 2)
    return x + dx * scale, y + dy * scale


def arrow(ax, start, end, dashed=True, color=LINE, size=12, zorder=2):
    ax.add_patch(
        FancyArrowPatch(
            start,
            end,
            arrowstyle="-|>",
            mutation_scale=size,
            linewidth=1.0,
            linestyle=(0, (5, 4)) if dashed else "solid",
            color=color,
            shrinkA=0,
            shrinkB=0,
            zorder=zorder,
        )
    )


def draw_actor(ax, x: float, y: float, label: str, technical=False, scale=1.0):
    color = TECH if technical else LINE
    head = 0.16 * scale
    ax.add_patch(Circle((x, y + 0.43 * scale), head, fill=False, edgecolor=color, linewidth=1.15, zorder=7))
    ax.plot([x, x], [y + 0.27 * scale, y - 0.18 * scale], color=color, lw=1.15, zorder=7)
    ax.plot([x - 0.27 * scale, x + 0.27 * scale], [y + 0.08 * scale, y + 0.08 * scale], color=color, lw=1.15, zorder=7)
    ax.plot([x, x - 0.23 * scale], [y - 0.18 * scale, y - 0.51 * scale], color=color, lw=1.15, zorder=7)
    ax.plot([x, x + 0.23 * scale], [y - 0.18 * scale, y - 0.51 * scale], color=color, lw=1.15, zorder=7)
    if technical:
        ax.text(x, y + 0.69 * scale, "«system»", ha="center", va="bottom", fontsize=11.5, color=color, zorder=8)
        ax.text(x, y - 0.61 * scale, label, ha="center", va="top", fontsize=12.5, color=color, linespacing=1.0, zorder=8)
    else:
        ax.text(x, y - 0.72 * scale, label, ha="center", va="top", fontsize=18, color=color, fontweight="bold", zorder=8)


def technical_positions(height: float):
    middle = height / 2
    return {
        "browser": (12.15, middle, "Браузер"),
        "nuxt": (14.55, middle + 4.1, "Nuxt/Nitro\nweb-сервер"),
        "api": (14.55, middle + 1.35, "FastAPI\nсервер приложений"),
        "dbms": (14.55, middle - 1.40, "PostgreSQL 16\nСУБД"),
        "db": (14.55, middle - 4.15, "БД Kivana"),
        "resend": (12.15, middle - 3.05, "Resend\nпочтовый сервис"),
    }


def render(diagram: Diagram) -> None:
    n = len(diagram.cases)
    spacing = 1.72 if diagram.decomposition else 1.45
    height = 2.75 + spacing * n
    width = 16.0
    fig, ax = plt.subplots(figsize=(width, height), dpi=150)
    ax.set_xlim(0, width)
    ax.set_ylim(0, height)
    ax.set_aspect("equal")
    ax.axis("off")
    fig.patch.set_facecolor(WHITE)
    ax.set_facecolor(WHITE)

    top = height - 1.95
    ys = [top - i * spacing for i in range(n)]
    uc_x = 5.85 if diagram.decomposition else 5.10
    uc_w = 4.70 if diagram.decomposition else 5.45
    uc_h = 0.92 if diagram.decomposition else 0.88
    interface_x = 9.25
    pos = {case.alias: (uc_x, ys[i], uc_w, uc_h) for i, case in enumerate(diagram.cases)}

    # Граница функциональной модели: овалы и отвечающие им элементы интерфейса.
    ax.add_patch(Rectangle((1.45, 0.70), 8.70, height - 1.35, fill=False, edgecolor=LINE, linewidth=1.15, zorder=0))
    boundary_title = (f"Web-приложение Kivana\nроль «{diagram.role}»" if diagram.decomposition else diagram.title)
    ax.text(5.80, height - 0.93, boundary_title, ha="center", va="center", fontsize=17 if diagram.decomposition else 18,
            fontweight="bold", color=LINE, linespacing=1.0, zorder=8)

    tech = technical_positions(height)
    browser_x, browser_y, _ = tech["browser"]
    actor_y = (ys[0] + ys[-1]) / 2

    # На декомпозициях ассоциация начинается точно на правой руке актёра.
    # Это единственная сплошная линия от актёра к базовому сценарию.
    targets = diagram.cases[:1] if diagram.decomposition else diagram.cases
    association_start = (0.94, actor_y + 0.08) if diagram.decomposition else (0.98, actor_y)
    for case in targets:
        x, y, w, _ = pos[case.alias]
        end = (x - w / 2, y)
        ax.plot([association_start[0], end[0]], [association_start[1], end[1]],
                color=LINE, lw=1.15, zorder=3)

    # Каждый ВИ имеет собственный интерфейс; браузер связан с каждым интерфейсом отдельно.
    for case in diagram.cases:
        x, y, w, _ = pos[case.alias]
        ax.plot([x + w / 2, interface_x - 0.17], [y, y], color=LINE, lw=1.0, zorder=2)
        arrow(ax, (browser_x - 0.35, browser_y), (interface_x + 0.17, y), dashed=True, color=TECH, size=11, zorder=1)

    # Технические участники соединены без надписи об «общем пути для всех ВИ».
    for source, target in (("browser", "nuxt"), ("nuxt", "api"), ("api", "dbms"), ("dbms", "db"), ("api", "resend")):
        sx, sy, _ = tech[source]
        tx, ty, _ = tech[target]
        start = (sx, sy)
        end = (tx, ty)
        if source == "browser":
            start = (sx + 0.30, sy + 0.15)
            end = (tx - 0.32, ty)
        elif target == "resend":
            start = (sx - 0.28, sy)
            end = (tx + 0.28, ty)
        else:
            start = (sx, sy - 0.95 if sy > ty else sy + 0.95)
            end = (tx, ty + 0.95 if sy > ty else ty - 0.95)
        arrow(ax, start, end, dashed=True, color=TECH, size=11, zorder=1)

    # Include/extend: отдельные вертикальные трассы не пересекают овалы.
    if diagram.decomposition:
        main = diagram.cases[0]
        include_lanes = [3.20, 2.78, 2.36]
        extend_lanes = [1.95, 1.75, 1.55]
        include_index = 0
        extend_index = 0
        for dep in diagram.dependencies:
            source = next(case for case in diagram.cases if case.alias == dep.source)
            target = next(case for case in diagram.cases if case.alias == dep.target)
            sx, sy, sw, sh = pos[source.alias]
            tx, ty, tw, th = pos[target.alias]
            label = f"«{dep.kind}»" + (f"\n[{dep.condition}]" if dep.condition else "")
            direct = abs(sy - ty) <= spacing * 1.1
            if direct:
                if dep.kind == "include":
                    start = (sx, sy - sh / 2)
                    end = (tx, ty + th / 2)
                else:
                    start = (sx, sy + sh / 2)
                    end = (tx, ty - th / 2)
                arrow(ax, start, end, dashed=True, color=LINE, size=12, zorder=2)
                ax.text((sx + tx) / 2 + 0.30, (sy + ty) / 2, label, ha="left", va="center", fontsize=11.5, color=LINE,
                        bbox={"facecolor": WHITE, "edgecolor": "none", "pad": 1.2}, zorder=5)
                continue
            if dep.kind == "include":
                route_index = include_index
                lane = include_lanes[min(route_index, len(include_lanes) - 1)]
                include_index += 1
                base, other = main, target
            else:
                route_index = extend_index
                lane = extend_lanes[min(route_index, len(extend_lanes) - 1)]
                extend_index += 1
                base, other = source, main
            bx, by, bw, _ = pos[base.alias]
            ox, oy, _, _ = pos[other.alias]
            if dep.kind == "include":
                # Include выходит из верхней левой дуги базового овала, не из
                # средней левой точки, к которой подходит ассоциация актёра.
                start = ellipse_point(base, pos, (lane, by + 0.18 + 0.18 * route_index))
                end = ellipse_point(other, pos, (lane, oy))
            else:
                start = (bx - bw / 2, by)
                # Extend входит в отдельную точку нижней левой дуги базового
                # овала: горизонтальные участки больше не накладываются друг
                # на друга и на ассоциацию актёра.
                end = ellipse_point(other, pos, (lane, oy - 0.18 - 0.18 * route_index))
            if dep.kind == "include":
                lane_corner = (lane, start[1] - 0.28)
                ax.plot([start[0], lane, lane], [start[1], lane_corner[1], end[1]],
                        color=LINE, lw=1.0, linestyle=(0, (5, 4)), zorder=2)
                arrow(ax, (lane, end[1]), end, dashed=True, color=LINE, size=12, zorder=2)
            else:
                lane_corner = (lane, end[1] - 0.28)
                ax.plot([start[0], lane, lane], [start[1], start[1], lane_corner[1]],
                        color=LINE, lw=1.0, linestyle=(0, (5, 4)), zorder=2)
                arrow(ax, lane_corner, end, dashed=True, color=LINE, size=12, zorder=2)
            label_y = oy + 0.24 if dep.kind == "include" else by + 0.24
            label_x = pos[other.alias][0] - pos[other.alias][2] / 2 - 0.10 if dep.kind == "include" else bx - bw / 2 - 0.10
            ax.text(label_x, label_y, label, ha="right", va="bottom", fontsize=10.5, color=LINE,
                    bbox={"facecolor": WHITE, "edgecolor": "none", "pad": 1.0}, zorder=5)

    # Узлы модели.
    for case in diagram.cases:
        x, y, w, h = pos[case.alias]
        ax.add_patch(Ellipse((x, y), w, h, facecolor=WHITE, edgecolor=LINE, linewidth=1.15, zorder=4))
        ax.text(x, y, case.label, ha="center", va="center", fontsize=16.5 if diagram.decomposition else 15.5,
                linespacing=1.0, color=LINE, zorder=5)
        ax.add_patch(Circle((interface_x, y), 0.17, facecolor=WHITE, edgecolor=LINE, linewidth=1.05, zorder=6))
        ax.text(interface_x, y - 0.28, case.interface, ha="center", va="top", fontsize=11.2, style="italic",
                linespacing=1.0, color=LINE,
                bbox={"facecolor": WHITE, "edgecolor": "none", "pad": 0.5}, zorder=7)

    draw_actor(ax, 0.67, actor_y, diagram.role, technical=False, scale=1.0)
    for alias in ("browser", "nuxt", "api", "dbms", "db", "resend"):
        x, y, label = tech[alias]
        draw_actor(ax, x, y, label, technical=True, scale=0.78 if alias != "browser" else 0.90)

    OUT.mkdir(parents=True, exist_ok=True)
    png = OUT / f"{diagram.filename}.png"
    fig.savefig(png, dpi=150, bbox_inches="tight", pad_inches=0.08, facecolor=WHITE)
    plt.close(fig)
    (OUT / f"{diagram.filename}.puml").write_text(puml(diagram), encoding="utf-8", newline="\n")
    with Image.open(png) as image:
        image.verify()
    with Image.open(png) as image:
        assert image.width > 1000 and image.height > 1000
        print(f"{diagram.filename}: {len(diagram.cases)} ВИ/интерфейсов, {image.width}×{image.height}px")


def main() -> None:
    for diagram in (*ROLE_DIAGRAMS, *DECOMPOSITIONS):
        validate(diagram)
        render(diagram)


if __name__ == "__main__":
    main()
