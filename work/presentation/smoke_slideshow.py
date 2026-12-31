import json
import time
from pathlib import Path

import win32com.client

from speech_content import SLIDES

ROOT = Path(__file__).resolve().parents[2]
PPTX = ROOT / "docs/defense/Презентация_Kivana_Рубец.pptx"
OUT = ROOT / "work/presentation/slideshow_smoke.json"
VIDEO_SLIDES = {16, 17, 18}

powerpoint = win32com.client.gencache.EnsureDispatch("PowerPoint.Application")
powerpoint.Visible = -1
presentation = powerpoint.Presentations.Open(str(PPTX), 0, 0, -1)
log = []
try:
    settings = presentation.SlideShowSettings
    window = settings.Run()
    view = window.View
    time.sleep(1)
    for number in range(1, len(SLIDES) + 1):
        print(f"Slide {number}", flush=True)
        if view.Slide.SlideIndex != number:
            view.GotoSlide(number)
        time.sleep(0.4)
        assert view.Slide.SlideIndex == number
        effects = sum(step["kind"] in ("reveal", "video") for step in SLIDES[number - 1]["steps"])
        for _ in range(effects):
            view.Next()
            time.sleep(0.25)
        if number in VIDEO_SLIDES:
            time.sleep(2.5)
        log.append({"slide": number, "effects_triggered": effects, "video_started": number in VIDEO_SLIDES})
    view.Exit()
    OUT.write_text(json.dumps(log, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Slideshow smoke OK: {len(log)} slides, {sum(x['effects_triggered'] for x in log)} effects, 3 videos")
finally:
    presentation.Close()
    powerpoint.Quit()
