from pathlib import Path
from PIL import Image

root = Path(__file__).resolve().parents[2]
out = root / "work/presentation/assets"
out.mkdir(parents=True, exist_ok=True)

crops = {
    "ie_booking.png": ("02_ie_logical.png", (960, 1310, 1380, 2140)),
    "ie_room.png": ("02_ie_logical.png", (1570, 0, 1985, 530)),
    "ie_housekeeping.png": ("02_ie_logical.png", (1715, 2265, 2088, 2712)),
    "ie_booking_event.png": ("02_ie_logical.png", (170, 2250, 600, 2712)),
    "ie_service_order.png": ("02_ie_logical.png", (1100, 2230, 1460, 2712)),
    "db_bookings.png": ("03_db_schema.png", (510, 0, 920, 960)),
    "db_housekeeping.png": ("03_db_schema.png", (20, 1110, 425, 1530)),
    "uc_booking_guest.png": ("08b_booking_guest.png", (0, 0, 1210, 1533)),
    "activity_booking_decision.png": ("08_act_booking.png", (380, 1200, 1782, 1860)),
}
for name, (source, box) in crops.items():
    image = Image.open(root / "report/assets/diagrams" / source).convert("RGB")
    crop = image.crop(box)
    assert crop.width > 100 and crop.height > 100
    crop.save(out / name, quality=95)

for source in ("01_home_guest.png", "08_rooms_catalog.png", "10_booking_form_filled.png", "19_admin_bookings.png", "28_admin_housekeeping.png"):
    image = Image.open(root / "report/assets/screens" / source).convert("RGB")
    image.thumbnail((1920, 1080))
    image.save(out / source, quality=94)

print(f"Prepared {len(crops) + 5} assets in {out}")
