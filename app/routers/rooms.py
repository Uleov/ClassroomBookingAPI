from fastapi import APIRouter, HTTPException, Depends
from typing import Optional
from app.schemas import RoomCreate, RoomUpdate, RoomRead
from app.dependencies import get_pagination
import app.storage as storage

router = APIRouter(prefix="/rooms", tags=["Rooms"])

@router.post("", response_model=RoomRead, status_code=201)
def create_room(room_in: RoomCreate):
    d = {"id": storage.room_id_counter, **room_in.model_dump()}
    storage.room_id_counter += 1
    storage.rooms[d["id"]] = d
    return d

@router.get("", response_model=list[RoomRead])
def list_rooms(building: Optional[str] = None, min_capacity: Optional[int] = None, has_projector: Optional[bool] = None, pagination: dict = Depends(get_pagination)):
    res = list(storage.rooms.values())
    if building: res = [r for r in res if building.lower() == r["building"].lower()]
    if min_capacity: res = [r for r in res if r["capacity"] >= min_capacity]
    if has_projector is not None: res = [r for r in res if r["has_projector"] == has_projector]
    return res[pagination["offset"] : pagination["offset"] + pagination["limit"]]

@router.get("/{room_id}", response_model=RoomRead)
def get_room(room_id: int):
    if room_id not in storage.rooms:
        raise HTTPException(404, "аудитория не найдена")
    return storage.rooms[room_id]

@router.patch("/{room_id}", response_model=RoomRead)
def update_room(room_id: int, room_in: RoomUpdate):
    if room_id not in storage.rooms:
        raise HTTPException(404, "аудитория не найдена")
    r = storage.rooms[room_id]
    r.update(room_in.model_dump(exclude_unset=True))
    return r

@router.delete("/{room_id}", status_code=204)
def delete_room(room_id: int):
    if room_id not in storage.rooms:
        raise HTTPException(404, "аудитория не найдена")
    if any(b["room_id"] == room_id for b in storage.bookings.values()):
        raise HTTPException(409, "невозможно удалить аудиторию с активными бронированиями")
    del storage.rooms[room_id]
