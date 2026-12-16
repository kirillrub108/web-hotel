from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(r"C:/Users/Kirill/Desktop/web-hotel")
OUTS = [
    ROOT / "report/work_org_chart/unpacked/word/media/report_1769187828_01_org_chart.png",
    ROOT / "report/assets/diagrams/01_org_chart.png",
]
DOT = ROOT / "report/assets/diagrams/01_org_chart.dot"

W, H, S = 1800, 760, 2
img = Image.new("RGB", (W * S, H * S), "white")
d = ImageDraw.Draw(img)
FONT_PATH = Path(r"C:/Windows/Fonts/arial.ttf")
if not FONT_PATH.exists():
    FONT_PATH = Path(r"C:/Windows/Fonts/segoeui.ttf")

def font(size=24):
    return ImageFont.truetype(str(FONT_PATH), size * S)

F = font(24)
LINE = "#333333"
FILL = "#FFF2CC"

def pts(points):
    return [(round(x * S), round(y * S)) for x, y in points]

def line(points, width=2):
    d.line(pts(points), fill=LINE, width=width * S, joint="curve")

def text_center(box, text, f=F):
    x1, y1, x2, y2 = box
    bbox = d.multiline_textbbox((0, 0), text, font=f, spacing=4 * S, align="center")
    tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
    x = ((x1 + x2) * S - tw) / 2 - bbox[0]
    y = ((y1 + y2) * S - th) / 2 - bbox[1]
    d.multiline_text((x, y), text, font=f, fill="#111111", spacing=4 * S, align="center")

def box(cx, y1, y2, width, text):
    b = (cx - width / 2, y1, cx + width / 2, y2)
    d.rectangle(pts([(b[0], b[1]), (b[2], b[3])]), fill="white", outline=LINE, width=2 * S)
    text_center(b, text)

def ellipse(cx, y1, y2, width, text, double=False):
    b = (cx - width / 2, y1, cx + width / 2, y2)
    d.ellipse(pts([(b[0], b[1]), (b[2], b[3])]), fill=FILL, outline=LINE, width=2 * S)
    if double:
        d.ellipse(pts([(b[0] + 7, b[1] + 7), (b[2] - 7, b[3] - 7)]), outline=LINE, width=2 * S)
    text_center(b, text)

# Должности и подразделения
hotel = (900, 10, 130, 460)
director = (900, 195, 272, 270)
services = {
    "front": (220, 340, 445, 320, "Служба приёма\nи размещения"),
    "house": (580, 340, 445, 300, "Хозяйственная\nслужба"),
    "food": (880, 340, 445, 180, "Служба\nпитания"),
    "spa": (1095, 340, 445, 180, "SPA-служба"),
    "tech": (1340, 340, 445, 250, "Техническая\nслужба"),
    "acc": (1620, 340, 445, 250, "Бухгалтерия"),
}
heads = {
    "front": (220, 510, 590, 200, "Старший\nадминистратор"),
    "house": (580, 510, 590, 180, "Кастелянша"),
    "food": (880, 510, 590, 180, "Шеф-повар"),
    "spa": (1095, 510, 590, 170, "Массажист"),
    "tech": (1340, 510, 590, 160, "Инженер"),
    "acc": (1620, 510, 590, 180, "Главный\nбухгалтер"),
}
children = {
    "front_adm": (115, 655, 735, 210, "Администратор\nстойки приёма"),
    "driver": (335, 655, 735, 150, "Водитель"),
    "maid": (535, 655, 735, 160, "Горничная"),
    "laundry": (735, 655, 735, 170, "Оператор\nпрачечной"),
    "cook": (920, 655, 735, 120, "Повар"),
    "waiter": (1085, 655, 735, 130, "Официант"),
}

# Соединительные линии сначала, чтобы они не перекрывали узлы
line([(900, 130), (900, 195)])
line([(220, 233), (1620, 233)])
for cx, y1, y2, width, label in services.values():
    line([(cx, 233), (cx, y1)])
for key in services:
    scx = services[key][0]
    hcx, hy1 = heads[key][0], heads[key][1]
    line([(scx, services[key][2]), (scx, (services[key][2] + hy1) / 2), (hcx, (services[key][2] + hy1) / 2), (hcx, hy1)])
for parent, child_keys in {
    "front": ("front_adm", "driver"),
    "house": ("maid", "laundry"),
    "food": ("cook", "waiter"),
}.items():
    pcx = heads[parent][0]
    py2 = heads[parent][2]
    xs = [children[k][0] for k in child_keys]
    line([(pcx, py2), (pcx, 622)])
    line([(min(xs), 622), (max(xs), 622)])
    for key in child_keys:
        cx = children[key][0]
        line([(cx, 622), (cx, children[key][1])])

ellipse(*hotel[:3], hotel[3], "Гостиница Kivana", double=True)
box(*director[:3], director[3], "Директор")
for values in services.values():
    ellipse(*values[:4], values[4])
for values in heads.values():
    box(*values[:4], values[4])
for values in children.values():
    box(*values[:4], values[4])

img = img.resize((W, H), Image.Resampling.LANCZOS)
for out in OUTS:
    out.parent.mkdir(parents=True, exist_ok=True)
    img.save(out, format="PNG", optimize=True)

# Обновляем исходник Graphviz, чтобы схема и его описание совпадали
text = DOT.read_text(encoding="utf-8")
if '  spa   [label=' not in text:
    text = text.replace(
        '  food  [label="Служба\\nпитания", shape=ellipse, fillcolor="#FFF2CC"];\n',
        '  food  [label="Служба\\nпитания", shape=ellipse, fillcolor="#FFF2CC"];\n'
        '  spa   [label="SPA-служба", shape=ellipse, fillcolor="#FFF2CC"];\n',
    )
text = text.replace("director -> {front house food tech acc};", "director -> {front house food spa tech acc};")
text = text.replace("tech -> {engineer masseur};", "tech -> engineer;\n  spa -> masseur;")
DOT.write_text(text, encoding="utf-8")
print(f"Схема сохранена: {OUTS[0]}")
