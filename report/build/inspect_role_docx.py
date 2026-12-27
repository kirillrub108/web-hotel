from pathlib import Path
from lxml import etree

ROOT = Path(__file__).resolve().parents[1]
DOC = ROOT / "work" / "coursework_uc" / "unpacked" / "word" / "document.xml"
W = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
WP = "http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing"
A = "http://schemas.openxmlformats.org/drawingml/2006/main"
R = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
NS = {"w": W, "wp": WP, "a": A, "r": R}
root = etree.parse(str(DOC))
paragraphs = root.xpath("//w:body/w:p", namespaces=NS)
for i, p in enumerate(paragraphs):
    text = "".join(p.xpath(".//w:t/text()", namespaces=NS))
    drawings = p.xpath(".//w:drawing", namespaces=NS)
    instr = p.xpath(".//w:instrText/text()", namespaces=NS)
    if drawings or instr or i in range(179, 234):
        print(f"\nINDEX={i} TEXT={text!r} INSTR={instr!r}")
        if drawings:
            print("DRAWINGS:")
            for drawing in drawings:
                print(etree.tostring(drawing, encoding="unicode", pretty_print=True)[:4500])
        if instr or i in (222, 223, 225, 226, 228, 229, 230, 231, 232, 233, 236):
            print(etree.tostring(p, encoding="unicode", pretty_print=True))
