import shutil, sys, json
from pathlib import Path
import pymupdf
import win32com.client

src = Path(sys.argv[1]).resolve()
out_dir = Path(sys.argv[2]).resolve()
out_dir.mkdir(parents=True, exist_ok=True)
update_toc = '--update-toc' in sys.argv
copy_path = out_dir / '_word_copy.docx'
shutil.copyfile(src, copy_path)
pdf_path = out_dir / 'render.pdf'

word = win32com.client.DispatchEx("Word.Application")
word.Visible = False
word.DisplayAlerts = 0
try:
    doc = word.Documents.Open(str(copy_path), ReadOnly=True, AddToRecentFiles=False)
    doc.Fields.Update()
    if update_toc:
        for toc in doc.TablesOfContents:
            toc.Update()
    pages_word = doc.ComputeStatistics(2)  # wdStatisticPages
    # Export with pagination repaginated
    doc.Repaginate()
    pages_word2 = doc.ComputeStatistics(2)
    doc.ExportAsFixedFormat(str(pdf_path), 17)
    doc.Close(SaveChanges=0)
finally:
    word.Quit()

pdf = pymupdf.open(pdf_path)
info = {"pages_word_before": pages_word, "pages_word_repag": pages_word2, "pages_pdf": len(pdf), "page_texts": []}
for i, page in enumerate(pdf, 1):
    txt = page.get_text("text")
    info["page_texts"].append(txt)
(out_dir / 'pages_text.json').write_text(json.dumps(info, ensure_ascii=False, indent=1), encoding='utf-8')
print(json.dumps({k: v for k, v in info.items() if k != 'page_texts'}))
