from pathlib import Path
import pymupdf

root = Path("ПИС/Материалы")
out = Path("work/diagrams_fix/mu")
out.mkdir(parents=True, exist_ok=True)
jobs = [
    ("МУ КР _группа 521928_.pdf", "kr", range(3, 5), []),
    ("МУ ЛР 1-4 СиТ ПИС _часть 1.pdf", "part1", list(range(3, 6)) + list(range(20, 25)), [5, 22, 23, 24]),
    ("МУ ЛР 5-8 СиТ ПИС _часть 2.pdf", "part2", list(range(8, 17)) + list(range(19, 25)) + list(range(39, 41)) + list(range(44, 61)), [14, 15, 16, 59, 60]),
]
for filename, prefix, text_pages, image_pages in jobs:
    doc = pymupdf.open(root / filename)
    chunks = []
    for number in text_pages:
        chunks.append(f"\n===== PDF PAGE {number} =====\n" + doc[number - 1].get_text())
    (out / f"{prefix}_selected.txt").write_text("".join(chunks), encoding="utf-8")
    for number in image_pages:
        pix = doc[number - 1].get_pixmap(dpi=120, alpha=False)
        pix.save(out / f"{prefix}_page_{number:02d}.png")
    print(prefix, "pages", len(doc), "text", len(text_pages), "images", image_pages)
