import base64
from datetime import timedelta
from pathlib import Path
from typing import Any

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import select
from sqlalchemy.orm import Session

from app import hotel_time
from app.models import Booking, BookingStatus, Room, User
from app.routers import admin_rooms

VALID = {"price_per_night": 5000, "room_count": 2, "description": "Обновлённое описание номера", "is_available": True}
PNG = base64.b64decode(
    "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mNk+A8AAQUBAScY42YAAAAASUVORK5CYII="
)
CREATE_VALID = {
    "slug": "penthouse",
    "name": "Пентхаус",
    "description": "Просторный номер с террасой",
    "price_per_night": 18000,
    "capacity": 4,
    "area": 75,
    "room_count": 3,
    "amenities": ["Терраса", "Wi-Fi"],
    "image": "/images/rooms/apartamenty.avif",
    "is_available": True,
}


def standart(db: Session) -> Room:
    return db.scalars(select(Room).where(Room.slug == "standart")).one()


def test_admin_lists_rooms(admin_client: TestClient) -> None:
    response = admin_client.get("/api/admin/rooms")
    assert response.status_code == 200
    assert len(response.json()) == 6


def test_admin_updates_room(db: Session, admin_client: TestClient) -> None:
    room = standart(db)
    response = admin_client.patch(f"/api/admin/rooms/{room.id}", json={**VALID, "is_available": False})
    assert response.status_code == 200
    assert response.json()["price_per_night"] == 5000
    assert response.json()["room_count"] == 2
    db.refresh(room)
    assert (room.price_per_night, room.room_count, room.description, room.is_available) == (
        5000, 2, VALID["description"], False
    )


def test_admin_creates_room(db: Session, admin_client: TestClient) -> None:
    response = admin_client.post("/api/admin/rooms", json=CREATE_VALID)
    assert response.status_code == 201
    assert response.json()["slug"] == "penthouse"
    assert response.json()["room_count"] == 3
    room = db.scalar(select(Room).where(Room.slug == "penthouse"))
    assert room is not None
    assert room.name == "Пентхаус"
    assert room.amenities == ["Терраса", "Wi-Fi"]
    public = admin_client.get("/api/rooms/penthouse")
    assert public.status_code == 200
    assert public.json()["area"] == 75


def test_admin_uploads_image_and_updates_room(
    db: Session, admin_client: TestClient, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(admin_rooms, "UPLOAD_DIR", tmp_path)
    response = admin_client.post("/api/admin/rooms/images?filename=room.png", content=PNG)
    assert response.status_code == 201
    image = response.json()["image"]
    assert image.startswith("/api/uploads/rooms/")
    assert image.endswith(".png")
    files = list((tmp_path / "rooms").iterdir())
    assert len(files) == 1
    assert files[0].read_bytes() == PNG

    room = standart(db)
    updated = admin_client.patch(f"/api/admin/rooms/{room.id}", json={**VALID, "image": image})
    assert updated.status_code == 200
    assert updated.json()["image"] == image
    db.refresh(room)
    assert room.image == image


@pytest.mark.parametrize(
    ("filename", "content"),
    [
        ("room.gif", b"GIF89a"),
        ("room.jpg", PNG),
        ("room.png", b"not an image"),
    ],
)
def test_invalid_image_is_rejected(
    admin_client: TestClient, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, filename: str, content: bytes
) -> None:
    monkeypatch.setattr(admin_rooms, "UPLOAD_DIR", tmp_path)
    response = admin_client.post(f"/api/admin/rooms/images?filename={filename}", content=content)
    assert response.status_code == 400
    assert not list(tmp_path.iterdir())


def test_oversized_image_is_rejected(
    admin_client: TestClient, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(admin_rooms, "UPLOAD_DIR", tmp_path)
    monkeypatch.setattr(admin_rooms, "MAX_IMAGE_BYTES", 8)
    response = admin_client.post("/api/admin/rooms/images?filename=room.png", content=PNG + b"123456789")
    assert response.status_code == 413
    assert not list(tmp_path.iterdir())


def test_admin_uploads_avif(admin_client: TestClient, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(admin_rooms, "UPLOAD_DIR", tmp_path)
    content = b"\x00\x00\x00\x18ftypavif\x00\x00\x00\x00"
    response = admin_client.post("/api/admin/rooms/images?filename=room.avif", content=content)
    assert response.status_code == 201
    assert response.json()["image"].endswith(".avif")
    assert (tmp_path / "rooms" / Path(response.json()["image"]).name).read_bytes() == content


def test_duplicate_room_slug_is_rejected(db: Session, admin_client: TestClient) -> None:
    response = admin_client.post("/api/admin/rooms", json={**CREATE_VALID, "slug": "standart"})
    assert response.status_code == 409
    assert response.json()["detail"] == "Номер с таким кодом уже есть"
    assert db.scalar(select(Room.id).where(Room.slug == "penthouse")) is None


@pytest.mark.parametrize(
    "change",
    [
        {"slug": "Пентхаус"},
        {"name": " "},
        {"capacity": 0},
        {"area": 0},
        {"room_count": 0},
        {"room_count": 21},
        {"amenities": []},
        {"amenities": ["Wi-Fi", " "]},
        {"image": "https://example.com/room.jpg"},
    ],
)
def test_invalid_new_room_is_rejected(db: Session, admin_client: TestClient, change: dict[str, Any]) -> None:
    response = admin_client.post("/api/admin/rooms", json={**CREATE_VALID, **change})
    assert response.status_code == 422
    assert db.scalar(select(Room.id).where(Room.slug == "penthouse")) is None


def test_new_room_requires_all_fields(admin_client: TestClient) -> None:
    payload = {key: value for key, value in CREATE_VALID.items() if key != "name"}
    assert admin_client.post("/api/admin/rooms", json=payload).status_code == 422


@pytest.mark.parametrize(
    ("change", "message"),
    [
        ({"price_per_night": 0}, "Цена за ночь"),
        ({"price_per_night": -100}, "Цена за ночь"),
        ({"room_count": 0}, "Количество комнат"),
        ({"room_count": -1}, "Количество комнат"),
        ({"room_count": 21}, "Количество комнат"),
        ({"description": ""}, "Описание не может быть пустым"),
        ({"description": "   "}, "Описание не может быть пустым"),
        ({"description": "я" * 2001}, "не длиннее 2000"),
        ({"is_available": None}, ""),
        ({"image": None}, "локальное изображение"),
        ({"image": "https://example.com/room.png"}, "локальное изображение"),
    ],
)
def test_invalid_room_is_rejected(db: Session, admin_client: TestClient, change: dict[str, Any], message: str) -> None:
    room = standart(db)
    response = admin_client.patch(f"/api/admin/rooms/{room.id}", json={**VALID, **change})
    assert response.status_code == 422
    assert message in response.json()["detail"][0]["msg"]
    db.refresh(room)
    assert room.price_per_night == 4500
    assert room.room_count == 1


def test_room_count_is_required(db: Session, admin_client: TestClient) -> None:
    room = standart(db)
    payload = {key: value for key, value in VALID.items() if key != "room_count"}
    response = admin_client.patch(f"/api/admin/rooms/{room.id}", json=payload)
    assert response.status_code == 422
    db.refresh(room)
    assert room.room_count == 1


def test_unknown_room_is_404(admin_client: TestClient) -> None:
    assert admin_client.patch("/api/admin/rooms/9999", json=VALID).status_code == 404


def test_guest_and_anonymous_are_refused(db: Session, guest_client: TestClient, client: TestClient) -> None:
    room_id = standart(db).id
    assert guest_client.patch(f"/api/admin/rooms/{room_id}", json=VALID).status_code == 403
    assert guest_client.post("/api/admin/rooms", json=CREATE_VALID).status_code == 403
    assert guest_client.post("/api/admin/rooms/images?filename=room.png", content=PNG).status_code == 403
    assert guest_client.get("/api/admin/rooms").status_code == 403
    assert client.patch(f"/api/admin/rooms/{room_id}", json=VALID).status_code == 401
    assert client.post("/api/admin/rooms", json=CREATE_VALID).status_code == 401
    assert client.post("/api/admin/rooms/images?filename=room.png", content=PNG).status_code == 401
    assert db.get(Room, room_id).price_per_night == 4500  # type: ignore[union-attr]


def test_unavailable_room_keeps_bookings_but_refuses_new_ones(
    db: Session, admin_client: TestClient, guest: User, guest_client: TestClient
) -> None:
    room = standart(db)
    today = hotel_time.hotel_today()
    existing = Booking(
        user=guest,
        room=room,
        guest_name="Иван Петров",
        phone="+7 900 123-45-67",
        check_in=today + timedelta(days=10),
        check_out=today + timedelta(days=12),
        guests=1,
        status=BookingStatus.CONFIRMED,
        nights=2,
        price_per_night=4500,
        discount=0,
        total_price=9000,
    )
    db.add(existing)
    db.flush()

    assert admin_client.patch(f"/api/admin/rooms/{room.id}", json={**VALID, "is_available": False}).status_code == 200

    db.refresh(existing)
    assert existing.status == BookingStatus.CONFIRMED
    response = guest_client.post(
        "/api/bookings",
        json={
            "room_id": room.id,
            "guest_name": "Иван Петров",
            "phone": "+7 900 123-45-67",
            "check_in": str(today + timedelta(days=20)),
            "check_out": str(today + timedelta(days=22)),
            "guests": 1,
        },
    )
    assert response.status_code == 400
