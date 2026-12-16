from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

root = Path(r'C:/Users/Kirill/Desktop/web-hotel/report/work_full_review/unpacked/word/media')
out = Path(r'C:/Users/Kirill/Desktop/web-hotel/report/work_full_review/contact_sheets')
out.mkdir(exist_ok=True)
files = sorted(root.glob('report_*.png'))
# Diagram sheets at readable size; screenshot sheets, four figures each.
groups = {
    'diagrams_01': files[0:6],
    'diagrams_02': files[6:12],
}
shots = [files[1], files[2]] + files[12:]
for i in range(0, len(shots), 4):
    groups[f'screens_{i//4+1:02d}'] = shots[i:i+4]
font = ImageFont.truetype(r'C:/Windows/Fonts/arial.ttf', 24)
for name, group in groups.items():
    tw = 1000 if name.startswith('diagrams') else 850
    cells = []
    for p in group:
        im = Image.open(p).convert('RGB')
        scale = min(tw/im.width, 1800/im.height, 1.0)
        im = im.resize((round(im.width*scale), round(im.height*scale)), Image.Resampling.LANCZOS)
        cell = Image.new('RGB', (tw, im.height+50), 'white')
        cell.paste(im, ((tw-im.width)//2, 45))
        ImageDraw.Draw(cell).text((10, 8), p.stem.replace('report_17691878','…'), fill='black', font=font)
        cells.append(cell)
    cols = 2
    rows = (len(cells)+1)//2
    row_heights = [max(cells[j].height for j in range(r*2,min(r*2+2,len(cells)))) for r in range(rows)]
    sheet = Image.new('RGB',(tw*cols,sum(row_heights)), '#cccccc')
    y=0
    for r,h in enumerate(row_heights):
        for c in range(2):
            idx=r*2+c
            if idx<len(cells): sheet.paste(cells[idx],(c*tw,y))
        y+=h
    path=out/(name+'.jpg')
    sheet.save(path, quality=90, subsampling=0)
    print(path.name, path.stat().st_size, sheet.size, [p.name for p in group])
