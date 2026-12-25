from pathlib import Path

OUT = Path(r"C:\Users\Kirill\Desktop\web-hotel\report\assets\diagrams\01_org_chart.dot")


def card(kind: str, title: str, width: int = 160, title_size: int = 22) -> str:
    title_html = title.replace("\n", "<BR/>")
    unit = kind == "Organizational unit"
    header_fill = "#E4E4E4" if unit else "#F3F3F3"
    title_weight = "<B>{}</B>".format(title_html) if unit else title_html
    return (
        f'<<TABLE BORDER="1" COLOR="#333333" CELLBORDER="0" CELLSPACING="0" '
        f'CELLPADDING="0" BGCOLOR="#FFFFFF">'
        f'<TR><TD WIDTH="{width}" BGCOLOR="{header_fill}" CELLPADDING="4">'
        f'<FONT POINT-SIZE="15" COLOR="#555555">«{kind}»</FONT></TD></TR>'
        f'<TR><TD HEIGHT="1" BGCOLOR="#C7C7C7"></TD></TR>'
        f'<TR><TD WIDTH="{width}" CELLPADDING="7"><FONT POINT-SIZE="{title_size}">'
        f'{title_weight}</FONT></TD></TR></TABLE>>'
    )


services = [
    ("reception", "Служба приёма\nи размещения"),
    ("housekeeping", "Хозяйственная\nслужба"),
    ("food", "Служба\nпитания"),
    ("spa", "SPA-служба"),
    ("technical", "Техническая\nслужба"),
    ("accounting", "Бухгалтерия"),
]
leaders = [
    ("senior", "Старший\nадминистратор"),
    ("housekeeper", "Кастелянша"),
    ("chef", "Шеф-повар"),
    ("masseur", "Массажист"),
    ("engineer", "Инженер"),
    ("accountant", "Главный\nбухгалтер"),
]
children = [
    [("receptionist", "Администратор\nстойки\nприёма"), ("driver", "Водитель")],
    [("maid", "Горничная"), ("laundry", "Оператор\nпрачечной")],
    [("cook", "Повар"), ("waiter", "Официант")],
    [],
    [],
    [],
]
xs = [2.0, 7.0, 12.0, 15.0, 18.0, 21.0]
lines = [
    "digraph org {",
    '  graph [layout=neato, dpi=150, bgcolor="white", splines=line, fontname="Arial", pad=0.15, outputorder=edgesfirst];',
    '  node [shape=plaintext, fontname="Arial"];',
    '  edge [color="#444444", penwidth=1.1, arrowsize=0.7, dir=none];',
    "",
    f'  hotel [label={card("Organizational unit", "Гостиница Kivana", 180, 25)}, pos="10.9,7.4!"];',
    f'  director [label={card("Role", "Директор", 180, 25)}, pos="10.9,6.0!"];',
]
for (name, title), x in zip(services, xs):
    lines.append(f'  {name} [label={card("Organizational unit", title, 170, 26)}, pos="{x},4.4!"];')
for (name, title), x in zip(leaders, xs):
    lines.append(f'  {name} [label={card("Role", title, 150, 23)}, pos="{x},2.9!"];')
for branch, x in zip(children, xs):
    for (name, title), child_x in zip(branch, [x - 1.25, x + 1.25]):
        lines.append(f'  {name} [label={card("Role", title, 150, 21)}, pos="{child_x:.2f},1.0!"];')

lines.extend(["", "  hotel -> director;"])
lines.append('  root_bus [shape=point, width=0.001, label="", pos="10.9,5.25!"];')
lines.append("  director -> root_bus;")
for index, x in enumerate(xs):
    lines.append(f'  bus_{index} [shape=point, width=0.001, label="", pos="{x},5.25!"];')
    lines.append(f"  bus_{index} -> {services[index][0]};")
lines.append("  root_bus -> bus_2;")
for index in range(len(xs) - 1):
    lines.append(f"  bus_{index} -> bus_{index + 1};")
for index, ((leader, _), branch) in enumerate(zip(leaders, children)):
    lines.append(f"  {services[index][0]} -> {leader};")
    if not branch:
        continue
    x = xs[index]
    lines.append(f'  lead_bus_{index} [shape=point, width=0.001, label="", pos="{x},2.05!"];')
    lines.append(f"  {leader} -> lead_bus_{index};")
    child_xs = [x - 1.25, x + 1.25]
    for child_index, ((child, _), child_x) in enumerate(zip(branch, child_xs)):
        lines.append(
            f'  child_bus_{index}_{child_index} [shape=point, width=0.001, label="", pos="{child_x:.2f},2.05!"];'
        )
        lines.append(f"  child_bus_{index}_{child_index} -> {child};")
    lines.append(f"  lead_bus_{index} -> child_bus_{index}_0;")
    lines.append(f"  child_bus_{index}_0 -> child_bus_{index}_1;")
lines.append("}")
OUT.write_text("\n".join(lines) + "\n", encoding="utf-8")
print(OUT)
