from pathlib import Path
import subprocess
import sys

from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "work/presentation/diagrams"
OUT.mkdir(parents=True, exist_ok=True)
sys.path.insert(0, str(ROOT / "report/build"))
import diagrams

puml = (ROOT / "report/assets/diagrams/02_ie_logical.puml").read_text(encoding="utf-8")
puml = puml.replace("@startuml\n", "@startuml\nleft to right direction\n", 1)
puml = puml.replace("skinparam nodesep 55", "skinparam nodesep 80")
puml = puml.replace("skinparam ranksep 65", "skinparam ranksep 85")
ie_source = OUT / "02_ie_full.puml"
ie_source.write_text(puml, encoding="utf-8")
(OUT / "_style.iuml").write_text((ROOT / "report/assets/diagrams/_style.iuml").read_text(encoding="utf-8"), encoding="utf-8")

java = "java"
jar = ROOT / "report/build/tools/plantuml.jar"
subprocess.run([
    java, "-Djava.awt.headless=true", "-jar", str(jar), "-charset", "UTF-8",
    "-tpng", str(ie_source), "-o", str(OUT),
], cwd=ROOT / "report/assets/diagrams", check=True)

diagrams.SCHEMA_COLUMNS = [
    ["booking_events", "service_orders", "housekeeping_tasks"],
    ["bookings"],
    ["promos", "services"],
    ["sessions", "email_tokens"],
    ["rooms", "users", "hotels"],
]
dot_source = OUT / "03_db_full.dot"
dot_source.write_text(diagrams.db_schema_dot().replace("splines=spline", "splines=ortho"), encoding="utf-8")
dot = next((ROOT / "report/build/tools").glob("Graphviz-*/bin/dot.exe"))
subprocess.run([str(dot), "-Tpng", "-Gdpi=170", str(dot_source), "-o", str(OUT / "03_db_full.png")], check=True)

for path in (OUT / "02_ie_full.png", OUT / "03_db_full.png"):
    with Image.open(path) as image:
        print(path.name, image.size, f"aspect={image.width / image.height:.2f}")
