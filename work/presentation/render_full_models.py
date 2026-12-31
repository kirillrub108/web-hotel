from html import escape
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "work/presentation/diagrams"
OUT.mkdir(parents=True, exist_ok=True)
sys.path.insert(0, str(ROOT / "report/build"))
sys.path.insert(0, str(ROOT / "report"))
from schema import parse_models
from content.data_model import ENTITIES, ORDER

W, H = 3200, 1600
COL_W, COL_GAP, ROW_H, TITLE_H = 740, 50, 36, 46
COLUMNS = [
    ["sessions", "email_tokens", "booking_events"],
    ["bookings", "housekeeping_tasks"],
    ["rooms", "promos", "service_orders"],
    ["hotels", "services", "users"],
]
TABLES = {table.name: table for table in parse_models()}
assert {name for column in COLUMNS for name in column} == set(ORDER)


def table_positions():
    positions = {}
    for column_index, names in enumerate(COLUMNS):
        x = 40 + column_index * (COL_W + COL_GAP)
        y = 20
        for name in names:
            height = TITLE_H + len(TABLES[name].columns) * ROW_H
            positions[name] = {"x": x, "y": y, "w": COL_W, "h": height, "column": column_index}
            y += height + 20
        assert y <= H, (names, y)
    return positions


def table_svg(name, position, logical):
    table = TABLES[name]
    entity_title = ENTITIES[name][0] if logical else name
    x, y, w = position["x"], position["y"], position["w"]
    parts = [
        f'<rect x="{x}" y="{y}" width="{w}" height="{position["h"]}" fill="#FFFFFF" stroke="#34443D" stroke-width="2"/>',
        f'<rect x="{x}" y="{y}" width="{w}" height="{TITLE_H}" fill="#E7ECE9" stroke="#34443D" stroke-width="2"/>',
        f'<text x="{x + w / 2}" y="{y + 34}" text-anchor="middle" font-size="32" font-weight="700" fill="#183B30">{escape(entity_title)}</text>',
    ]
    for index, column in enumerate(table.columns):
        cy = y + TITLE_H + index * ROW_H
        key = "PK" if column.pk else ("FK" if column.fk else ("AK" if column.unique else ""))
        if logical:
            label = ENTITIES[name][2][column.name][0]
            mark = "*" if not column.nullable or column.pk else " "
            parts.append(f'<text x="{x + 14}" y="{cy + 29}" font-size="30" fill="#202925">{mark} {escape(label)}{(" &lt;&lt;" + key + "&gt;&gt;") if key else ""}</text>')
        else:
            field_key = "PK " if column.pk else ("FK " if column.fk else ("UQ " if column.unique else ""))
            suffix = "[]" if column.pg_type.endswith("[]") else ""
            base = column.pg_type.removesuffix("[]")
            field_type = base + (f"({column.size})" if column.size.isdigit() else "") + suffix
            null = "" if column.nullable or column.pk else " NN"
            parts.append(f'<text x="{x + 14}" y="{cy + 29}" font-size="26" fill="#202925">{escape(field_key + column.name)}</text>')
            parts.append(f'<text x="{x + w - 14}" y="{cy + 29}" text-anchor="end" font-size="24" fill="#202925">{escape(field_type + null)}</text>')
        if index:
            parts.append(f'<line x1="{x}" y1="{cy}" x2="{x + w}" y2="{cy}" stroke="#C5CFCA" stroke-width="1"/>')
    return "".join(parts)


def relation_svg(child, parent, positions, relation_index):
    c, p = positions[child], positions[parent]
    cy = c["y"] + c["h"] / 2
    py = p["y"] + p["h"] / 2
    if c["column"] == p["column"]:
        offset = 14 + relation_index % 4 * 8
        start_x = c["x"]
        end_x = p["x"]
        route_x = c["x"] - offset
        points = [(start_x, cy), (route_x, cy), (route_x, py), (end_x, py)]
        label_x, label_y = route_x + 5, (cy + py) / 2
    else:
        if c["column"] < p["column"]:
            start_x, end_x = c["x"] + c["w"], p["x"]
        else:
            start_x, end_x = c["x"], p["x"] + p["w"]
        route_x = (start_x + end_x) / 2
        points = [(start_x, cy), (route_x, cy), (route_x, py), (end_x, py)]
        label_x, label_y = route_x - 22, (cy + py) / 2 - 8
    path = " ".join(f"{x},{y}" for x, y in points)
    parent_nullable = next(column for column in TABLES[child].columns if column.fk and column.fk.startswith(parent + ".")).nullable
    marker = "|o" if parent_nullable else "||"
    return (
        f'<polyline points="{path}" fill="none" stroke="#596B63" stroke-width="2"/>'
        f'<text x="{label_x}" y="{label_y}" font-size="18" fill="#596B63">{marker}--o{{</text>'
    )


def render(logical):
    positions = table_positions()
    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">',
        '<rect width="100%" height="100%" fill="#FFFFFF"/>',
        '<g font-family="Arial, sans-serif">',
    ]
    for name, position in positions.items():
        parts.append(table_svg(name, position, logical))
    relation_index = 0
    for child in ORDER:
        for column in TABLES[child].columns:
            if column.fk:
                parts.append(relation_svg(child, column.fk.split(".")[0], positions, relation_index))
                relation_index += 1
    parts.append("</g></svg>")
    name = "02_ie_full" if logical else "03_db_full"
    svg_path = OUT / f"{name}.svg"
    svg_path.write_text("".join(parts), encoding="utf-8")
    return svg_path


paths = [render(True), render(False)]
subprocess.run(["node", str(ROOT / "work/presentation/render_svg.mjs"), *map(str, paths)], check=True)
print("Rendered full IE and physical models:", *map(str, paths), sep="\n")
