from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "report" / "assets" / "diagrams"

DIAGRAMS = [
    {
        "file": "05a_uc_visitor.dot",
        "actor": "Посетитель",
        "title": "Web-приложение Kivana — роль «Посетитель»",
        "use_cases": [
            ("home", "Просмотр главной\nстраницы"),
            ("rooms", "Просмотр каталога\nномеров"),
            ("room", "Просмотр карточки номера\nи расчёт стоимости"),
            ("services", "Просмотр каталога\nдополнительных услуг"),
            ("contacts", "Просмотр контактов\nи политики данных"),
            ("register", "Регистрация"),
            ("verify", "Подтверждение\nэлектронной почты"),
            ("login", "Вход в систему"),
            ("forgot", "Восстановление\nпароля"),
        ],
        "mail": ["register", "forgot"],
    },
    {
        "file": "05b_uc_guest.dot",
        "actor": "Гость",
        "title": "Web-приложение Kivana — роль «Гость»",
        "use_cases": [
            ("public", "Просмотр сведений\nи каталогов"),
            ("booking", "Бронирование номера"),
            ("bookings", "Собственные брони,\nдетали и история статусов"),
            ("cancel", "Отмена брони"),
            ("orders", "Заказ и отмена\nдополнительных услуг"),
            ("cleaning", "Выбор времени\nежедневной уборки"),
            ("promos", "Просмотр персональных\nи общих акций"),
            ("profile", "Профиль, смена пароля\nи выход"),
        ],
        "mail": ["booking", "cancel"],
    },
    {
        "file": "05c_uc_admin.dot",
        "actor": "Администратор",
        "title": "Web-приложение Kivana — роль «Администратор»",
        "use_cases": [
            ("requests", "Просмотр заявок, брони\nи журнала событий"),
            ("confirm", "Подтверждение заявки"),
            ("reject", "Отклонение заявки"),
            ("cancel", "Отмена брони"),
            ("clients", "Ведение клиентской базы:\nCRM-статус и заметки"),
            ("promos", "Управление акциями\nи промокодами"),
            ("rooms", "Управление номерами:\nцена, описание, доступность"),
            ("services", "Управление каталогом\nуслуг"),
            ("orders", "Обработка заказов\nдополнительных услуг"),
            ("cleaning", "Ведение графика\nуборки номеров"),
            ("public", "Просмотр сведений\nи каталогов"),
            ("profile", "Профиль, смена пароля\nи выход"),
        ],
        "mail": ["confirm", "reject", "cancel"],
    },
]


def actor(alias: str, title: str, x: float, y: float, size: int = 20) -> str:
    icon = f'  {alias} [shape=plaintext, label="○\\n/|\\\\\\n/ \\\\", fontsize={size}, width=0.35, height=0.85, pos="{x},{y}!"];'
    label = f'  {alias}_label [shape=plaintext, label="{title}", fontsize={size - 1}, width=1.0, height=0.5, pos="{x},{y - 0.85}!"];'
    return icon + "\n" + label


for diagram in DIAGRAMS:
    use_cases = diagram["use_cases"]
    count = len(use_cases)
    top = count * 1.12
    user_mid_index = (count - 1) // 2
    user_middle = top - user_mid_index * 1.12
    mail_indexes = [index for index, (alias, _) in enumerate(use_cases) if alias in diagram["mail"]]
    resend_mid_index = mail_indexes[len(mail_indexes) // 2]
    resend_middle = top - resend_mid_index * 1.12
    lines = [
        "digraph role_use_case {",
        '  graph [layout=neato, dpi=150, bgcolor="white", splines=line, fontname="Arial", pad=0.16, outputorder=nodesfirst];',
        '  node [shape=ellipse, style="filled", fillcolor="white", color="#333333", fontname="Arial", fontsize=19, penwidth=1.1, width=3.9, height=0.72];',
        '  edge [color="#4A4A4A", penwidth=1.05, dir=none];',
        actor("user", diagram["actor"], 0.0, user_middle, 21),
        actor("resend", "Resend\\nпочтовый сервис", 8.2, resend_middle, 18),
        "  subgraph cluster_system {",
        f'    label="{diagram["title"]}";',
        '    labelloc="t";',
        '    fontsize=22;',
        '    fontname="Arial Bold";',
        '    color="#333333";',
        '    style="filled";',
        '    fillcolor="white";',
        '    margin=18;',
        f'    top_space [shape=point, style=invis, pos="4.0,{top + 0.65}!"];',
        '    left_space [shape=point, style=invis, pos="1.35,0.0!"];',
        '    right_space [shape=point, style=invis, pos="6.65,0.0!"];',
        '    bottom_space [shape=point, style=invis, pos="4.0,-0.75!"];',
    ]
    for index, (alias, label) in enumerate(use_cases):
        y = top - index * 1.12
        lines.append(f'    {alias} [label="{label}", pos="4.0,{y:.2f}!"];')
    lines.append(
        '    technical [shape=note, label="Техническая среда (не актёры):\\n'
        'Браузер → Nuxt/Nitro → FastAPI → PostgreSQL (СУБД) → БД Kivana", '
        'fontsize=14, fontcolor="#444444", color="#888888", style="filled,dashed", '
        'fillcolor="#F5F5F5", width=4.65, height=0.62, pos="4.0,0.0!"];'
    )
    lines.append("  }")
    lines.append("")
    for index, (alias, _) in enumerate(use_cases):
        y = top - index * 1.12
        lines.append(f'  user_bus_{index} [shape=point, width=0.001, label="", pos="1.0,{y:.2f}!"];')
        lines.append(f"  user_bus_{index} -> {alias};")
        if index + 1 < count:
            lines.append(f"  user_bus_{index} -> user_bus_{index + 1};")
    lines.append(f"  user -> {use_cases[user_mid_index][0]};")
    for position, index in enumerate(mail_indexes):
        y = top - index * 1.12
        alias = use_cases[index][0]
        lines.append(f'  mail_bus_{index} [shape=point, width=0.001, label="", pos="7.1,{y:.2f}!"];')
        lines.append(f'  {alias} -> mail_bus_{index} [style=dashed, color="#666666"];')
        if position + 1 < len(mail_indexes):
            next_index = mail_indexes[position + 1]
            lines.append(f'  mail_bus_{index} -> mail_bus_{next_index} [style=dashed, color="#666666"];')
    lines.append(f'  resend -> {use_cases[resend_mid_index][0]} [style=dashed, color="#666666"];')
    lines.append("}")
    path = OUT / diagram["file"]
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(path)
