from __future__ import annotations

from hashlib import sha256
from pathlib import Path
from zipfile import ZipFile

from lxml import etree

ROOT = Path(__file__).resolve().parents[2]
DOCX = ROOT / "report" / "Курсовая_работа_Рубец_СТО_САФУ_компактные_диаграммы.docx"
DIAGRAMS = ROOT / "report" / "assets" / "diagrams"

NS = {
    "w": "http://schemas.openxmlformats.org/wordprocessingml/2006/main",
    "w14": "http://schemas.microsoft.com/office/word/2010/wordml",
    "r": "http://schemas.openxmlformats.org/officeDocument/2006/relationships",
    "a": "http://schemas.openxmlformats.org/drawingml/2006/main",
    "wp": "http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing",
}

IMAGES = {
    "rId17": ("image7.png", "05_uc_general.png"),
    "rId18": ("image8.png", "06_uc_booking.png"),
    "rId61": ("image46.png", "05a_uc_visitor.png"),
    "rId62": ("image47.png", "05b_uc_guest.png"),
    "rId63": ("image48.png", "05c_uc_admin.png"),
}

with ZipFile(DOCX) as archive:
    document = etree.fromstring(archive.read("word/document.xml"))
    for rid, (media_name, source_name) in IMAGES.items():
        packed = archive.read(f"word/media/{media_name}")
        source = (DIAGRAMS / source_name).read_bytes()
        assert sha256(packed).digest() == sha256(source).digest(), source_name
        blips = document.xpath(f'.//a:blip[@r:embed="{rid}"]', namespaces=NS)
        assert len(blips) == 1, rid
        drawing = blips[0]
        while drawing is not None and drawing.tag != f"{{{NS['w']}}}drawing":
            drawing = drawing.getparent()
        assert drawing is not None, rid
        extents = drawing.xpath(".//wp:extent", namespaces=NS)
        assert len(extents) == 1, rid
        cx, cy = int(extents[0].get("cx")), int(extents[0].get("cy"))
        from PIL import Image
        with Image.open(DIAGRAMS / source_name) as image:
            expected_ratio = image.width / image.height
        assert abs(cx / cy - expected_ratio) < 0.0001, (source_name, cx, cy)
        print(f"OK {source_name}: hash, relationship, aspect ratio")

text = "\n".join(document.xpath(".//w:t/text()", namespaces=NS))
assert "Браузер → Nuxt/Nitro → FastAPI → PostgreSQL 16 → БД Kivana" in text
assert "Пользовательские роли не обращаются напрямую к API, СУБД или базе данных." in text
assert "Повторяющиеся линии от каждого овала к каждому техническому участнику не строятся." in text
assert "характерные ассоциации системных актёров" not in text
print("OK explanations: common browser-first request path, no stale wording")
print(f"FINAL AUDIT OK: {DOCX.name}; {DOCX.stat().st_size} bytes")
