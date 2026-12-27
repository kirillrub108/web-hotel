"""Контрольная проверка итогового DOCX после вставки ролевых ДВИ."""
from io import BytesIO
from pathlib import Path
from zipfile import ZipFile
import hashlib
import sys
from lxml import etree
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
DOCX = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "Курсовая_работа_Рубец_СТО_САФУ_ДВИ_по_ролям.docx"
DIAGRAMS = ROOT / "assets" / "diagrams"
W = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
WP = "http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing"
A = "http://schemas.openxmlformats.org/drawingml/2006/main"
R = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
NS = {"w": W, "wp": WP, "a": A, "r": R}

media = {
    "rId17": ("image7.png", "07a_uc_visitor_interface.png"),
    "rId19": ("image9.png", "07b_uc_guest_interface.png"),
    "rId20": ("image10.png", "07c_uc_admin_interface.png"),
    "rId18": ("image8.png", "08a_booking_visitor.png"),
    "rId21": ("image11.png", "08b_booking_guest.png"),
    "rId64": ("image49.png", "08c_booking_admin.png"),
}
expected_captions = (
    "Рисунок 7а. Диаграмма вариантов использования роли «Посетитель»",
    "Рисунок 7б. Диаграмма вариантов использования роли «Гость»",
    "Рисунок 7в. Диаграмма вариантов использования роли «Администратор»",
    "Рисунок 8а. Получение доступа к варианту использования «Бронирование номера» посетителем",
    "Рисунок 8б. Декомпозиция варианта использования «Бронирование номера» для гостя",
    "Рисунок 8в. Декомпозиция варианта использования «Бронирование номера» для администратора",
)
with ZipFile(DOCX) as z:
    document = etree.fromstring(z.read("word/document.xml"))
    numbering = etree.fromstring(z.read("word/numbering.xml"))
    settings = etree.fromstring(z.read("word/settings.xml"))
    all_text = "\n".join(document.xpath("//w:t/text()", namespaces=NS))
    for caption in expected_captions:
        assert caption in all_text, caption
    for stale in (
        "Общая диаграмма вариантов использования web-приложения",
        "Общий путь обращения для всех ВИ",
        "общий путь обращения для всех вариантов использования",
        "рисунках 9–11",
        "рисунках\xa09–11",
        "отдельными подписанными связями",
    ):
        assert stale not in all_text, stale
    actual_order = []
    drawing_by_rid = {}
    for p in document.xpath("//w:body/w:p", namespaces=NS):
        rids = p.xpath(".//a:blip/@r:embed", namespaces=NS)
        if rids and rids[0] in media:
            actual_order.append(rids[0])
            drawing_by_rid[rids[0]] = p
    assert actual_order == list(media), actual_order
    for rid, (target, source_name) in media.items():
        packed = z.read(f"word/media/{target}")
        source = (DIAGRAMS / source_name).read_bytes()
        assert hashlib.sha256(packed).digest() == hashlib.sha256(source).digest(), target
        with Image.open(BytesIO(packed)) as im:
            pixel_ratio = im.width / im.height
        extent = drawing_by_rid[rid].xpath(".//wp:extent", namespaces=NS)[0]
        shown_ratio = int(extent.get("cx")) / int(extent.get("cy"))
        assert abs(pixel_ratio - shown_ratio) < 0.0001, (rid, pixel_ratio, shown_ratio)
    start = numbering.xpath("./w:abstractNum[@w:abstractNumId='32']/w:lvl[@w:ilvl='0']/w:start/@w:val", namespaces=NS)
    assert start == ["12"], start
    num41 = numbering.xpath("./w:num[@w:numId='41']/w:abstractNumId/@w:val", namespaces=NS)
    assert num41 == ["32"], num41
    update = settings.xpath("./w:updateFields/@w:val", namespaces=NS)
    assert update == ["true"], update
print(f"Итог проверен: {DOCX.name}; {DOCX.stat().st_size} байт; 6 изображений, порядок и хэши верны; пропорции сохранены; продолжение с рисунка 12 задано.")
