import sys
import zipfile
from pathlib import Path
from lxml import etree

source = Path(sys.argv[1])
target = Path(sys.argv[2])
assets = Path("report/assets/diagrams")
backup = Path("work/diagrams_fix/original_backup.docx")
W = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
A = "http://schemas.openxmlformats.org/drawingml/2006/main"
R = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
PR = "http://schemas.openxmlformats.org/package/2006/relationships"
NS = {"w": W, "a": A, "r": R, "pr": PR}
models = {1:"01_org_chart.png",4:"02_ie_logical.png",5:"03_db_schema.png",6:"04_deployment.png",7:"05_uc_general.png",8:"06_uc_booking.png",9:"08_act_booking.png",10:"09_act_auth.png",11:"10_act_admin.png"}
with zipfile.ZipFile(backup) as z:
    original = {n: z.read(f"word/media/image{n}.png") for n in list(range(2, 4)) + list(range(13, 47))}
with zipfile.ZipFile(source) as zin:
    document = etree.fromstring(zin.read("word/document.xml"))
    rels = etree.fromstring(zin.read("word/_rels/document.xml.rels"))
    targets = {rel.get("Id"): rel.get("Target") for rel in rels}
    replacements = {}
    used_targets = set()
    paragraphs = document.xpath("/w:document/w:body/w:p[.//a:blip]", namespaces=NS)
    if len(paragraphs) != 45:
        raise RuntimeError(f"expected 45 drawings, got {len(paragraphs)}")
    for order, paragraph in enumerate(paragraphs, 1):
        rid = paragraph.xpath(".//a:blip/@r:embed", namespaces=NS)[0]
        target_name = "word/" + targets[rid]
        used_targets.add(target_name)
        if order in models:
            replacements[target_name] = (assets / models[order]).read_bytes()
        elif order in {2, 3}:
            replacements[target_name] = original[order]
        else:
            replacements[target_name] = original[order + 1]
    with zipfile.ZipFile(target, "w") as zout:
        for info in zin.infolist():
            name = info.filename
            if name == "word/media/image9.png" and name not in used_targets:
                continue
            data = replacements.get(name, zin.read(name))
            if name == "word/_rels/document.xml.rels":
                for rel in list(rels):
                    if rel.get("Target") == "media/image9.png" and "word/media/image9.png" not in used_targets:
                        rels.remove(rel)
                data = etree.tostring(rels, encoding="UTF-8", xml_declaration=True, standalone=True)
            zout.writestr(info, data)
print(f"media restored by drawing order: {target}")
