from hashlib import sha256
from pathlib import Path
import re
from zipfile import ZipFile

from lxml import etree
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
WORK = ROOT / "work" / "uc_org_fix"
REPORT = WORK / "report.docx"
BASELINE = WORK / "before_role_expansion.docx"

NS = {
    "w": "http://schemas.openxmlformats.org/wordprocessingml/2006/main",
    "w14": "http://schemas.microsoft.com/office/word/2010/wordml",
    "wp": "http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing",
    "a": "http://schemas.openxmlformats.org/drawingml/2006/main",
    "r": "http://schemas.openxmlformats.org/officeDocument/2006/relationships",
}
W = f"{{{NS['w']}}}"
W14 = f"{{{NS['w14']}}}"


def read_xml(package, member="word/document.xml"):
    with ZipFile(package) as archive:
        return etree.fromstring(archive.read(member))


def para_text(paragraph):
    return "".join(paragraph.xpath(".//w:t/text()", namespaces=NS))


def break_signature(root):
    signature = []
    for paragraph in root.xpath("//w:p", namespaces=NS):
        para_id = paragraph.get(W14 + "paraId")
        for br in paragraph.xpath(".//w:br[@w:type='page']", namespaces=NS):
            signature.append((para_id, "page", br.get(W + "type")))
        for _ in paragraph.xpath(".//w:lastRenderedPageBreak", namespaces=NS):
            signature.append((para_id, "lastRenderedPageBreak", None))
        sect_pr = paragraph.find("w:pPr/w:sectPr", NS)
        if sect_pr is not None:
            signature.append((para_id, "sectPr", etree.tostring(sect_pr, method="c14n")))
    body_sect_pr = root.find("w:body/w:sectPr", NS)
    if body_sect_pr is not None:
        signature.append(("body", "sectPr", etree.tostring(body_sect_pr, method="c14n")))
    return signature


baseline = read_xml(BASELINE)
report = read_xml(REPORT)
assert break_signature(baseline) == break_signature(report), "Page/section break structure changed"
print(f"Break structure unchanged: {len(break_signature(report))} markers")

with ZipFile(REPORT) as archive:
    styles = etree.fromstring(archive.read("word/styles.xml"))
caption_style = styles.xpath("//w:style[@w:styleId='a3']", namespaces=NS)[0]
style_num_id = caption_style.xpath("string(w:pPr/w:numPr/w:numId/@w:val)", namespaces=NS)
style_level = caption_style.xpath("string(w:pPr/w:numPr/w:ilvl/@w:val)", namespaces=NS) or "0"
assert style_num_id == "11" and style_level == "0", (style_num_id, style_level)
captions = report.xpath("//w:p[w:pPr/w:pStyle[@w:val='a3']]", namespaces=NS)
assert len(captions) == 48, f"Expected 48 figure captions, got {len(captions)}"
for caption in captions:
    text = para_text(caption).strip()
    num_id = caption.xpath("string(w:pPr/w:numPr/w:numId/@w:val)", namespaces=NS) or style_num_id
    level = caption.xpath("string(w:pPr/w:numPr/w:ilvl/@w:val)", namespaces=NS) or style_level
    assert num_id == "11" and level == "0", (text, num_id, level)
    assert not re.match(r"^Рисунок\s+\d+", text, re.IGNORECASE), text
print(f"Figure captions inherit automatic list 11, level 0 from style a3: {len(captions)}; no manual double numbers")

all_text = "\n".join(para_text(p) for p in report.xpath("//w:p", namespaces=NS))
for para_id, required in {
    "34561BE8": ["рисунке\u00a01", "Organizational unit", "Role", "светло-серым разделителем"],
    "310A69F2": ["рисунках\u00a07–8", "рисунках\u00a09–11", "Graphviz [6]", "PlantUML [23]", "UML [24]"],
    "4F064C04": ["рисунок\u00a07", "рисунках\u00a09–11", "двенадцать укрупнённых", "PostgreSQL", "Nuxt/Nitro", "FastAPI"],
    "3F9F1789": ["рисунок\u00a09"],
    "3164216A": ["рисунок\u00a010"],
    "466719CC": ["рисунок\u00a011"],
    "757F5ADC": ["рисунок\u00a08", "«include»", "«extend»", "рисунок\u00a012", "рисунке\u00a014"],
    "29BCE366": ["рисунках\u00a012–14"],
    "69E1ACD0": ["рисунке\u00a015"],
}.items():
    paragraph = report.xpath(f"//w:p[@w14:paraId='{para_id}']", namespaces=NS)
    assert len(paragraph) == 1, para_id
    text = para_text(paragraph[0])
    for snippet in required:
        assert snippet in text, (para_id, snippet)
assert "Детальные ролевые диаграммы на рисунках\u00a09–11" in all_text
assert "Техническая легенда напоминает состав среды размещения" in all_text
assert "рисунок\u00a048" in all_text
print("Updated paragraphs contain the required figure references and explanations")

ai_patterns = [r"ChatGPT", r"OpenAI", r"Kimi", r"нейросет", r"искусственн", r"(?<![А-Яа-яA-Za-z])ИИ(?![А-Яа-яA-Za-z])"]
for pattern in ai_patterns:
    assert not re.search(pattern, all_text, re.IGNORECASE), pattern
print("No AI/authorship mentions found")

image_map = {
    "word/media/image1.png": ROOT / "report/assets/diagrams/01_org_chart.png",
    "word/media/image7.png": ROOT / "report/assets/diagrams/05_uc_general.png",
    "word/media/image8.png": ROOT / "report/assets/diagrams/06_uc_booking.png",
    "word/media/image46.png": ROOT / "report/assets/diagrams/05a_uc_visitor.png",
    "word/media/image47.png": ROOT / "report/assets/diagrams/05b_uc_guest.png",
    "word/media/image48.png": ROOT / "report/assets/diagrams/05c_uc_admin.png",
}
with ZipFile(REPORT) as archive:
    for member, source in image_map.items():
        packaged = archive.read(member)
        original = source.read_bytes()
        assert sha256(packaged).digest() == sha256(original).digest(), member
        print(f"PNG identical: {member} ({len(packaged)} bytes)")

expected_extents = {
    "66795DC2": ("5940000", "2079085"),
    "01FE22CC": ("5760000", "4594039"),
    "31CD9F7C": ("5760000", "3538286"),
}
for para_id, (cx, cy) in expected_extents.items():
    paragraph = report.xpath(f"//w:p[@w14:paraId='{para_id}']", namespaces=NS)[0]
    extents = paragraph.xpath(".//wp:extent | .//a:xfrm/a:ext", namespaces=NS)
    assert len(extents) == 2, para_id
    assert all(e.get("cx") == cx and e.get("cy") == cy for e in extents), para_id
print("Existing drawing dimensions match the source PNG aspect ratios")

for rid, source in {
    "rId61": ROOT / "report/assets/diagrams/05a_uc_visitor.png",
    "rId62": ROOT / "report/assets/diagrams/05b_uc_guest.png",
    "rId63": ROOT / "report/assets/diagrams/05c_uc_admin.png",
}.items():
    paragraphs = report.xpath(f"//w:p[.//a:blip[@r:embed='{rid}']]", namespaces=NS)
    assert len(paragraphs) == 1, (rid, len(paragraphs))
    extents = paragraphs[0].xpath(".//wp:extent | .//a:xfrm/a:ext", namespaces=NS)
    assert len(extents) == 2, rid
    with Image.open(source) as image:
        expected_cy = round(5040000 * image.height / image.width)
    assert all(e.get("cx") == "5040000" and e.get("cy") == str(expected_cy) for e in extents), rid
    print(f"Role drawing {rid} dimensions: 5040000x{expected_cy} EMU")

print("AUDIT PASSED")
