import json
import zipfile
from pathlib import Path

import fitz
import win32com.client
from docx import Document
from PIL import Image, ImageDraw, ImageStat

from speech_content import SLIDES

ROOT = Path(__file__).resolve().parents[2]
WORK = ROOT / "work/presentation"
PPTX = ROOT / "docs/defense/Презентация_Kivana_Рубец.pptx"
DOCX = ROOT / "docs/defense/Доклад_Kivana_Рубец.docx"
SLIDE_DIR = WORK / "rendered_slides"
DOC_DIR = WORK / "rendered_doc"
SLIDE_DIR.mkdir(parents=True, exist_ok=True)
DOC_DIR.mkdir(parents=True, exist_ok=True)


def contact_sheet(paths, target, columns, thumb_size):
    rows = (len(paths) + columns - 1) // columns
    label_height = 28
    sheet = Image.new("RGB", (columns * thumb_size[0], rows * (thumb_size[1] + label_height)), "#D9E1DC")
    draw = ImageDraw.Draw(sheet)
    for index, path in enumerate(paths):
        image = Image.open(path).convert("RGB")
        image.thumbnail(thumb_size)
        x = (index % columns) * thumb_size[0] + (thumb_size[0] - image.width) // 2
        y = (index // columns) * (thumb_size[1] + label_height)
        sheet.paste(image, (x, y))
        draw.text((index % columns * thumb_size[0] + 8, y + thumb_size[1] + 5), path.stem, fill="#1E2925")
    sheet.save(target, quality=92)


powerpoint = win32com.client.gencache.EnsureDispatch("PowerPoint.Application")
presentation = powerpoint.Presentations.Open(str(PPTX), -1, 0, 0)
try:
    assert presentation.Slides.Count == len(SLIDES)
    media_shapes = 0
    slide_paths = []
    effects = []
    for slide in presentation.Slides:
        click_groups = sum(effect.Timing.TriggerType == 1 for effect in slide.TimeLine.MainSequence)
        expected = sum(step["kind"] in ("reveal", "video") for step in SLIDES[slide.SlideIndex - 1]["steps"])
        assert click_groups == expected
        assert slide.SlideShowTransition.EntryEffect == 3849
        effects.append({"slide": slide.SlideIndex, "click_groups": click_groups, "animation_effects": slide.TimeLine.MainSequence.Count})
        for shape in slide.Shapes:
            if shape.Type == 13:
                crop = (shape.PictureFormat.CropLeft, shape.PictureFormat.CropRight,
                        shape.PictureFormat.CropTop, shape.PictureFormat.CropBottom)
                assert all(abs(value) < 0.01 for value in crop), (slide.SlideIndex, shape.Name, crop)
            if shape.Type == 16:
                media_shapes += 1
                assert shape.Left == 0 and shape.Top == 0 and shape.Width == 960 and shape.Height == 540
        target = SLIDE_DIR / f"slide_{slide.SlideIndex:02d}.png"
        slide.Export(str(target), "PNG", 1600, 900)
        image = Image.open(target).convert("L")
        assert ImageStat.Stat(image).stddev[0] > 8, f"Пустой слайд {slide.SlideIndex}"
        slide_paths.append(target)
    assert media_shapes == 3, media_shapes
    contact_sheet(slide_paths, WORK / "slides_contact_sheet.jpg", 4, (400, 225))
finally:
    presentation.Close()
    powerpoint.Quit()

with zipfile.ZipFile(PPTX) as package:
    names = package.namelist()
    videos = [name for name in names if name.startswith("ppt/media/") and name.lower().endswith(".mp4")]
    assert len(videos) == 3, videos
    for number in range(1, len(SLIDES) + 1):
        xml = package.read(f"ppt/slides/slide{number}.xml").decode("utf-8")
        assert "<p:transition" in xml and "<p:timing" in xml, number


word = win32com.client.gencache.EnsureDispatch("Word.Application")
word.Visible = 0
try:
    document = word.Documents.Open(str(DOCX), ReadOnly=True)
    pdf = DOC_DIR / "speech.pdf"
    document.ExportAsFixedFormat(str(pdf), 17)
    document.Close(False)
finally:
    word.Quit()

pdf = fitz.open(DOC_DIR / "speech.pdf")
doc_paths = []
for index, page in enumerate(pdf):
    target = DOC_DIR / f"page_{index + 1:02d}.png"
    page.get_pixmap(matrix=fitz.Matrix(1.25, 1.25), alpha=False).save(target)
    doc_paths.append(target)
contact_sheet(doc_paths, DOC_DIR / "doc_contact_sheet.jpg", 4, (330, 467))

text_document = Document(DOCX)
click_lines = [p.text for p in text_document.paragraphs if p.text.startswith("КЛИК")]
expected_clicks = sum(len(slide["steps"]) for slide in SLIDES)
assert len(click_lines) == expected_clicks, (len(click_lines), expected_clicks)
full_text = "\n".join(p.text for p in text_document.paragraphs)
for marker in ("TODO", "PLACEHOLDER", "уточняется", "слайд по отчёту", "видео с рабочего сайта", "слайдов:"):
    assert marker not in full_text, marker

summary = {
    "slides": len(SLIDES),
    "slide_effects": effects,
    "embedded_media_shapes": media_shapes,
    "embedded_mp4": videos,
    "docx_pages": len(doc_paths),
    "click_lines": len(click_lines),
    "pptx_bytes": PPTX.stat().st_size,
    "docx_bytes": DOCX.stat().st_size,
}
(WORK / "validation_summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
print(json.dumps(summary, ensure_ascii=False, indent=2))
