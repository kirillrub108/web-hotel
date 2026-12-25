"""Сборка итогового DOCX из рабочей копии с сохранением структуры исходного пакета."""
from pathlib import Path
from zipfile import ZipFile

WORK = Path(r"C:/Users/Kirill/Desktop/web-hotel/report/work_coursework_audit")
BASELINE = WORK / "baseline.docx"
UNPACKED = WORK / "unpacked"
OUTPUT = WORK.parent / "Курсовая_работа_Рубец_СТО_САФУ_проверено.docx"

with ZipFile(BASELINE) as source:
    names = [item.filename for item in source.infolist() if not item.is_dir()]
    disk_names = [p.relative_to(UNPACKED).as_posix() for p in UNPACKED.rglob("*") if p.is_file()]
    assert set(names) == set(disk_names), (set(names) - set(disk_names), set(disk_names) - set(names))
    with ZipFile(OUTPUT, "w") as target:
        for info in source.infolist():
            if info.is_dir():
                data = source.read(info.filename)
            else:
                data = (UNPACKED / info.filename).read_bytes()
            target.writestr(info, data)

print(OUTPUT)
print(f"Размер: {OUTPUT.stat().st_size} байт")
