import re
from pathlib import Path
from lxml import etree

path = Path("work/diagrams_fix/edit/unpacked/word/document.xml")
W = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
NS = {"w": W}
parser = etree.XMLParser(remove_blank_text=False)
tree = etree.parse(str(path), parser)
body = tree.getroot().find(f"{{{W}}}body")
pattern = re.compile(r"(рисунок\s+)(\d+)")
changed = 0
in_interface = False
for p in body.xpath("./w:p", namespaces=NS):
    texts = p.xpath(".//w:t", namespaces=NS)
    full = "".join(t.text or "" for t in texts)
    if full.startswith("2.4 Описание разработанного интерфейса"):
        in_interface = True
        continue
    if full == "Заключение":
        in_interface = False
    if not in_interface or not pattern.search(full):
        continue
    updated = pattern.sub(lambda m: m.group(1) + str(int(m.group(2)) - 1)
                          if 13 <= int(m.group(2)) <= 46 else m.group(0), full)
    ppr = p.find(f"{{{W}}}pPr")
    template_run = p.find(f"{{{W}}}r")
    rpr = template_run.find(f"{{{W}}}rPr") if template_run is not None else None
    for child in list(p):
        if child is not ppr:
            p.remove(child)
    run = etree.SubElement(p, f"{{{W}}}r")
    if rpr is not None:
        import copy
        run.append(copy.deepcopy(rpr))
    t = etree.SubElement(run, f"{{{W}}}t")
    t.text = updated
    changed += 1
if changed:
    tree.write(str(path), encoding="UTF-8", xml_declaration=True, standalone="yes")
print(f"nominative references fixed={changed}")
