import json
from pathlib import Path

import win32com.client

ROOT = Path(__file__).resolve().parents[2]
PPTX = ROOT / "docs/defense/Презентация_Kivana_Рубец.pptx"
OUT = ROOT / "work/presentation/ppt_overflow.json"


def inspect_text(shape, slide_number, name):
    if not shape.HasTextFrame or not shape.TextFrame.HasText:
        return []
    text = shape.TextFrame.TextRange.Text
    if not text.strip():
        return []
    frame = shape.TextFrame2
    available_height = shape.Height - frame.MarginTop - frame.MarginBottom
    available_width = shape.Width - frame.MarginLeft - frame.MarginRight
    bound_height = frame.TextRange.BoundHeight
    bound_width = frame.TextRange.BoundWidth
    problems = []
    if bound_height > available_height + 1 or bound_width > available_width + 1:
        problems.append({
            "slide": slide_number,
            "shape": name,
            "shape_width": round(shape.Width, 2),
            "shape_height": round(shape.Height, 2),
            "available_width": round(available_width, 2),
            "available_height": round(available_height, 2),
            "bound_width": round(bound_width, 2),
            "bound_height": round(bound_height, 2),
            "text": text.replace("\n", " / ")[:180],
        })
    return problems


powerpoint = win32com.client.gencache.EnsureDispatch("PowerPoint.Application")
presentation = powerpoint.Presentations.Open(str(PPTX), -1, 0, 0)
problems = []
try:
    for slide in presentation.Slides:
        for shape in slide.Shapes:
            problems.extend(inspect_text(shape, slide.SlideIndex, shape.Name))
            if shape.HasTable:
                for row_index, row in enumerate(shape.Table.Rows, 1):
                    for cell_index, cell in enumerate(row.Cells, 1):
                        problems.extend(inspect_text(cell.Shape, slide.SlideIndex, f"{shape.Name}[{row_index},{cell_index}]"))
            if shape.Left < 0 or shape.Top < 0 or shape.Left + shape.Width > 960 or shape.Top + shape.Height > 540:
                problems.append({"slide": slide.SlideIndex, "shape": shape.Name, "outside_slide": True})
finally:
    presentation.Close()
    powerpoint.Quit()
OUT.write_text(json.dumps(problems, ensure_ascii=False, indent=2), encoding="utf-8")
print(json.dumps({"count": len(problems), "problems": problems}, ensure_ascii=False, indent=2))
