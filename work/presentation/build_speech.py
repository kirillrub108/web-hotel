import json
import re
from pathlib import Path

from docx import Document
from docx.enum.table import WD_CELL_VERTICAL_ALIGNMENT, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

from speech_content import SLIDES

ROOT = Path(__file__).resolve().parents[2]
WORK = ROOT / "work/presentation"
OUTPUT = ROOT / "docs/defense/Доклад_Kivana_Рубец.docx"
DURATIONS = json.loads((WORK / "media/durations.json").read_text(encoding="utf-8"))

GREEN = "235A47"
MINT = "E8F1EB"
GRAY = "5B6561"


def clock(seconds):
    seconds = int(round(seconds))
    return f"{seconds // 60}:{seconds % 60:02d}"


def slide_seconds(slide):
    return slide["seconds"] + (DURATIONS[slide["video"]] if "video" in slide else 0)


def set_cell_shading(cell, fill):
    properties = cell._tc.get_or_add_tcPr()
    shading = OxmlElement("w:shd")
    shading.set(qn("w:val"), "clear")
    shading.set(qn("w:fill"), fill)
    properties.append(shading)


def set_cell_margins(cell, top=90, start=110, bottom=90, end=110):
    properties = cell._tc.get_or_add_tcPr()
    margins = OxmlElement("w:tcMar")
    for name, value in (("top", top), ("start", start), ("bottom", bottom), ("end", end)):
        node = OxmlElement(f"w:{name}")
        node.set(qn("w:w"), str(value))
        node.set(qn("w:type"), "dxa")
        margins.append(node)
    properties.append(margins)


def add_page_number(paragraph):
    paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = paragraph.add_run()
    begin = OxmlElement("w:fldChar")
    begin.set(qn("w:fldCharType"), "begin")
    instruction = OxmlElement("w:instrText")
    instruction.set(qn("xml:space"), "preserve")
    instruction.text = " PAGE "
    end = OxmlElement("w:fldChar")
    end.set(qn("w:fldCharType"), "end")
    run._r.extend((begin, instruction, end))


def style_run(run, size=11, bold=False, color="1E2925"):
    run.font.name = "Times New Roman"
    run._element.get_or_add_rPr().rFonts.set(qn("w:eastAsia"), "Times New Roman")
    run.font.size = Pt(size)
    run.bold = bold
    run.font.color.rgb = RGBColor.from_string(color)


def add_text(document, text, *, bold=False, size=11, color="1E2925", align=None, before=0, after=5):
    paragraph = document.add_paragraph()
    paragraph.paragraph_format.space_before = Pt(before)
    paragraph.paragraph_format.space_after = Pt(after)
    paragraph.paragraph_format.line_spacing = 1.12
    if align is not None:
        paragraph.alignment = align
    style_run(paragraph.add_run(text), size=size, bold=bold, color=color)
    return paragraph


def add_heading(document, text, level=1):
    paragraph = document.add_heading(level=level)
    paragraph.paragraph_format.space_before = Pt(12 if level == 1 else 8)
    paragraph.paragraph_format.space_after = Pt(6)
    style_run(paragraph.add_run(text), size=16 if level == 1 else 13, bold=True, color=GREEN)
    return paragraph


def build():
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    document = Document()
    section = document.sections[0]
    section.top_margin = Cm(1.6)
    section.bottom_margin = Cm(1.5)
    section.left_margin = Cm(1.8)
    section.right_margin = Cm(1.5)

    normal = document.styles["Normal"]
    normal.font.name = "Times New Roman"
    normal._element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")
    normal.font.size = Pt(11)

    header = section.header.paragraphs[0]
    header.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    style_run(header.add_run("Kivana · доклад к защите курсовой работы"), size=9, color=GRAY)
    add_page_number(section.footer.paragraphs[0])

    add_text(document, "КУРСОВАЯ РАБОТА", bold=True, size=12, color=GREEN, align=WD_ALIGN_PARAGRAPH.CENTER, before=52, after=14)
    add_text(document, "Доклад к презентации\n«Разработка web-приложения гостиницы»", bold=True, size=22, align=WD_ALIGN_PARAGRAPH.CENTER, after=18)
    add_text(document, "Рубец Кирилл Сергеевич · группа 521428", size=13, align=WD_ALIGN_PARAGRAPH.CENTER, after=6)
    add_text(document, "Руководитель: Водовозова Юлия Александровна", size=12, align=WD_ALIGN_PARAGRAPH.CENTER, after=28)
    total = sum(slide_seconds(slide) for slide in SLIDES)
    video_total = sum(DURATIONS.values())
    add_text(document, f"Расчётный хронометраж: {clock(total)} · видео: {clock(video_total)} · слайдов: {len(SLIDES)}", bold=True, size=13, color=GREEN, align=WD_ALIGN_PARAGRAPH.CENTER, after=28)
    add_text(document, "Правила показа", bold=True, size=12, color=GREEN, after=6)
    for text in (
        "Каждая строка «КЛИК» — одно действие мышью: переход, появление элементов или запуск видео.",
        "На всех слайдах используется переход «Выцветание»; элементы появляются с эффектом «Выцветание».",
        "Видео встроено в PPTX и воспроизводится без звука. Во время ролика сохраняется пауза в речи.",
        "Хронометраж рассчитан для спокойного темпа; не читать служебные источники в нижней строке слайдов.",
    ):
        add_text(document, text, size=11, after=4)

    document.add_page_break()
    add_heading(document, "Сводный тайминг", 1)
    table = document.add_table(rows=1, cols=4)
    table.style = "Table Grid"
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    widths = (Cm(1.0), Cm(4.1), Cm(10.3), Cm(2.0))
    headers = ("№", "Раздел", "Слайд", "Время")
    for index, (cell, text) in enumerate(zip(table.rows[0].cells, headers)):
        cell.width = widths[index]
        set_cell_shading(cell, GREEN)
        set_cell_margins(cell)
        cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
        paragraph = cell.paragraphs[0]
        style_run(paragraph.add_run(text), size=10, bold=True, color="FFFFFF")
    for slide in SLIDES:
        cells = table.add_row().cells
        values = (str(slide["number"]), slide["section"], slide["title"], clock(slide_seconds(slide)))
        for index, (cell, text) in enumerate(zip(cells, values)):
            cell.width = widths[index]
            set_cell_margins(cell)
            cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
            if slide["number"] % 2 == 0:
                set_cell_shading(cell, "F3F7F4")
            style_run(cell.paragraphs[0].add_run(text), size=9, bold=index == 0, color=GREEN if index == 0 else "1E2925")
    add_text(document, f"Итого: {clock(total)}. Из них видеодемонстрации — {clock(video_total)}.", bold=True, size=11, color=GREEN, before=8)

    document.add_page_break()
    add_heading(document, "Полный текст доклада и команды показа", 1)
    for slide in SLIDES:
        add_heading(document, f"Слайд {slide['number']}. {slide['title']}", 2)
        add_text(document, f"{slide['section']} · ориентировочно {clock(slide_seconds(slide))}", size=9, color=GRAY, after=6)
        for step in slide["steps"]:
            paragraph = document.add_paragraph()
            paragraph.paragraph_format.space_before = Pt(4)
            paragraph.paragraph_format.space_after = Pt(2)
            paragraph.paragraph_format.keep_with_next = True
            style_run(paragraph.add_run("КЛИК"), size=11, bold=True, color=GREEN)
            style_run(paragraph.add_run(f" — {step['action']}"), size=10, bold=True, color=GREEN)
            if step["kind"] == "video":
                set_cell = OxmlElement("w:shd")
                set_cell.set(qn("w:val"), "clear")
                set_cell.set(qn("w:fill"), MINT)
                paragraph._p.get_or_add_pPr().append(set_cell)
                duration = DURATIONS[slide["video"]]
                add_text(document, f"Видео идёт {duration:.1f} с. {step['say']}", size=11, color=GRAY, after=6)
            elif step["say"]:
                add_text(document, step["say"], size=11, after=6)
        add_text(document, f"Источник: {slide['source']}", size=8, color=GRAY, after=8)

    document.core_properties.title = "Доклад к презентации «Разработка web-приложения гостиницы»"
    document.core_properties.author = "Рубец Кирилл Сергеевич"
    document.core_properties.subject = "Защита курсовой работы, 10–12 минут"
    document.save(OUTPUT)

    spoken = " ".join(step["say"] for slide in SLIDES for step in slide["steps"] if step["kind"] != "video")
    words = re.findall(r"[A-Za-zА-Яа-яЁё0-9_]+", spoken)
    clicks = sum(len(slide["steps"]) for slide in SLIDES)
    print(f"DOCX: {OUTPUT}")
    print(f"Slides: {len(SLIDES)}; clicks: {clicks}; spoken words: {len(words)}")
    print(f"Estimated total: {clock(total)}; embedded video: {clock(video_total)}")


if __name__ == "__main__":
    build()
