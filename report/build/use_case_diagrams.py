"""UML use-case diagrams for the Kivana coursework.

The DOT/PlantUML files remain editable model sources. PNG previews are rendered
from the same model with Matplotlib so the report can be rebuilt without a local
Graphviz/Java installation.
"""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Ellipse, FancyArrowPatch, Polygon, Rectangle

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "assets" / "diagrams"

plt.rcParams.update({
    "font.family": "Arial",
    "text.color": "#202020",
    "axes.facecolor": "white",
    "figure.facecolor": "white",
})

HUMAN = "#1f2933"
TECH = "#52606d"
LINE = "#3e4c59"
TECH_LINE = "#7b8794"


@dataclass(frozen=True)
class UseCase:
    alias: str
    label: str
    x: float
    y: float
    w: float = 5.2
    h: float = 0.72


@dataclass(frozen=True)
class Actor:
    alias: str
    label: str
    x: float
    y: float
    technical: bool = False


@dataclass(frozen=True)
class Relation:
    source: str
    target: str
    kind: str = "association"  # association, flow, include, extend, generalization
    label: str = ""


@dataclass(frozen=True)
class Diagram:
    filename: str
    title: str
    width: float
    height: float
    boundary: tuple[float, float, float, float]
    use_cases: tuple[UseCase, ...]
    actors: tuple[Actor, ...]
    relations: tuple[Relation, ...]
    font_size: int = 19


TECH_LABELS = {
    "browser": "Браузер",
    "nuxt": "Nuxt/Nitro\nweb-сервер",
    "api": "FastAPI\nсервер приложений",
    "dbms": "PostgreSQL 16\nСУБД",
    "db": "БД Kivana",
    "resend": "Resend\nпочтовый сервис",
}


def vertical_technical_chain(x: float, top: float, bottom: float, resend_x: float):
    """One shared request path; no repeated technical fan-out from every use case."""
    ys = [top - i * (top - bottom) / 4 for i in range(5)]
    actors = [
        Actor(alias, TECH_LABELS[alias], x, y, True)
        for alias, y in zip(("browser", "nuxt", "api", "dbms", "db"), ys)
    ]
    actors.append(Actor("resend", TECH_LABELS["resend"], resend_x, ys[2], True))
    relations = [
        Relation("browser", "nuxt", "flow"),
        Relation("nuxt", "api", "flow"),
        Relation("api", "dbms", "flow"),
        Relation("dbms", "db", "flow"),
        Relation("api", "resend", "flow"),
    ]
    return actors, relations


def role_diagram(filename: str, role: str, cases: list[tuple[str, str]],
                 extra_relations: list[Relation] | None = None) -> Diagram:
    n = len(cases)
    spacing = 1.18
    top = n * spacing
    ucs = tuple(UseCase(alias, label, 5.0, top - i * spacing, 5.35,
                        1.04 if label.count("\n") >= 2 else 0.96)
                for i, (alias, label) in enumerate(cases))
    aliases = [alias for alias, _ in cases]
    middle = (ucs[0].y + ucs[-1].y) / 2
    actors = [Actor("user", role, 0.75, middle)]
    chain_actors, chain_relations = vertical_technical_chain(10.65, top, 1.20, 13.15)
    actors.extend(chain_actors)
    relations = [Relation("user", alias) for alias in aliases]
    relations.extend(chain_relations)
    relations.extend(extra_relations or [])
    return Diagram(
        filename=filename,
        title=f"Web-приложение Kivana — роль «{role}»",
        width=14.75,
        height=top + 2.05,
        boundary=(2.00, 0.50, 8.05, top + 1.42),
        use_cases=ucs,
        actors=tuple(actors),
        relations=tuple(relations),
        font_size=17,
    )


DIAGRAMS = [
    role_diagram(
        "05a_uc_visitor",
        "Посетитель",
        [
            ("home", "Просмотр главной\nстраницы"),
            ("rooms", "Просмотр и фильтрация\nкаталога номеров"),
            ("room", "Просмотр карточки\nномера"),
            ("quote", "Расчёт стоимости\nпроживания"),
            ("services", "Просмотр каталога\nдополнительных услуг"),
            ("contacts", "Просмотр контактов\nи политики данных"),
            ("register", "Регистрация"),
            ("verify", "Подтверждение\nэлектронной почты"),
            ("login", "Вход в систему"),
            ("recovery", "Восстановление\nпароля"),
        ],
        [Relation("quote", "room", "extend", "«extend» [выбраны даты]")],
    ),
    role_diagram(
        "05b_uc_guest",
        "Гость",
        [
            ("public", "Просмотр сведений\nи каталогов"),
            ("booking", "Бронирование номера"),
            ("bookings", "Просмотр списка\nсобственных броней"),
            ("details", "Просмотр брони\nи истории статусов"),
            ("cancel", "Отмена брони"),
            ("order", "Заказ дополнительной\nуслуги к брони"),
            ("cancel_order", "Отмена заказа\nдополнительной услуги"),
            ("cleaning", "Выбор времени\nежедневной уборки"),
            ("promos", "Просмотр персональных\nи общих акций"),
            ("profile", "Редактирование\nпрофиля"),
            ("password", "Смена пароля"),
            ("logout", "Выход из системы"),
        ],
    ),
    role_diagram(
        "05c_uc_admin",
        "Администратор",
        [
            ("requests", "Просмотр заявок, брони\nи журнала событий"),
            ("confirm", "Подтверждение заявки"),
            ("reject", "Отклонение заявки"),
            ("cancel", "Отмена брони"),
            ("clients", "Ведение клиентской базы:\nCRM-статус и заметки"),
            ("promos", "Управление акциями\nи промокодами"),
            ("rooms", "Управление номерами:\nцена, число комнат,\nописание, доступность"),
            ("services", "Управление каталогом\nуслуг"),
            ("orders", "Обработка заказов\nи изменение их статусов"),
            ("cleaning", "Ведение графика уборки\nи статусов задач"),
            ("public", "Просмотр сведений\nи каталогов"),
            ("profile", "Редактирование\nпрофиля"),
            ("password", "Смена пароля"),
            ("logout", "Выход из системы"),
        ],
    ),
]


def draw_actor(ax, actor: Actor) -> None:
    color = TECH if actor.technical else HUMAN
    s = 0.27 if actor.technical else 0.32
    x, y = actor.x, actor.y
    head = Ellipse((x, y + 0.42 * s / 0.32), 0.30 * s / 0.32, 0.30 * s / 0.32,
                   fill=False, edgecolor=color, linewidth=1.25, zorder=5)
    ax.add_patch(head)
    ax.plot([x, x], [y + 0.26 * s / 0.32, y - 0.20 * s / 0.32], color=color, lw=1.25, zorder=5)
    ax.plot([x - 0.30 * s / 0.32, x + 0.30 * s / 0.32], [y + 0.08, y + 0.08], color=color, lw=1.25, zorder=5)
    ax.plot([x, x - 0.27 * s / 0.32], [y - 0.20 * s / 0.32, y - 0.56 * s / 0.32], color=color, lw=1.25, zorder=5)
    ax.plot([x, x + 0.27 * s / 0.32], [y - 0.20 * s / 0.32, y - 0.56 * s / 0.32], color=color, lw=1.25, zorder=5)
    if actor.technical:
        ax.text(x, y + 0.78, "«system»", ha="center", va="bottom", fontsize=10, color=color, zorder=6)
        ax.text(x, y - 0.72, actor.label, ha="center", va="top", fontsize=13, color=color,
                linespacing=1.05, zorder=6)
    else:
        ax.text(x, y - 0.84, actor.label, ha="center", va="top", fontsize=18, color=color,
                linespacing=1.05, fontweight="bold", zorder=6)


def endpoint(uc: UseCase, toward_x: float, toward_y: float) -> tuple[float, float]:
    # Ellipse boundary intersection in the direction of the other element.
    dx, dy = toward_x - uc.x, toward_y - uc.y
    if abs(dx) < 1e-9 and abs(dy) < 1e-9:
        return uc.x, uc.y
    scale = 1.0 / ((dx / (uc.w / 2)) ** 2 + (dy / (uc.h / 2)) ** 2) ** 0.5
    return uc.x + dx * scale, uc.y + dy * scale


def draw_generalization(ax, start: tuple[float, float], end: tuple[float, float]) -> None:
    ax.plot([start[0], end[0]], [start[1], end[1]], color=LINE, lw=1.0, zorder=2)
    dx, dy = end[0] - start[0], end[1] - start[1]
    length = max((dx * dx + dy * dy) ** 0.5, 1e-6)
    ux, uy = dx / length, dy / length
    px, py = -uy, ux
    tip = end
    back = (end[0] - ux * 0.28, end[1] - uy * 0.28)
    tri = Polygon([tip, (back[0] + px * 0.13, back[1] + py * 0.13),
                   (back[0] - px * 0.13, back[1] - py * 0.13)],
                  closed=True, facecolor="white", edgecolor=LINE, linewidth=1.0, zorder=3)
    ax.add_patch(tri)


def draw_flow(ax, source: Actor, target: Actor) -> None:
    """Directed request path, routed outside actor glyphs and captions."""
    if abs(source.x - target.x) < 1e-9:
        if source.y > target.y:
            start = (source.x, source.y - 1.22)
            end = (target.x, target.y + 0.92)
        else:
            start = (source.x, source.y + 0.92)
            end = (target.x, target.y - 1.22)
    else:
        direction = 1 if target.x > source.x else -1
        start = (source.x + direction * 0.62, source.y)
        end = (target.x - direction * 0.62, target.y)
    ax.add_patch(FancyArrowPatch(
        start, end, arrowstyle="-|>", mutation_scale=13, linewidth=1.0,
        linestyle=(0, (4, 3)), color=TECH_LINE, shrinkA=0, shrinkB=0, zorder=1,
    ))


def render(diagram: Diagram) -> None:
    fig, ax = plt.subplots(figsize=(diagram.width, diagram.height), dpi=160)
    ax.set_xlim(0, diagram.width)
    ax.set_ylim(0, diagram.height)
    ax.set_aspect("equal")
    ax.axis("off")

    x0, y0, x1, y1 = diagram.boundary
    ax.add_patch(Rectangle((x0, y0), x1 - x0, y1 - y0, fill=False, edgecolor="#333333",
                           linewidth=1.2, zorder=0))
    is_role = diagram.filename in {"05a_uc_visitor", "05b_uc_guest", "05c_uc_admin"}
    title_x = (x0 + x1) / 2
    ax.text(title_x, y1 - 0.18, diagram.title, ha="center", va="top",
            fontsize=20 if is_role else 22, fontweight="bold", zorder=6)
    ucs = {uc.alias: uc for uc in diagram.use_cases}
    actors = {actor.alias: actor for actor in diagram.actors}

    for rel in diagram.relations:
        if rel.kind == "association":
            actor = actors[rel.source]
            uc = ucs[rel.target]
            color = TECH_LINE if actor.technical else LINE
            lw = 0.65 if actor.technical else 0.95
            if diagram.filename == "05_uc_general" and rel.source in {"guest", "visitor", "registered", "admin"}:
                if rel.source == "guest":
                    route_x = {"booking": 1.52, "own": 1.66, "services": 1.80, "cleaning": 1.94}[rel.target]
                    start = (actor.x - 0.34, actor.y + 0.10)
                elif rel.source == "admin":
                    route_x = {"requests": 16.48, "clients": 16.34, "content": 16.20, "operations": 16.06}[rel.target]
                    start = (actor.x + 0.34, actor.y + 0.10)
                elif rel.source == "visitor":
                    route_x = {"catalogs": 6.48, "registration": 6.62, "access": 6.76}[rel.target]
                    start = (actor.x - 0.34, actor.y + 0.10)
                else:
                    route_x = {"catalogs": 11.52, "profile": 11.34}[rel.target]
                    start = (actor.x + 0.34, actor.y + 0.48)
                if rel.source == "registered":
                    start = (actor.x + (-0.10 if rel.target == "catalogs" else 0.10), actor.y + 0.58)
                    lower = (start[0], 9.45)
                    bend = (route_x, 9.45)
                    upper = (route_x, uc.y)
                    end = endpoint(uc, route_x, uc.y)
                    ax.plot([start[0], lower[0], bend[0], upper[0]],
                            [start[1], lower[1], bend[1], upper[1]], color=color, lw=lw, zorder=1)
                else:
                    bend = (route_x, start[1])
                    upper = (route_x, uc.y)
                    end = endpoint(uc, route_x, uc.y)
                    ax.plot([start[0], bend[0], upper[0]], [start[1], bend[1], upper[1]],
                            color=color, lw=lw, zorder=1)
                ax.plot([upper[0], end[0]], [upper[1], end[1]], color=color, lw=lw, zorder=1)
            elif abs(actor.x - uc.x) < 1e-9:
                start = (actor.x, actor.y + 0.58) if actor.y < uc.y else (actor.x, actor.y - 0.58)
                end = (uc.x, uc.y - uc.h / 2) if actor.y < uc.y else (uc.x, uc.y + uc.h / 2)
                ax.plot([start[0], end[0]], [start[1], end[1]], color=color, lw=lw, zorder=1)
            else:
                start = (actor.x - 0.36, actor.y) if actor.x > uc.x else (actor.x + 0.36, actor.y)
                end = endpoint(uc, actor.x, actor.y)
                ax.plot([start[0], end[0]], [start[1], end[1]], color=color, lw=lw, zorder=1)
        elif rel.kind == "flow":
            draw_flow(ax, actors[rel.source], actors[rel.target])
        elif rel.kind in {"include", "extend"}:
            source = ucs[rel.source]
            target = ucs[rel.target]
            if (diagram.filename == "06_uc_booking" and source.alias == "booking"
                    and target.alias == "automatic"):
                # Обязательное авто-решение: include от базового ВИ к подчинённому.
                start = (5.55, 10.36)
                upper = (1.75, 9.55)
                corner = (1.75, 5.60)
                end = (target.x - target.w / 2, target.y)
                ax.plot([start[0], upper[0], corner[0]], [start[1], upper[1], corner[1]],
                        color=LINE, lw=1.0, linestyle=(0, (5, 4)), zorder=2)
                ax.add_patch(FancyArrowPatch(corner, end, arrowstyle="-|>", mutation_scale=14,
                                             linewidth=1.0, linestyle=(0, (5, 4)), color=LINE,
                                             shrinkA=0, shrinkB=0, zorder=2))
                mx, my = 3.25, 7.00
            elif diagram.filename == "06_uc_booking" and source.alias in {"automatic", "review"}:
                route_x = 1.75 if source.alias == "automatic" else 1.30
                start = (source.x - source.w / 2, source.y)
                corner = (route_x, source.y)
                upper = (route_x, 9.55 if source.alias == "automatic" else 9.15)
                end = (5.55, 10.36) if source.alias == "automatic" else (6.05, 10.25)
                ax.plot([start[0], corner[0], upper[0]], [start[1], corner[1], upper[1]],
                        color=LINE, lw=1.0, linestyle=(0, (5, 4)), zorder=2)
                ax.add_patch(FancyArrowPatch(upper, end, arrowstyle="-|>", mutation_scale=14,
                                             linewidth=1.0, linestyle=(0, (5, 4)), color=LINE,
                                             shrinkA=0, shrinkB=0, zorder=2))
                mx = 3.25
                my = 7.15 if source.alias == "automatic" else 4.15
            else:
                start = endpoint(source, target.x, target.y)
                end = endpoint(target, source.x, source.y)
                arrow = FancyArrowPatch(start, end, arrowstyle="-|>", mutation_scale=14,
                                        linewidth=1.0, linestyle=(0, (5, 4)), color=LINE,
                                        shrinkA=0, shrinkB=0, zorder=2)
                ax.add_patch(arrow)
                mx, my = (start[0] + end[0]) / 2, (start[1] + end[1]) / 2
            ax.text(mx, my + 0.15, rel.label or f"«{rel.kind}»", ha="center", va="center",
                    fontsize=12, color=LINE, bbox={"facecolor": "white", "edgecolor": "none", "pad": 1.2},
                    zorder=4)
        elif rel.kind == "generalization":
            source = actors[rel.source]
            target = actors[rel.target]
            if diagram.filename == "05_uc_general":
                if source.alias == "guest":
                    start = (source.x + 0.45, source.y - 0.35)
                    end = (target.x - 0.65, target.y)
                else:
                    start = (source.x - 0.45, source.y - 0.35)
                    end = (target.x + 0.65, target.y)
                draw_generalization(ax, start, end)
            else:
                draw_generalization(ax, (source.x, source.y - 0.55), (target.x, target.y + 0.65))

    for uc in diagram.use_cases:
        ax.add_patch(Ellipse((uc.x, uc.y), uc.w, uc.h, facecolor="#f7f9fc", edgecolor="#334e68",
                             linewidth=1.10, zorder=3))
        ax.text(uc.x, uc.y, uc.label, ha="center", va="center", fontsize=diagram.font_size,
                linespacing=1.0, zorder=4)

    for actor in diagram.actors:
        draw_actor(ax, actor)

    fig.savefig(OUT / f"{diagram.filename}.png", dpi=160, bbox_inches="tight", pad_inches=0.08,
                facecolor="white")
    plt.close(fig)


def dot_source(diagram: Diagram) -> str:
    lines = [
        f'digraph "{diagram.filename}" {{',
        '  graph [layout=neato, bgcolor="white", splines=line, fontname="Arial", pad=0.12, outputorder=edgesfirst];',
        f'  node [shape=ellipse, style="filled", fillcolor="white", color="#333333", fontname="Arial", fontsize={diagram.font_size}, penwidth=1.1];',
        '  edge [color="#4A4A4A", penwidth=0.9, dir=none];',
        "  subgraph cluster_system {",
        f'    label="{diagram.title}"; labelloc="t"; fontsize=22; fontname="Arial Bold"; color="#333333";',
    ]
    for uc in diagram.use_cases:
        lines.append(f'    {uc.alias} [label="{uc.label}", width={uc.w}, height={uc.h}, fixedsize=true, pos="{uc.x},{uc.y}!"];')
    lines.append("  }")
    for actor in diagram.actors:
        color = TECH if actor.technical else HUMAN
        label = ("«system»\\n" if actor.technical else "") + actor.label
        lines.append(f'  {actor.alias} [shape=plaintext, label="○\\n/|\\\\\\n/ \\\\n{label}", fontcolor="{color}", fontsize=16, pos="{actor.x},{actor.y}!"];')
    for rel in diagram.relations:
        if rel.kind == "association":
            color = TECH_LINE if actors_is_technical(diagram, rel.source) else LINE
            lines.append(f'  {rel.source} -> {rel.target} [color="{color}"];')
        elif rel.kind == "flow":
            lines.append(f'  {rel.source} -> {rel.target} [dir=forward, arrowhead=open, style=dashed, color="{TECH_LINE}"];')
        elif rel.kind in {"include", "extend"}:
            label = rel.label.replace("\n", "\\n")
            lines.append(f'  {rel.source} -> {rel.target} [dir=forward, arrowhead=open, style=dashed, label="{label}", fontsize=13];')
        elif rel.kind == "generalization":
            lines.append(f'  {rel.source} -> {rel.target} [dir=forward, arrowhead=empty];')
    lines.append("}")
    return "\n".join(lines) + "\n"


def actors_is_technical(diagram: Diagram, alias: str) -> bool:
    return next(actor.technical for actor in diagram.actors if actor.alias == alias)


def general_diagram() -> Diagram:
    ucs = (
        UseCase("booking", "Бронирование\nномера", 4.1, 16.0, 4.1, 0.9),
        UseCase("own", "Собственные брони,\nистория и акции", 4.1, 14.1, 4.1, 0.9),
        UseCase("services", "Заказ и отмена\nуслуг к брони", 4.1, 12.2, 4.1, 0.9),
        UseCase("cleaning", "Выбор времени\nуборки", 4.1, 10.3, 4.1, 0.9),
        UseCase("catalogs", "Просмотр сведений\nи каталогов", 9.0, 16.0, 4.1, 0.9),
        UseCase("registration", "Регистрация\nи подтверждение email", 9.0, 14.1, 4.1, 0.9),
        UseCase("access", "Вход и восстановление\nдоступа", 9.0, 12.2, 4.1, 0.9),
        UseCase("profile", "Профиль, смена пароля\nи выход", 9.0, 10.3, 4.1, 0.9),
        UseCase("requests", "Обработка заявок\nи журнала брони", 13.9, 16.0, 4.1, 0.9),
        UseCase("clients", "Ведение\nклиентской базы", 13.9, 14.1, 4.1, 0.9),
        UseCase("content", "Управление акциями,\nномерами и услугами", 13.9, 12.2, 4.1, 0.9),
        UseCase("operations", "Заказы услуг\nи график уборки", 13.9, 10.3, 4.1, 0.9),
    )
    actors = (
        Actor("guest", "Гость", 3.4, 8.2),
        Actor("visitor", "Посетитель", 7.0, 8.2),
        Actor("registered", "Зарегистрированный\nпользователь", 9.0, 6.2),
        Actor("admin", "Администратор", 14.6, 8.2),
        Actor("browser", TECH_LABELS["browser"], 2.0, 1.0, True),
        Actor("nuxt", TECH_LABELS["nuxt"], 5.5, 1.0, True),
        Actor("api", TECH_LABELS["api"], 9.0, 1.0, True),
        Actor("dbms", TECH_LABELS["dbms"], 12.5, 1.0, True),
        Actor("db", TECH_LABELS["db"], 16.0, 1.0, True),
        Actor("resend", TECH_LABELS["resend"], 9.0, 3.3, True),
    )
    relations = [
        Relation("guest", "booking"), Relation("guest", "own"), Relation("guest", "services"), Relation("guest", "cleaning"),
        Relation("visitor", "catalogs"), Relation("visitor", "registration"), Relation("visitor", "access"),
        Relation("registered", "catalogs"), Relation("registered", "profile"),
        Relation("admin", "requests"), Relation("admin", "clients"), Relation("admin", "content"), Relation("admin", "operations"),
        Relation("guest", "registered", "generalization"), Relation("admin", "registered", "generalization"),
        Relation("browser", "nuxt", "flow"), Relation("nuxt", "api", "flow"),
        Relation("api", "dbms", "flow"), Relation("dbms", "db", "flow"),
        Relation("api", "resend", "flow"),
    ]
    return Diagram("05_uc_general", "Web-приложение гостиницы Kivana", 18.0, 18.3,
                   (2.0, 9.15, 16.0, 17.65), ucs, actors, tuple(relations), 18)


def booking_diagram() -> Diagram:
    ucs = (
        UseCase("booking", "Бронирование\nномера", 7.2, 10.6, 4.0, 0.85),
        UseCase("selection", "Выбор номера\nи параметров\nпроживания", 3.9, 8.0, 3.3, 0.95),
        UseCase("availability", "Проверка\nдоступности\nномера и дат", 7.4, 8.0, 3.3, 0.95),
        UseCase("quote", "Расчёт стоимости\nпроживания", 10.9, 8.0, 3.3, 0.95),
        UseCase("automatic", "Автоматическое решение\nпо заявке", 4.3, 5.6, 4.0, 0.85),
        UseCase("review", "Ручное рассмотрение\nзаявки", 4.3, 3.2, 4.0, 0.85),
        UseCase("promo", "Применение\nпромокода", 10.9, 5.1, 3.3, 0.85),
    )
    actors = [Actor("guest", "Гость", 0.75, 10.6), Actor("admin", "Администратор", 4.3, 1.0)]
    chain_actors, chain_relations = vertical_technical_chain(14.2, 11.55, 1.0, 16.25)
    actors.extend(chain_actors)
    relations = [
        Relation("guest", "booking"), Relation("admin", "review"),
        Relation("booking", "selection", "include", "«include»"),
        Relation("booking", "availability", "include", "«include»"),
        Relation("booking", "quote", "include", "«include»"),
        Relation("promo", "quote", "extend", "«extend»\n[промокод указан]"),
        Relation("booking", "automatic", "include", "«include»"),
        Relation("review", "booking", "extend", "«extend»\n[статус pending]"),
        *chain_relations,
    ]
    return Diagram("06_uc_booking", "Декомпозиция ВИ «Бронирование номера»", 17.75, 13.4,
                   (2.0, 1.85, 12.75, 12.4), ucs, tuple(actors), tuple(relations), 17)


BOOKING_PUML = """@startuml
!include _style.iuml
left to right direction
skinparam defaultFontSize 20
skinparam nodesep 35
skinparam ranksep 45
skinparam linetype polyline
skinparam packageStyle rectangle

actor "Гость" as guest
actor "Администратор" as admin
actor "<<system>>\\nБраузер" as browser
actor "<<system>>\\nNuxt/Nitro\\nweb-сервер" as nuxt
actor "<<system>>\\nFastAPI\\nсервер приложений" as api
actor "<<system>>\\nPostgreSQL 16\\nСУБД" as dbms
actor "<<system>>\\nБД Kivana" as db
actor "<<system>>\\nResend\\nпочтовый сервис" as resend

rectangle "Декомпозиция ВИ «Бронирование номера»" {
  usecase "Бронирование\\nномера" as booking
  usecase "Выбор номера\\nи параметров проживания" as selection
  usecase "Проверка доступности\\nномера и дат" as availability
  usecase "Расчёт стоимости\\nпроживания" as quote
  usecase "Применение\\nпромокода" as promo
  usecase "Автоматическое решение\\nпо заявке" as automatic
  usecase "Ручное рассмотрение\\nзаявки" as review
}

guest -- booking
admin -- review
booking ..> selection : <<include>>
booking ..> availability : <<include>>
booking ..> quote : <<include>>
promo ..> quote : <<extend>>\\n[промокод указан]
booking ..> automatic : <<include>>
review ..> booking : <<extend>>\\n[заявка имеет статус pending]
browser --> nuxt : HTTP
nuxt --> api : HTTP /api/**
api --> dbms : TCP :5432
dbms --> db : SQL
api --> resend : HTTPS
@enduml
"""


def validate_model(diagram: Diagram) -> None:
    technical = set(TECH_LABELS)
    ucs = {uc.alias for uc in diagram.use_cases}
    actors = {actor.alias for actor in diagram.actors}
    assert len(ucs) == len(diagram.use_cases)
    assert len(actors) == len(diagram.actors)
    for rel in diagram.relations:
        if rel.kind in {"association", "flow", "generalization"}:
            assert rel.source in actors, (diagram.filename, rel)
        if rel.kind == "association":
            assert rel.target in ucs, (diagram.filename, rel)
        elif rel.kind in {"include", "extend"}:
            assert rel.source in ucs and rel.target in ucs, (diagram.filename, rel)
        elif rel.kind in {"flow", "generalization"}:
            assert rel.target in actors, (diagram.filename, rel)
    direct_technical = [
        (rel.source, rel.target) for rel in diagram.relations
        if rel.kind == "association" and rel.source in technical
    ]
    assert not direct_technical, f"{diagram.filename}: direct technical associations: {direct_technical}"
    flows = {(rel.source, rel.target) for rel in diagram.relations if rel.kind == "flow"}
    expected = {("browser", "nuxt"), ("nuxt", "api"), ("api", "dbms"),
                ("dbms", "db"), ("api", "resend")}
    assert flows == expected, f"{diagram.filename}: wrong request path {flows}"
    if diagram.filename in {"05a_uc_visitor", "05b_uc_guest", "05c_uc_admin"}:
        associated = {rel.target for rel in diagram.relations
                      if rel.kind == "association" and rel.source == "user"}
        assert associated == ucs, f"{diagram.filename}: role/use-case mismatch"
    if diagram.filename == "05_uc_general":
        generalizations = {(rel.source, rel.target) for rel in diagram.relations
                           if rel.kind == "generalization"}
        assert generalizations == {("guest", "registered"), ("admin", "registered")}
    if diagram.filename == "06_uc_booking":
        dependencies = {(rel.source, rel.target, rel.kind) for rel in diagram.relations
                        if rel.kind in {"include", "extend"}}
        assert dependencies == {
            ("booking", "selection", "include"),
            ("booking", "availability", "include"),
            ("booking", "quote", "include"),
            ("promo", "quote", "extend"),
            ("booking", "automatic", "include"),
            ("review", "booking", "extend"),
        }
        associations = {(rel.source, rel.target) for rel in diagram.relations
                        if rel.kind == "association"}
        assert associations == {("guest", "booking"), ("admin", "review")}


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    all_diagrams = [general_diagram(), *DIAGRAMS, booking_diagram()]
    for diagram in all_diagrams:
        validate_model(diagram)
        render(diagram)
        if diagram.filename == "06_uc_booking":
            (OUT / f"{diagram.filename}.puml").write_text(BOOKING_PUML, encoding="utf-8", newline="\n")
        else:
            (OUT / f"{diagram.filename}.dot").write_text(dot_source(diagram), encoding="utf-8", newline="\n")
        print(f"{diagram.filename}: {len(diagram.use_cases)} ВИ, {len(diagram.actors)} актёров, {len(diagram.relations)} связей")


if __name__ == "__main__":
    main()
