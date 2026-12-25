from pathlib import Path

import pypdfium2 as pdfium

ROOT = Path(r"C:\Users\Kirill\Desktop\web-hotel")
JOBS = [
    (ROOT / "ПИС/Материалы/МУ ЛР 5-8 СиТ ПИС _часть 2.pdf", [13, 14], "uc_method"),
    (ROOT / "ПИС/Материалы/МУ ЛР 1-4 СиТ ПИС _часть 1.pdf", [3, 5], "org_method"),
]
OUT = ROOT / "work/uc_org_fix"
for path, pages, prefix in JOBS:
    doc = pdfium.PdfDocument(str(path))
    for page_number in pages:
        page = doc[page_number - 1]
        image = page.render(scale=1.5).to_pil()
        target = OUT / f"{prefix}_page_{page_number}.png"
        image.save(target, optimize=True)
        print(target, target.stat().st_size)
