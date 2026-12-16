from pathlib import Path
from lxml import etree

DOC = Path(r"C:/Users/Kirill/Desktop/web-hotel/report/work_org_chart/unpacked/word/document.xml")
NS = {
    "w": "http://schemas.openxmlformats.org/wordprocessingml/2006/main",
    "w14": "http://schemas.microsoft.com/office/word/2010/wordml",
    "wp": "http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing",
    "a": "http://schemas.openxmlformats.org/drawingml/2006/main",
    "pic": "http://schemas.openxmlformats.org/drawingml/2006/picture",
}
W14_ID = f"{{{NS['w14']}}}paraId"
parser = etree.XMLParser(remove_blank_text=False)

# Согласование описания с исправленной схемой
tree = etree.parse(str(DOC), parser)
paragraphs = tree.xpath("//w:p[@w14:paraId='3669484A']", namespaces=NS)
assert len(paragraphs) == 1, f"Ожидался один абзац, найдено: {len(paragraphs)}"
text_nodes = paragraphs[0].xpath(".//w:t", namespaces=NS)
assert len(text_nodes) == 1, f"Ожидался один текстовый узел, найдено: {len(text_nodes)}"
old = text_nodes[0].text
assert old and "массажист проводит SPA-программы" in old
text_nodes[0].text = (
    "Техническая служба обеспечивает работоспособность инженерных систем здания: "
    "инженер обслуживает оборудование номеров. SPA-службу представляет массажист, "
    "который проводит SPA-программы. Бухгалтерия, которую представляет главный "
    "бухгалтер, ведёт учёт оплат за проживание и услуги."
)
tree.write(str(DOC), xml_declaration=True, encoding="UTF-8", standalone=True)

# Сохранение пропорций нового изображения при прежней ширине 16,5 см
tree = etree.parse(str(DOC), parser)
paragraphs = tree.xpath("//w:p[@w14:paraId='7B836F2C']", namespaces=NS)
assert len(paragraphs) == 1
extents = paragraphs[0].xpath(".//wp:extent | .//pic:spPr/a:xfrm/a:ext", namespaces=NS)
assert len(extents) == 2, f"Ожидалось два узла размеров, найдено: {len(extents)}"
for extent in extents:
    assert extent.get("cx") == "5940000"
    extent.set("cy", "2508000")
tree.write(str(DOC), xml_declaration=True, encoding="UTF-8", standalone=True)
print("Текст и размеры рисунка обновлены")
