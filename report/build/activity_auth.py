"""Сборка рисунка 13 из двух самостоятельных диаграмм деятельности.

Каждый сценарий рендерится PlantUML через stdin/stdout, поэтому у него общие
дорожки «Пользователь» и «Web-приложение» без дублирующихся partition-рамок.
"""
from __future__ import annotations

from io import BytesIO
import os
from pathlib import Path
import re
import subprocess

from PIL import Image

REPORT = Path(__file__).resolve().parents[1]
OUT = REPORT / "assets" / "diagrams"


def render_auth(java_exe: str, plantuml_jar: str, env: dict[str, str] | None = None) -> Path:
    source = (OUT / "09_act_auth.puml").read_text(encoding="utf-8")
    scenarios = re.findall(r"@startuml.*?@enduml", source, flags=re.S)
    if len(scenarios) != 2:
        raise ValueError("09_act_auth.puml должен содержать ровно два сценария")

    rendered: list[Image.Image] = []
    for scenario in scenarios:
        result = subprocess.run(
            [java_exe, "-Djava.awt.headless=true", "-jar", plantuml_jar,
             "-charset", "UTF-8", "-tpng", "-pipe"],
            input=scenario.encode("utf-8"), stdout=subprocess.PIPE, stderr=subprocess.PIPE,
            cwd=OUT, env=env, check=False,
        )
        if result.returncode or not result.stdout.startswith(b"\x89PNG"):
            raise RuntimeError(
                "Не удалось отрендерить сценарий аутентификации: "
                + result.stderr.decode("utf-8", errors="replace")
            )
        with Image.open(BytesIO(result.stdout)) as image:
            rendered.append(image.convert("RGB").copy())

    margin, gap = 24, 36
    width = max(image.width for image in rendered) + 2 * margin
    height = sum(image.height for image in rendered) + gap + 2 * margin
    combined = Image.new("RGB", (width, height), "white")
    y = margin
    for image in rendered:
        combined.paste(image, ((width - image.width) // 2, y))
        y += image.height + gap

    target = OUT / "09_act_auth.png"
    combined.save(target, dpi=(150, 150))
    with Image.open(target) as image:
        image.verify()
    return target


def main() -> None:
    java_exe = os.environ.get("JAVA_EXE", "java")
    plantuml_jar = os.environ.get("PLANTUML_JAR", str(REPORT / "build" / "tools" / "plantuml.jar"))
    print(render_auth(java_exe, plantuml_jar, dict(os.environ)))


if __name__ == "__main__":
    main()
