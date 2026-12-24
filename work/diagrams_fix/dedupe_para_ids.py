from pathlib import Path
from lxml import etree

path = Path("work/diagrams_fix/edit/unpacked/word/document.xml")
W14 = "http://schemas.microsoft.com/office/word/2010/wordml"
parser = etree.XMLParser(remove_blank_text=False)
tree = etree.parse(str(path), parser)
seen = set()
next_id = 0x6A000001
changed = 0
for p in tree.getroot().iter():
    attr = f"{{{W14}}}paraId"
    value = p.get(attr)
    if value is None:
        continue
    if value not in seen:
        seen.add(value)
        continue
    while f"{next_id:08X}" in seen:
        next_id += 1
    value = f"{next_id:08X}"
    next_id += 1
    p.set(attr, value)
    seen.add(value)
    changed += 1
if changed:
    tree.write(str(path), encoding="UTF-8", xml_declaration=True, standalone="yes")
print(f"deduplicated={changed}")
