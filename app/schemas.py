from pydantic import BaseModel, Field, model_validator
from datetime import date, time
from typing import Optional

class Room(BaseModel):
    number: str = Field(..., min_length=1, max_length=20)
    building: str = Field(..., min_length=1, max_length=80)
    capacity: int = Field(..., ge=1, le=500)
    has_projector: bool
    has_whiteboard: bool
    has_computers: bool

class RoomCreate(Room):
    pass

class RoomUpdate(BaseModel):
    number: Optional[str] = Field(None, min_length=1, max_length=20)
    building: Optional[str] = Field(None, min_length=1, max_length=80)
    capacity: Optional[int] = Field(None, ge=1, le=500)
    has_projector: Optional[bool] = None
    has_whiteboard: Optional[bool] = None
    has_computers: Optional[bool] = None

class RoomRead(Room):
    id: int

class Booking(BaseModel):
    room_id: int
    date: date
    start_time: time
    end_time: time
    teacher_name: str = Field(..., min_length=2, max_length=120)
    purpose: str = Field(..., min_length=3, max_length=200)

    @model_validator(mode="after")
    def validate_times(self):
        if self.start_time >= self.end_time:
            raise ValueError("время начала должно быть раньше времени окончания")
        return self

class BookingCreate(Booking):
    pass

class BookingUpdate(BaseModel):
    room_id: Optional[int] = None
    date: Optional[date] = None
    start_time: Optional[time] = None
    end_time: Optional[time] = None
    teacher_name: Optional[str] = Field(None, min_length=2, max_length=120)
    purpose: Optional[str] = Field(None, min_length=3, max_length=200)

    @model_validator(mode="after")
    def validate_times(self):
        if self.start_time is not None and self.end_time is not None:
            if self.start_time >= self.end_time:
                raise ValueError("время начала должно быть раньше времени окончания")
        return self

class BookingRead(Booking):
    id: int
    created_by_request_id: str
