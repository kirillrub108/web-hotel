import copy
from pathlib import Path
from lxml import etree

path = Path("work/diagrams_fix/edit/unpacked/word/document.xml")
W = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
W14 = "http://schemas.microsoft.com/office/word/2010/wordml"
NS = {"w": W, "w14": W14}
parser = etree.XMLParser(remove_blank_text=False)
tree = etree.parse(str(path), parser)
root = tree.getroot()
body = root.find(f"{{{W}}}body")
body_ppr = etree.Element(f"{{{W}}}pPr")
etree.SubElement(body_ppr, f"{{{W}}}pStyle").set(f"{{{W}}}val", "a5*")
for p in body.xpath("./w:p", namespaces=NS):
    text = "".join(p.xpath(".//w:t/text()", namespaces=NS))
    if text.startswith("Для декомпозиции выбран центральный процесс"):
        p.replace(p.find(f"{{{W}}}pPr"), copy.deepcopy(body_ppr))
        break
else:
    raise RuntimeError("decomposition paragraph not found")
tree.write(str(path), encoding="UTF-8", xml_declaration=True, standalone="yes")
print("decomposition paragraph style fixed")
