#!/usr/bin/env python3
"""Сборка курсовой работы одной командой:  python report/build_report.py

копия «Шаблона КР» → analyze_template.py → перенос и заполнение титула из шаблона курсовой →
диаграммы → контент (BlockFactory + blocks_ext) → insert_into_doc (replace) → починка TOC →
упаковка → нормализация СТО 2026 → проверки (build/verify.py). Скриншоты снимаются отдельно: build/capture.py.
"""
import argparse
import ast
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

REPORT = Path(__file__).resolve().parent
ROOT = REPORT.parent
BUILD = REPORT / "build"
ASSETS = REPORT / "assets"
LOCAL_SKILL = ROOT / "unik-report" / "scripts"
SKILL = (Path(os.environ["UNIK_REPORT_SCRIPTS"]) if os.environ.get("UNIK_REPORT_SCRIPTS")
         else LOCAL_SKILL if LOCAL_SKILL.exists() else Path.home() / ".kimi-code" / "skills" / "unik-report" / "scripts")
TEMPLATE_KR = ROOT / "docs" / "templates" / "Шаблон КР.docx"
TEMPLATE_KURS = ROOT / "docs" / "templates" / "Шаблон Курсовой работы (НЕ ПО СТО).docx"
OUT = REPORT / "Курсовая_работа_Рубец_СТО_САФУ.docx"
OUT_ON_LOCK = REPORT / "Курсовая_работа_Рубец_СТО_САФУ_new.docx"
BACKUP = BUILD / "backup_Kursovaya_before_room_count.docx"
sys.path[:0] = [str(BUILD), str(SKILL), str(REPORT)]

import insert_into_doc  # noqa: E402
from blocks_ext import NO_INDENT, ExtBlockFactory  # noqa: E402
from build_blocks import _ppr, _run  # noqa: E402
from content import analogs, back, front, interface, part1, part2  # noqa: E402
from content.data_model import ENTITIES, ORDER  # noqa: E402
from content.references import SOURCES  # noqa: E402
from docx_post import disable_autonumbering, enable_update_fields, fix_figure_captions, fix_toc  # noqa: E402
from schema import parse_models  # noqa: E402
from title import transfer_title  # noqa: E402

STUDENT = {
    "topic": back.TOPIC,
    "fio": "Рубец Кирилл Сергеевич",
    "fio_dative": "Рубцу Кириллу Сергеевичу",
    "course": "3",
    "group": "521428",
}

FIG_ITEMS = {"fig", "fig_placeholder"}
TABLE_ITEMS = {"table", "rooms_table", "entities_table", "fields_table"}
REF_RE = re.compile(r"\{(fig|tab|ref):([\w]+)\}")


# --------------------------------------------------------------------------------------------- #
# Секреты в приложениях
# --------------------------------------------------------------------------------------------- #

SECRET_KEY = r"[A-Z0-9_]*(?:PASSWORD|SECRET|TOKEN|API_KEY|DATABASE_URL)(?!_MIN_LENGTH)[A-Z0-9_]*"


def mask_secrets(text: str, suffix: str) -> str:
    # Строки подключения с логином и паролем — в любом файле.
    text = re.sub(r"\b[a-z][a-z0-9+.-]*://[^\s'\"/@]*:[^\s'\"@]*@[^\s'\"]*", "***", text)
    if suffix in {".yml", ".yaml", ".env", ".example", ".ini"}:
        # Значения переменных-секретов в конфигурации: KEY: value / KEY=value.
        text = re.sub(rf"^(\s*-?\s*{SECRET_KEY}\s*[:=])[ \t]*\S.*$", r"\1 ***", text, flags=re.M)
    else:
        # Значения по умолчанию у os.getenv("..._PASSWORD", "литерал").
        text = re.sub(rf"(getenv\(\s*\"{SECRET_KEY}\"\s*,\s*)\"[^\"]*\"", r'\1"***"', text)
    return text


def select_code(text: str, selector: str | None) -> str:
    if selector is None:
        return text
    if selector == "script":
        match = re.search(r"<script\b[^>]*>.*?</script>", text, re.S)
        assert match, "во Vue-файле нет блока script"
        return match.group(0)
    if selector.startswith("lines:"):
        lines = text.splitlines()
        chunks = []
        for bounds in selector[6:].split(","):
            start, end = (int(v) for v in bounds.split("-"))
            assert 1 <= start <= end <= len(lines), f"некорректный диапазон {bounds}"
            chunks.append("\n".join(lines[start - 1:end]))
        return "\n\n".join(chunks)
    if selector.startswith("defs:"):
        wanted = set(selector[5:].split(","))
        tree = ast.parse(text)
        selected = []
        found = set()
        for node in tree.body:
            name = None
            if isinstance(node, (ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)):
                name = node.name
            elif isinstance(node, (ast.Assign, ast.AnnAssign)):
                targets = node.targets if isinstance(node, ast.Assign) else [node.target]
                name = next((t.id for t in targets if isinstance(t, ast.Name)), None)
            if name not in wanted:
                continue
            start = min([node.lineno] + [d.lineno for d in getattr(node, "decorator_list", [])])
            selected.append("\n".join(text.splitlines()[start - 1:node.end_lineno]))
            found.add(name)
        assert found == wanted, f"не найдены определения: {sorted(wanted - found)}"
        return "\n\n".join(selected)
    raise ValueError(f"неизвестный способ выбора кода: {selector}")


# --------------------------------------------------------------------------------------------- #
# Нумерация рисунков, таблиц и источников
# --------------------------------------------------------------------------------------------- #

def _texts(item) -> list[str]:
    kind = item[0]
    if kind == "p":
        return [item[1]]
    if kind in ("nlist", "blist"):
        return list(item[1])
    if kind == "table":
        return [c for row in item[4] for c in row]
    return []


def number(items: list) -> dict:
    """Номера по порядку появления; заодно проверка, что ссылка в тексте стоит до рисунка/таблицы."""
    nums = {"fig": {}, "tab": {}, "ref": {}}
    mentioned: set[tuple[str, str]] = set()
    next_fig = 1
    for item in items:
        if item[0] in FIG_ITEMS:
            assert ("fig", item[1]) in mentioned, f"рисунок {item[1]} не упомянут в тексте до него"
            opts = item[4] if len(item) > 4 else {}
            if "label" in opts:
                nums["fig"][item[1]] = opts["label"]
            else:
                next_fig = opts.get("number", next_fig)
                nums["fig"][item[1]] = next_fig
                next_fig += 1
        elif item[0] in TABLE_ITEMS:
            assert ("tab", item[1]) in mentioned, f"таблица {item[1]} не упомянута в тексте до неё"
            nums["tab"][item[1]] = len(nums["tab"]) + 1
        for text in _texts(item):
            for kind, key in REF_RE.findall(text):
                mentioned.add((kind, key))
                if kind == "ref" and key not in nums["ref"]:
                    assert key in SOURCES, f"нет источника {key}"
                    nums["ref"][key] = len(nums["ref"]) + 1
    missing = set(SOURCES) - set(nums["ref"])
    assert not missing, f"источники без ссылок в тексте: {sorted(missing)}"
    return nums


def resolve(text: str, nums: dict) -> str:
    def sub(m):
        kind, key = m.groups()
        if key not in nums[kind]:
            raise SystemExit(f"неизвестная ссылка {{{kind}:{key}}}")
        return str(nums[kind][key])
    return REF_RE.sub(sub, text)


# --------------------------------------------------------------------------------------------- #
# Данные для таблиц из кода
# --------------------------------------------------------------------------------------------- #

def seed_rooms() -> list[dict]:
    tree = ast.parse((ROOT / "backend" / "seed.py").read_text(encoding="utf-8"))
    node = next(n for n in tree.body if isinstance(n, ast.Assign) and getattr(n.targets[0], "id", "") == "ROOMS")
    return ast.literal_eval(node.value)


def _tables():
    by_name = {t.name: t for t in parse_models()}
    return [by_name[n] for n in ORDER]


def entities_rows() -> list[list[str]]:
    return [[ENTITIES[t.name][0], ENTITIES[t.name][1]] for t in _tables()]


def fields_rows() -> list[list[str]]:
    rows = []
    for t in _tables():
        _, _, cols = ENTITIES[t.name]
        for c in t.columns:
            desc = cols[c.name][1]
            if c.pk:
                desc += " (первичный ключ)"
            elif c.fk:
                desc += f" (внешний ключ на {c.fk.split('.')[0]})"
            # U+200B после «_»: длинные имена могут переноситься, не раздувая столбцы.
            rows.append([t.name.replace("_", "_\u200b"), c.name.replace("_", "_\u200b"), c.pg_type, c.size, desc,
                         "Да" if c.pk or c.unique else "Нет"])
    return rows


# --------------------------------------------------------------------------------------------- #
# Отрисовка элементов контента
# --------------------------------------------------------------------------------------------- #

def render(item, b: ExtBlockFactory, nums: dict) -> str:
    kind = item[0]
    if kind == "structural":
        return b.structural(item[1])
    if kind in ("h1", "h2", "h3"):
        return b.heading(int(kind[1]), item[1])
    if kind == "p":
        return b.paragraph(resolve(item[1], nums))
    if kind == "nlist":
        return b.numbered_list([resolve(t, nums) for t in item[1]])
    if kind == "blist":
        return b.bullet_list([resolve(t, nums) for t in item[1]])
    if kind == "abbreviations":
        return "".join(b.paragraph(f"{a} – {d}", no_indent=True) for a, d in item[1])
    if kind == "fig":
        opts = item[4] if len(item) > 4 else {}
        img = b.figure_image(ASSETS / item[2], width_cm=opts.get("width", 16.5), crop_ratio=opts.get("crop"),
                             max_height_cm=opts.get("max_h", 21.5))
        return img + b.figure_caption(item[3], number=nums["fig"][item[1]])
    if kind == "fig_placeholder":
        return b.figure_placeholder(item[2], height_cm=8, width_cm=16) + b.figure_caption(item[3])
    if kind == "table":
        caption, headers, rows = item[2], item[3], item[4]
        return b.data_table(caption, headers, [[resolve(c, nums) for c in r] for r in rows])
    if kind == "rooms_table":
        rows = [[r["name"], str(r["capacity"]), str(r["area"]), str(r["room_count"]),
                 f'{r["price_per_night"]:,}'.replace(",", " ")] for r in seed_rooms()]
        return b.data_table(item[2], ["Категория", "Вмести\u00adмость, чел.", "Площадь, м²", "Комнат",
                                      "Цена за ночь, руб."], rows)
    if kind == "entities_table":
        return b.data_table(item[2], ["Наимено\u00adвание сущности", "Назначение"], entities_rows())
    if kind == "fields_table":
        headers = ["Наимено\u00adвание таблицы", "Имя поля", "Тип данных", "Размер", "Описание",
                   "Уникаль\u00adность"]
        rows = fields_rows()
        bounds = (0, 20, 44, 65, 89, 108, len(rows))
        return b.table_parts(item[2], headers=headers,
                             row_parts=[rows[a:z] for a, z in zip(bounds, bounds[1:])],
                             col_widths_dxa=b.auto_widths(headers, rows), number=nums["tab"][item[1]])
    if kind == "references":
        order = sorted(nums["ref"], key=nums["ref"].get)
        return b.references([SOURCES[k] for k in order])
    raise SystemExit(f"неизвестный элемент контента: {kind}")


def render_appendices(b: ExtBlockFactory) -> str:
    out = []
    for letter, title, listings in back.APPENDICES:
        out.append(b.structural(f"ПРИЛОЖЕНИЕ {letter}"))
        out.append(b.centered("(обязательное)"))
        out.append(b.centered(title, bold=True))
        for i, (caption, rel, selector) in enumerate(listings, 1):
            path = ROOT / rel
            code = select_code(path.read_text(encoding="utf-8"), selector)
            code = mask_secrets(code, path.suffix or path.name)
            out.append(b.appendix_listing(f"{letter}.{i}", caption, code.rstrip("\n")))
    return "".join(out)


def render_self_check(b: ExtBlockFactory) -> str:
    sc = back.SELF_CHECK
    title_ppr = _ppr(style_id=b.s["body"], page_break_before=True, indent=NO_INDENT, jc="center")
    out = [f"<w:p>{title_ppr}{_run(sc['title'], '<w:rPr><w:b/></w:rPr>')}</w:p>"]
    out += [b.paragraph(p) for p in sc["paragraphs"]]
    out.append(b.paragraph(""))
    out.append(b.paragraph(sc["signature"], no_indent=True))
    hint_ppr = _ppr(style_id=b.s["body"], indent='<w:ind w:left="4253" w:firstLine="0"/>')
    out.append(f"<w:p>{hint_ppr}{_run(sc['signature_hint'], '<w:rPr><w:sz w:val=\"20\"/></w:rPr>')}</w:p>")
    return "".join(out)


def content_items() -> list:
    return (front.NORMATIVE + front.DEFINITIONS + front.INTRODUCTION
            + part1.OBJECT + analogs.ANALOGS + part1.TOOLS
            + part2.LOGICAL + part2.PHYSICAL + part2.PROJECT + interface.INTERFACE
            + back.CONCLUSION + back.REFERENCES)


# --------------------------------------------------------------------------------------------- #

def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--skip-diagrams", action="store_true", help="не перерисовывать диаграммы (взять готовые PNG)")
    args = ap.parse_args()
    env = dict(os.environ, PYTHONIOENCODING="utf-8", PYTHONUTF8="1")

    # 1. Копия «Шаблона КР», распаковка и анализ стилей.
    template = BUILD / "template.docx"
    unpacked = BUILD / "unpacked"
    shutil.copyfile(TEMPLATE_KR, template)
    shutil.rmtree(unpacked, ignore_errors=True)
    with open(BUILD / "analyze.json", "w", encoding="utf-8") as f:
        subprocess.run([sys.executable, str(SKILL / "analyze_template.py"), str(template), str(unpacked)],
                       check=True, stdout=f, env=env)
    style_map = json.loads((BUILD / "style_map.json").read_text(encoding="utf-8"))
    need = ["heading_1", "heading_2", "heading_3", "structural", "figure_body", "figure_caption", "listing_body",
            "listing_caption", "table_caption", "table_header", "bullet_list", "numbered_list",
            "references_list", "body", "toc_1", "toc_2", "toc_3"]
    absent = [r for r in need if not style_map.get(r)]
    assert not absent, f"в style_map нет ролей: {absent}"

    # 2. Титульный лист и лист задания из шаблона курсовой.
    transfer_title(TEMPLATE_KURS, unpacked, STUDENT)

    # 3. Диаграммы.
    if not args.skip_diagrams:
        import diagrams
        diagrams.render_all()

    # 4. Контент.
    b = ExtBlockFactory(style_map, unpacked)
    items = content_items()
    nums = number(items)
    xml = "".join(render(it, b, nums) for it in items) + render_appendices(b) + render_self_check(b)
    (BUILD / "content.xml").write_text(xml, encoding="utf-8")
    (BUILD / "numbers.json").write_text(json.dumps(nums, ensure_ascii=False, indent=1), encoding="utf-8")

    # 5. Вставка скриптом скилла, починка оглавления, упаковка и нормализация СТО 2026.
    insert_into_doc.insert_content(unpacked, xml, mode="replace")
    b.flush()
    fix_toc(unpacked, {style_map["toc_1"], style_map["toc_2"], style_map["toc_3"]})
    enable_update_fields(unpacked)
    disable_autonumbering(unpacked, {style_map[f"heading_{i}"] for i in (1, 2, 3)} | {style_map["listing_caption"]})
    packed = BUILD / "packed.docx"
    normalized = BUILD / "normalized.docx"
    insert_into_doc.pack_and_validate(unpacked, packed, validate=False)
    subprocess.run([sys.executable, str(SKILL / "sto2026_normalize.py"), str(packed), str(normalized)],
                   check=True, env=env)
    captions = [(nums["fig"][it[1]], it[3]) for it in items if it[0] in FIG_ITEMS]
    fix_figure_captions(normalized, style_map["figure_caption"], captions)

    result = OUT_ON_LOCK if any(REPORT.glob("~$*")) else OUT
    if result == OUT and OUT.exists() and not BACKUP.exists():
        shutil.copy2(OUT, BACKUP)
    try:
        os.replace(normalized, result)
    except PermissionError:
        result = OUT_ON_LOCK
        os.replace(normalized, result)
    if result == OUT_ON_LOCK:
        print(f"Документ открыт в Word. Результат сохранён в {result}; для финальной замены закройте Word.")

    # 6. Проверки; схемная проверка OOXML — validate_docx.py скилла, если путь к нему задан.
    import verify
    verify.run(result, nums, items)
    if os.environ.get("DOCX_VALIDATOR"):
        subprocess.run([sys.executable, os.environ["DOCX_VALIDATOR"], str(result)], check=True, env=env)


if __name__ == "__main__":
    main()
