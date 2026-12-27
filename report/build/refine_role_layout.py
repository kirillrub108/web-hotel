"""Уточняет пагинацию шести ДВИ и старт продолжения нумерации рисунков."""
from copy import deepcopy
from pathlib import Path
from lxml import etree

ROOT = Path(__file__).resolve().parents[1]
WORD = ROOT / "work" / "coursework_uc" / "unpacked" / "word"
W = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
W14 = "http://schemas.microsoft.com/office/word/2010/wordml"
NS = {"w": W, "w14": W14}
q = lambda name: f"{{{W}}}{name}"

DOC = WORD / "document.xml"
NUM = WORD / "numbering.xml"
doc = etree.parse(str(DOC))
for para_id in ("61AECE4D", "426BF6A5", "70EB787D", "03F51731", "33A462AF", "8C000001"):
    matches = doc.xpath(f"//w:p[@w14:paraId='{para_id}']", namespaces=NS)
    assert len(matches) == 1, (para_id, len(matches))
    props = matches[0].find(q("pPr"))
    page_break = props.find(q("pageBreakBefore"))
    if page_break is not None:
        props.remove(page_break)

numbering = etree.parse(str(NUM))
root = numbering.getroot()
num41 = root.xpath("./w:num[@w:numId='41']", namespaces=NS)[0]
for override in num41.findall(q("lvlOverride")):
    num41.remove(override)
source = root.xpath("./w:abstractNum[@w:abstractNumId='29']", namespaces=NS)[0]
abstract = deepcopy(source)
new_id = max(int(x) for x in root.xpath("./w:abstractNum/@w:abstractNumId", namespaces=NS)) + 1
abstract.set(q("abstractNumId"), str(new_id))
nsid = abstract.find(q("nsid"))
if nsid is not None:
    nsid.set(q("val"), "7A7A7A41")
start = abstract.find(f"{q('lvl')}/{q('start')}")
assert start is not None
start.set(q("val"), "12")
first_num = root.find(q("num"))
root.insert(root.index(first_num), abstract)
num41.find(q("abstractNumId")).set(q("val"), str(new_id))

doc.write(str(DOC), encoding="UTF-8", xml_declaration=True, standalone=True)
numbering.write(str(NUM), encoding="UTF-8", xml_declaration=True, standalone=True)
print(f"Пагинация уточнена; рисунок 12 использует abstractNum {new_id} с начальным значением 12.")
