from pathlib import Path
import shutil

import win32com.client

root = Path(__file__).resolve().parents[2]
source = root / "report" / "Курсовая_работа_Рубец_СТО_САФУ.docx"
target = root / "report" / "build" / "render" / "_toc_updated.docx"
target.parent.mkdir(parents=True, exist_ok=True)
shutil.copyfile(source, target)

word = win32com.client.DispatchEx("Word.Application")
word.Visible = False
word.DisplayAlerts = 0
try:
    doc = word.Documents.Open(str(target), ReadOnly=False, AddToRecentFiles=False)
    doc.Fields.Update()
    for toc in doc.TablesOfContents:
        toc.Update()
    doc.Fields.Update()
    doc.Save()
    print(f"Оглавлений: {doc.TablesOfContents.Count}")
    print(f"Страниц после обновления: {doc.ComputeStatistics(2)}")
    doc.Close(SaveChanges=0)
finally:
    word.Quit()

print(target)
