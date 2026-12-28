from pathlib import Path
import re
import docx

from docx.oxml.ns import qn

root = Path(__file__).resolve().parents[2]
path = root / "report" / "Курсовая_работа_Рубец_СТО_САФУ.docx"
doc = docx.Document(path)
paragraphs = ["".join(t.text or "" for t in node.iter(qn("w:t"))) for node in doc.element.body.iter(qn("w:p"))]
print(f"DOCX: {path.name}; paragraphs={len(paragraphs)}; images={len(doc.inline_shapes)}")
for text in paragraphs:
    text = text.strip()
    if "рисун" in text.lower():
        print(text)

print("SAMPLE:", [text.strip() for text in paragraphs if text.strip()][:20])
