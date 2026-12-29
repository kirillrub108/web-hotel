"""Номера в админке: список, создание, редактирование и загрузка изображений."""

import os
from pathlib import Path
from uuid import uuid4

from fastapi import APIRouter, Depends, HTTPException, Query, Request, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Room
from app.schemas import RoomCreate, RoomImageOut, RoomIn, RoomOut
from app.sessions import require_admin

router = APIRouter(prefix="/api/admin/rooms", tags=["admin-rooms"], dependencies=[Depends(require_admin)])
UPLOAD_DIR = Path(os.getenv("UPLOAD_DIR", "uploads"))
MAX_IMAGE_BYTES = 5 * 1024 * 1024
IMAGE_EXTENSIONS = {".avif": "avif", ".jpeg": "jpg", ".jpg": "jpg", ".png": "png", ".webp": "webp"}


def image_kind(content: bytes) -> str | None:
    if content.startswith(b"\xff\xd8\xff"):
        return "jpg"
    if content.startswith(b"\x89PNG\r\n\x1a\n"):
        return "png"
    if len(content) >= 12 and content[:4] == b"RIFF" and content[8:12] == b"WEBP":
        return "webp"
    if len(content) >= 12 and content[4:8] == b"ftyp" and (
        content[8:12] in {b"avif", b"avis"} or b"avif" in content[8:32]
    ):
        return "avif"
    return None


@router.post("/images", response_model=RoomImageOut, status_code=status.HTTP_201_CREATED)
async def upload_room_image(request: Request, filename: str = Query(min_length=1, max_length=200)) -> RoomImageOut:
    extension = Path(filename).suffix.lower()
    if extension not in IMAGE_EXTENSIONS:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Допустимы AVIF, JPEG, PNG и WebP")
    content = bytearray()
    async for chunk in request.stream():
        content.extend(chunk)
        if len(content) > MAX_IMAGE_BYTES:
            raise HTTPException(status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE, detail="Изображение должно быть не больше 5 МБ")
    kind = image_kind(bytes(content))
    if kind != IMAGE_EXTENSIONS[extension]:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Содержимое файла не совпадает с его расширением")
    directory = UPLOAD_DIR / "rooms"
    directory.mkdir(parents=True, exist_ok=True)
    stored_name = f"{uuid4().hex}{extension}"
    (directory / stored_name).write_bytes(content)
    return RoomImageOut(image=f"/api/uploads/rooms/{stored_name}")


@router.get("", response_model=list[RoomOut])
def list_rooms(db: Session = Depends(get_db)) -> list[Room]:
    return list(db.scalars(select(Room).order_by(Room.price_per_night, Room.id)))


@router.post("", response_model=RoomOut, status_code=status.HTTP_201_CREATED)
def create_room(payload: RoomCreate, db: Session = Depends(get_db)) -> Room:
    if db.scalar(select(Room.id).where(Room.slug == payload.slug)) is not None:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Номер с таким кодом уже есть")
    room = Room(**payload.model_dump())
    db.add(room)
    db.commit()
    return room


@router.patch("/{room_id}", response_model=RoomOut)
def update_room(room_id: int, payload: RoomIn, db: Session = Depends(get_db)) -> Room:
    room = db.get(Room, room_id)
    if room is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Номер не найден")
    # Существующие брони хранят цену снимком, а снятие с продажи проверяется только при создании новой брони.
    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(room, field, value)
    db.commit()
    return room
