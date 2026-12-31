import json
import shutil
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
CLIPS = ROOT / "demo-video/work/clips"
OUT = ROOT / "work/presentation/media"
OUT.mkdir(parents=True, exist_ok=True)
IDS = ["K4", "K5", "K6", "A2", "A7", "A8"]


def run(args):
    subprocess.run(args, check=True)


def duration(path):
    value = subprocess.check_output([
        "ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(path)
    ], text=True)
    return round(float(value.strip()), 3)


marks = json.loads(subprocess.check_output([
    "node", str(ROOT / "work/presentation/export_marks.mjs"), *IDS
], cwd=ROOT, text=True, encoding="utf-8"))


def step_span(scene, step):
    info = marks[scene]
    index = info["steps"].index(step)
    start = max(0, info["marks"][0] - 0.4)
    return info["marks"][index] - start, info["marks"][index + 1] - start


def render(name, segments):
    inputs = []
    filters = []
    labels = []
    for index, (scene, start, end) in enumerate(segments):
        inputs.extend(["-i", str(CLIPS / f"{scene}.mp4")])
        filters.append(f"[{index}:v]trim=start={start:.3f}:end={end:.3f},setpts=PTS-STARTPTS[v{index}]")
        labels.append(f"[v{index}]")
    filters.append(f"{''.join(labels)}concat=n={len(segments)}:v=1:a=0,fps=30,format=yuv420p[out]")
    target = OUT / name
    run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", *inputs,
         "-filter_complex", ";".join(filters), "-map", "[out]", "-c:v", "libx264", "-preset", "medium",
         "-crf", "23", "-movflags", "+faststart", "-an", str(target)])
    return target


k4 = OUT / "booking.mp4"
shutil.copyfile(CLIPS / "K4.mp4", k4)

k5_start, k5_end = step_span("K5", "K5.2")
a2_start, a2_end = step_span("A2", "A2.1")[0], step_span("A2", "A2.3")[1]
admin = render("admin_booking.mp4", [
    ("K5", max(0, k5_start - 5.0), k5_end),
    ("A2", a2_start, a2_end),
])

k63 = step_span("K6", "K6.3")
k65 = step_span("K6", "K6.5")
a73 = step_span("A7", "A7.3")
a83 = step_span("A8", "A8.3")
services = render("services_housekeeping.mp4", [
    ("K6", *k63),
    ("K6", *k65),
    ("A7", *a73),
    ("A8", *a83),
])

videos = {"booking.mp4": k4, "admin_booking.mp4": admin, "services_housekeeping.mp4": services}
durations = {}
for name, path in videos.items():
    durations[name] = duration(path)
    probe = subprocess.check_output([
        "ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=codec_name,width,height,r_frame_rate",
        "-of", "json", str(path)
    ], text=True)
    stream = json.loads(probe)["streams"][0]
    assert stream["codec_name"] == "h264" and stream["width"] == 1920 and stream["height"] == 1080
    run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-ss", f"{durations[name] / 2:.3f}",
         "-i", str(path), "-frames:v", "1", "-vf", "scale=960:540", str(OUT / f"{path.stem}_preview.jpg")])
(OUT / "durations.json").write_text(json.dumps(durations, ensure_ascii=False, indent=2), encoding="utf-8")
print(json.dumps(durations, ensure_ascii=False, indent=2))
print(f"Total video: {sum(durations.values()):.1f} s")
