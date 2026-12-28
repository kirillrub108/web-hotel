from pathlib import Path
from PIL import Image, ImageDraw

root = Path(__file__).resolve().parents[2]
source = root / "report" / "assets" / "diagrams"
out = root / "work" / "diagram-review"
out.mkdir(parents=True, exist_ok=True)

for path in sorted(source.glob("*.dot")):
    text = path.read_bytes().decode("utf-8-sig", errors="replace")
    (out / f"{path.name}.txt").write_text(text, encoding="utf-8")

images = sorted(source.glob("*.png"))
for path in images:
    with Image.open(path) as image:
        print(f"{path.name}: {image.width}x{image.height}, {path.stat().st_size} bytes")

groups = [images[i:i + 4] for i in range(0, len(images), 4)]
for number, group in enumerate(groups, 1):
    cell_w, cell_h, label_h = 1200, 900, 36
    sheet = Image.new("RGB", (cell_w * 2, (cell_h + label_h) * 2), "white")
    draw = ImageDraw.Draw(sheet)
    for index, path in enumerate(group):
        with Image.open(path) as image:
            image = image.convert("RGB")
            image.thumbnail((cell_w - 20, cell_h - 20), Image.Resampling.LANCZOS)
            x = (index % 2) * cell_w + (cell_w - image.width) // 2
            y0 = (index // 2) * (cell_h + label_h)
            y = y0 + label_h + (cell_h - image.height) // 2
            sheet.paste(image, (x, y))
            draw.text(((index % 2) * cell_w + 10, y0 + 10), path.name, fill="black")
    target = out / f"contact-{number}.jpg"
    sheet.save(target, quality=88, optimize=True)
    print(f"Created {target.name}: {target.stat().st_size} bytes")
