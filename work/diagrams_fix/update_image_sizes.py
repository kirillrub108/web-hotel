import struct
import sys
import zipfile
from pathlib import Path
from lxml import etree

source = Path(sys.argv[1])
target = Path(sys.argv[2])
assets = Path("report/assets/diagrams")
W = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
A = "http://schemas.openxmlformats.org/drawingml/2006/main"
WP = "http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing"
NS = {"w": W, "a": A, "wp": WP}
models = {1:("01_org_chart.png",7.5),4:("02_ie_logical.png",20),5:("03_db_schema.png",19),6:("04_deployment.png",10),7:("05_uc_general.png",17),8:("06_uc_booking.png",12),9:("08_act_booking.png",19),10:("09_act_auth.png",19),11:("10_act_admin.png",18)}
with zipfile.ZipFile(source) as zin:
    root = etree.fromstring(zin.read("word/document.xml"))
    paragraphs = root.xpath("/w:document/w:body/w:p[.//a:blip]", namespaces=NS)
    for order, (filename, max_height) in models.items():
        data = (assets / filename).read_bytes()
        width_px, height_px = struct.unpack(">II", data[16:24])
        width = min(16.5, max_height * width_px / height_px)
        height = width * height_px / width_px
        cx, cy = round(width * 360000), round(height * 360000)
        for extent in paragraphs[order - 1].xpath(".//wp:extent | .//a:xfrm/a:ext", namespaces=NS):
            extent.set("cx", str(cx))
            extent.set("cy", str(cy))
    updated = etree.tostring(root, encoding="UTF-8", xml_declaration=True, standalone=True)
    with zipfile.ZipFile(target, "w") as zout:
        for info in zin.infolist():
            zout.writestr(info, updated if info.filename == "word/document.xml" else zin.read(info.filename))
print(f"image sizes updated: {target}")
