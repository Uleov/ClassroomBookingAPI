from fastapi import APIRouter, HTTPException, Depends
from typing import Optional
from datetime import date
from app.schemas import BookingCreate, BookingUpdate, BookingRead
from app.dependencies import get_pagination, get_request_id
import app.storage as storage

router = APIRouter(prefix="/bookings", tags=["Bookings"])

def check_conflict(room_id: int, b_date: date, start, end, exclude_id: int = None):
    for b in storage.bookings.values():
        if exclude_id and b["id"] == exclude_id: continue
        if b["room_id"] == room_id and b["date"] == b_date and start < b["end_time"] and end > b["start_time"]:
            return True
    return False

@router.post("", response_model=BookingRead, status_code=201)
def create_booking(booking_in: BookingCreate, x_request_id: str = Depends(get_request_id)):
    d = booking_in.model_dump()
    if d["room_id"] not in storage.rooms:
        raise HTTPException(404, "аудитория не найдена")
    if check_conflict(d["room_id"], d["date"], d["start_time"], d["end_time"]):
        raise HTTPException(409, "конфликт бронирования")
    
    d["id"] = storage.booking_id_counter
    storage.booking_id_counter += 1
    d["created_by_request_id"] = x_request_id
    storage.bookings[d["id"]] = d
    return d

@router.get("", response_model=list[BookingRead])
def list_bookings(room_id: Optional[int] = None, date: Optional[date] = None, teacher_name: Optional[str] = None, pagination: dict = Depends(get_pagination)):
    res = list(storage.bookings.values())
    if room_id: res = [b for b in res if b["room_id"] == room_id]
    if date: res = [b for b in res if b["date"] == date]
    if teacher_name: res = [b for b in res if teacher_name.lower() in b["teacher_name"].lower()]
    return res[pagination["offset"] : pagination["offset"] + pagination["limit"]]

@router.get("/{booking_id}", response_model=BookingRead)
def get_booking(booking_id: int):
    if booking_id not in storage.bookings:
        raise HTTPException(404, "бронирование не найдено")
    return storage.bookings[booking_id]

@router.patch("/{booking_id}", response_model=BookingRead)
def update_booking(booking_id: int, booking_in: BookingUpdate, x_request_id: str = Depends(get_request_id)):
    if booking_id not in storage.bookings:
        raise HTTPException(404, "бронирование не найдено")
    
    b = storage.bookings[booking_id]
    upd = booking_in.model_dump(exclude_unset=True)
    
    room_id = upd.get("room_id", b["room_id"])
    b_date = upd.get("date", b["date"])
    start = upd.get("start_time", b["start_time"])
    end = upd.get("end_time", b["end_time"])
    
    if room_id not in storage.rooms:
        raise HTTPException(404, "аудитория не найдена")
    if start >= end:
        raise HTTPException(422, "время начала должно быть раньше времени окончания")
    if check_conflict(room_id, b_date, start, end, booking_id):
        raise HTTPException(409, "конфликт бронирования")
        
    b.update(upd)
    return b

@router.delete("/{booking_id}", status_code=204)
def delete_booking(booking_id: int):
    if booking_id not in storage.bookings:
        raise HTTPException(404, "бронирование не найдено")
    del storage.bookings[booking_id]
