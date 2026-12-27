from pathlib import Path
import sys
from PIL import Image

source = Path(sys.argv[1])
target = Path(sys.argv[2])
with Image.open(source) as image:
    image.convert("RGB").save(target, "JPEG", quality=85, optimize=True)
print(f"{target}: {target.stat().st_size} bytes")
