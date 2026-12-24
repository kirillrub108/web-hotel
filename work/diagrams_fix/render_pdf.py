import sys
from pathlib import Path
import pymupdf
from PIL import Image, ImageDraw

pdf_path = Path(sys.argv[1])
out = Path(sys.argv[2])
out.mkdir(parents=True, exist_ok=True)
doc = pymupdf.open(pdf_path)
thumbs = []
for index, page in enumerate(doc):
    pix = page.get_pixmap(dpi=120, alpha=False)
    target = out / f"page-{index + 1:02d}.png"
    pix.save(target)
    image = Image.open(target).convert("RGB")
    image.thumbnail((280, 396))
    tile = Image.new("RGB", (300, 430), "white")
    tile.paste(image, ((300 - image.width) // 2, 22))
    ImageDraw.Draw(tile).text((12, 5), f"Page {index + 1}", fill="black")
    thumbs.append(tile)
cols = 4
rows = (len(thumbs) + cols - 1) // cols
sheet = Image.new("RGB", (cols * 300, rows * 430), "#dddddd")
for i, tile in enumerate(thumbs):
    sheet.paste(tile, ((i % cols) * 300, (i // cols) * 430))
sheet.save(out / "contact-sheet.png")
print(f"pages={len(doc)} contact_sheet={out / 'contact-sheet.png'}")
