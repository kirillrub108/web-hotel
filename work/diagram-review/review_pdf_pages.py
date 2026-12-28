from pathlib import Path

import pymupdf
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[2]
PDF = ROOT / "report" / "build" / "render" / "Курсовая_работа.pdf"
OUT = ROOT / "work" / "diagram-review"
DOC = pymupdf.open(PDF)
paths = []
for number in range(25, 34):
    path = OUT / f"report-page-{number:03d}.png"
    DOC[number - 1].get_pixmap(dpi=110).save(path)
    paths.append(path)

for group in range(3):
    selected = paths[group * 3:group * 3 + 3]
    thumbs = []
    for path in selected:
        image = Image.open(path).convert("RGB")
        image.thumbnail((650, 920))
        thumbs.append(image.copy())
    sheet = Image.new("RGB", (sum(im.width for im in thumbs) + 40, max(im.height for im in thumbs) + 55), "white")
    draw = ImageDraw.Draw(sheet)
    x = 0
    for path, image in zip(selected, thumbs):
        draw.text((x + 8, 8), path.stem, fill="black")
        sheet.paste(image, (x, 35))
        x += image.width + 20
    output = OUT / f"report-contact-{group + 1}.jpg"
    sheet.save(output, quality=90)
    print(f"{output.name}: {output.stat().st_size} bytes, {sheet.width}x{sheet.height}")
