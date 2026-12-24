import json
import re
import sys
import zipfile
from pathlib import Path
from lxml import etree

W = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
A = "http://schemas.openxmlformats.org/drawingml/2006/main"
R = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
PR = "http://schemas.openxmlformats.org/package/2006/relationships"
V = "urn:schemas-microsoft-com:vml"
NS = {"w": W, "a": A, "r": R, "pr": PR, "v": V}


def text(el):
    return "".join(el.xpath(".//w:t/text()", namespaces=NS)).strip()


def inspect(path):
    with zipfile.ZipFile(path) as z:
        root = etree.fromstring(z.read("word/document.xml"))
        relroot = etree.fromstring(z.read("word/_rels/document.xml.rels"))
        rels = {r.get("Id"): r.get("Target") for r in relroot}
        blocks = root.xpath("/w:document/w:body/*", namespaces=NS)
        texts = [text(b) for b in blocks]
        rows = []
        for i, block in enumerate(blocks):
            embeds = block.xpath(".//a:blip/@r:embed | .//v:imagedata/@r:id", namespaces=NS)
            if not embeds:
                continue
            prev = next((texts[j] for j in range(i - 1, -1, -1) if texts[j]), "")
            next_text = next((texts[j] for j in range(i + 1, len(blocks)) if texts[j]), "")
            style = block.xpath("string(./w:pPr/w:pStyle/@w:val)", namespaces=NS)
            for rid in embeds:
                rows.append({"order": len(rows) + 1, "block": i, "rid": rid,
                             "target": rels.get(rid), "style": style,
                             "previous": prev, "paragraph": texts[i], "next": next_text})
        return rows, rels


def main():
    current, reference, out = map(Path, sys.argv[1:4])
    current_rows, _ = inspect(current)
    ref_rows, _ = inspect(reference)
    (out / "current_images.json").write_text(json.dumps(current_rows, ensure_ascii=False, indent=2), encoding="utf-8")
    (out / "reference_images.json").write_text(json.dumps(ref_rows, ensure_ascii=False, indent=2), encoding="utf-8")
    wanted = {1, 2, 3, 4, 8, 9, 10, 11}
    extracted = []
    with zipfile.ZipFile(reference) as z:
        for row in ref_rows:
            m = re.match(r"Рисунок\s+(\d+)\b", row["next"])
            if not m or int(m.group(1)) not in wanted:
                continue
            number = int(m.group(1))
            target = row["target"]
            data = z.read("word/" + target)
            suffix = Path(target).suffix
            dest = out / "ref" / f"fig{number:02d}{suffix}"
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_bytes(data)
            extracted.append({"figure": number, "file": str(dest), "caption": row["next"]})
    (out / "ref" / "mapping.json").write_text(json.dumps(extracted, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"current images: {len(current_rows)}; reference images: {len(ref_rows)}")
    for row in current_rows:
        print(f"CURRENT {row['order']:02d} {row['target']} | {row['next']}")
    for row in extracted:
        print(f"REF {row['figure']:02d} {Path(row['file']).name} | {row['caption']}")


if __name__ == "__main__":
    main()
