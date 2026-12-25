"""Сверка листингов проверяемого DOCX с текущими исходниками проекта."""
from pathlib import Path
import difflib
import re
import sys

from docx import Document
from docx.oxml.ns import qn
from docx.table import Table
from docx.text.paragraph import Paragraph

WORK = Path(r"C:/Users/Kirill/Desktop/web-hotel/report/work_coursework_audit")
PROJECT = Path(r"C:/Users/Kirill/Desktop/web-hotel")
docx_path = Path(sys.argv[1]) if len(sys.argv) > 1 else WORK / "baseline.docx"
doc = Document(docx_path)
blocks = []
for child in doc.element.body.iterchildren():
    if child.tag == qn("w:p"):
        blocks.append(Paragraph(child, doc))
    elif child.tag == qn("w:tbl"):
        blocks.append(Table(child, doc))

results = []
matched = 0
for index, block in enumerate(blocks):
    if not isinstance(block, Paragraph) or not re.match(r"^Листинг [А-Д]\.\d+\.", block.text):
        continue
    caption = block.text
    match = re.search(r"Содержимое файла\s+(.+)$", caption)
    if match:
        relative = match.group(1).strip()
    else:
        match = re.search(r"\((frontend/[^)]+)\)", caption)
        relative = match.group(1) if match else None
    table = next((item for item in blocks[index + 1:] if isinstance(item, Table)), None)
    if not table:
        continue
    listing = "\n".join(p.text for cell in table._cells for p in cell.paragraphs).replace("\r\n", "\n").rstrip("\n")
    source_path = PROJECT / relative if relative else None
    if source_path is None or not source_path.is_file():
        results.append(f"FAIL {caption}: источник не найден: {relative}")
        continue
    source = source_path.read_text(encoding="utf-8").replace("\r\n", "\n").rstrip("\n")
    listing_lines = listing.splitlines()
    source_lines = source.splitlines()
    exact = listing == source
    redacted = (
        len(listing_lines) == len(source_lines)
        and all(
            actual == expected
            or (actual.endswith((": ***", "= ***")) and expected.startswith(actual[:-3].rstrip()))
            or (actual.strip() == '"***",' and '://' in expected)
            for actual, expected in zip(listing_lines, source_lines)
        )
    )
    ok = exact or redacted
    matched += int(ok)
    results.append(
        f"{'OK' if ok else 'FAIL'} {caption}: {relative}; "
        f"строк {len(listing_lines)}/{len(source_lines)}; точное совпадение={exact}; редакция секретов={redacted and not exact}"
    )
    if not ok:
        results.append("\n".join(list(difflib.unified_diff(
            source_lines, listing_lines, fromfile="project", tofile="document", n=2
        ))[:80]))

summary = f"Совпало листингов: {matched}; всего проверено: {len([r for r in results if r.startswith(('OK ', 'FAIL '))])}"
output = summary + "\n" + "\n".join(results) + "\n"
(WORK / "listing_compare.txt").write_text(output, encoding="utf-8")
print(output)
if matched != 28:
    raise SystemExit(1)
