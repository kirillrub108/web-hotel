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
COL_W, COL_GAP, ROW_H, TITLE_H = 480, 280, 28, 38
COLUMNS = [
    ["hotels", "sessions", "email_tokens"],
    ["users", "booking_events"],
    ["promos", "bookings", "service_orders"],
    ["rooms", "housekeeping_tasks", "services"],
]
TABLE_Y = {
    "hotels": 30,
    "sessions": 520,
    "email_tokens": 800,
    "users": 502,
    "booking_events": 1000,
    "promos": 30,
    "bookings": 502,
    "service_orders": 1216,
    "rooms": 502,
    "housekeeping_tasks": 940,
    "services": 1280,
}
TABLES = {table.name: table for table in parse_models()}
assert {name for column in COLUMNS for name in column} == set(ORDER)
assert set(TABLE_Y) == set(ORDER)


def table_positions():
    positions = {}
    for column_index, names in enumerate(COLUMNS):
        x = 220 + column_index * (COL_W + COL_GAP)
        for name in names:
            y = TABLE_Y[name]
            height = TITLE_H + len(TABLES[name].columns) * ROW_H
            assert y + height <= H, (name, y + height)
            positions[name] = {"x": x, "y": y, "w": COL_W, "h": height, "column": column_index}
    return positions


def table_svg(name, position, logical):
    table = TABLES[name]
    entity_title = ENTITIES[name][0] if logical else name
    x, y, w = position["x"], position["y"], position["w"]
    parts = [
        f'<rect x="{x}" y="{y}" width="{w}" height="{position["h"]}" fill="#FFFFFF" stroke="#34443D" stroke-width="2"/>',
        f'<rect x="{x}" y="{y}" width="{w}" height="{TITLE_H}" fill="#E7ECE9" stroke="#34443D" stroke-width="2"/>',
        f'<text x="{x + w / 2}" y="{y + 29}" text-anchor="middle" font-size="26" font-weight="700" fill="#183B30">{escape(entity_title)}</text>',
    ]
    for index, column in enumerate(table.columns):
        cy = y + TITLE_H + index * ROW_H
        key = "PK" if column.pk else ("FK" if column.fk else ("AK" if column.unique else ""))
        if logical:
            label = ENTITIES[name][2][column.name][0]
            mark = "*" if not column.nullable or column.pk else " "
            parts.append(f'<text x="{x + 14}" y="{cy + 23}" font-size="24" fill="#202925">{mark} {escape(label)}{(" &lt;&lt;" + key + "&gt;&gt;") if key else ""}</text>')
        else:
            field_key = "PK " if column.pk else ("FK " if column.fk else ("UQ " if column.unique else ""))
            suffix = "[]" if column.pg_type.endswith("[]") else ""
            base = column.pg_type.removesuffix("[]")
            field_type = base + (f"({column.size})" if column.size.isdigit() else "") + suffix
            null = "" if column.nullable or column.pk else " NN"
            parts.append(f'<text x="{x + 14}" y="{cy + 23}" font-size="22" fill="#202925">{escape(field_key + column.name)}</text>')
            parts.append(f'<text x="{x + w - 14}" y="{cy + 23}" text-anchor="end" font-size="20" fill="#202925">{escape(field_type + null)}</text>')
        if index:
            parts.append(f'<line x1="{x}" y1="{cy}" x2="{x + w}" y2="{cy}" stroke="#C5CFCA" stroke-width="1"/>')
    return "".join(parts)


PARENT_ANCHORS = {
    ("promos", "users"): 0.15,
    ("promos", "rooms"): 0.15,
}


def crosses_rect(start, end, rect):
    x1, y1 = start
    x2, y2 = end
    if x1 == x2:
        if not rect["x"] < x1 < rect["x"] + rect["w"]:
            return False
        low, high = sorted((y1, y2))
        return max(low, rect["y"]) < min(high, rect["y"] + rect["h"])
    if not rect["y"] < y1 < rect["y"] + rect["h"]:
        return False
    low, high = sorted((x1, x2))
    return max(low, rect["x"]) < min(high, rect["x"] + rect["w"])


def relation_svg(child, parent, positions):
    c, p = positions[child], positions[parent]
    cy = c["y"] + c["h"] / 2
    py = p["y"] + p["h"] * PARENT_ANCHORS.get((child, parent), 0.5)
    label_anchor = "middle"
    if c["column"] == p["column"]:
        x = c["x"] + c["w"] / 2
        if c["y"] > p["y"]:
            start_y, end_y = c["y"], p["y"] + p["h"]
        else:
            start_y, end_y = c["y"] + c["h"], p["y"]
        points = [(x, start_y), (x, end_y)]
        label_x, label_y = x + 16, (start_y + end_y) / 2 + 7
        label_anchor = "start"
        vertical_label = False
    else:
        if c["column"] < p["column"]:
            start_x, end_x = c["x"] + c["w"], p["x"]
        else:
            start_x, end_x = c["x"], p["x"] + p["w"]
        overlap_top = max(c["y"], p["y"])
        overlap_bottom = min(c["y"] + c["h"], p["y"] + p["h"])
        if overlap_top < overlap_bottom:
            y = (overlap_top + overlap_bottom) / 2
            points = [(start_x, y), (end_x, y)]
            label_x, label_y = (start_x + end_x) / 2, y - 10
            vertical_label = False
        else:
            route_x = (start_x + end_x) / 2
            points = [(start_x, cy), (route_x, cy), (route_x, py), (end_x, py)]
            label_x, label_y = route_x + 18, (cy + py) / 2
            vertical_label = True
    for name, rect in positions.items():
        if name in (child, parent):
            continue
        for start, end in zip(points, points[1:]):
            assert not crosses_rect(start, end, rect), (child, parent, name, start, end)
    path = " ".join(f"{x},{y}" for x, y in points)
    foreign_key = next(column for column in TABLES[child].columns if column.fk and column.fk.startswith(parent + "."))
    marker = "|o" if foreign_key.nullable else "||"
    rotation = f' transform="rotate(-90 {label_x} {label_y})"' if vertical_label else ""
    markup = (
        f'<polyline points="{path}" fill="none" stroke="#34443D" stroke-width="3"/>'
        f'<text x="{label_x}" y="{label_y}" font-size="22" text-anchor="{label_anchor}" fill="#183B30"{rotation}>{marker}--o{{  {foreign_key.name}</text>'
    )
    return markup, points


def segments_intersect(first, second):
    (x1, y1), (x2, y2) = first
    (x3, y3), (x4, y4) = second
    if x1 == x2 and x3 == x4:
        return x1 == x3 and max(min(y1, y2), min(y3, y4)) <= min(max(y1, y2), max(y3, y4))
    if y1 == y2 and y3 == y4:
        return y1 == y3 and max(min(x1, x2), min(x3, x4)) <= min(max(x1, x2), max(x3, x4))
    if y1 == y2:
        return segments_intersect(second, first)
    return min(x3, x4) <= x1 <= max(x3, x4) and min(y1, y2) <= y3 <= max(y1, y2)


def render(logical):
    positions = table_positions()
    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">',
        '<rect width="100%" height="100%" fill="#FFFFFF"/>',
        '<g font-family="Arial, sans-serif">',
    ]
    for name, position in positions.items():
        parts.append(table_svg(name, position, logical))
    relations = []
    for child in ORDER:
        for column in TABLES[child].columns:
            if column.fk:
                parent = column.fk.split(".")[0]
                markup, points = relation_svg(child, parent, positions)
                parts.append(markup)
                relations.append((child, parent, points))
    assert len(relations) == 13, len(relations)
    for index, (child, parent, points) in enumerate(relations):
        for other_child, other_parent, other_points in relations[index + 1:]:
            for first in zip(points, points[1:]):
                for second in zip(other_points, other_points[1:]):
                    assert not segments_intersect(first, second), (child, parent, other_child, other_parent, first, second)
    parts.append("</g></svg>")
    name = "02_ie_full" if logical else "03_db_full"
    svg_path = OUT / f"{name}.svg"
    svg_path.write_text("".join(parts), encoding="utf-8")
    print(f"{name}: {len(positions)} entities, {len(relations)} relations, no intersections")
    return svg_path


paths = [render(True), render(False)]
subprocess.run(["node", str(ROOT / "work/presentation/render_svg.mjs"), *map(str, paths)], check=True)
print("Rendered full IE and physical models:", *map(str, paths), sep="\n")
