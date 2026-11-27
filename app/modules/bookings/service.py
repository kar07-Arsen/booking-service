from datetime import datetime

from app.tasks.notifications import send_booking_notification

from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import Booking, Room, User
from app.modules.bookings.schemas import BookingCreate


def _overlaps(db: Session, room_id: int, start: datetime, end: datetime) -> bool:
    stmt = (
        select(Booking)
        .where(Booking.room_id == room_id)
        .where(Booking.status == "confirmed")
        .where(Booking.start_time < end)
        .where(Booking.end_time > start)
    )
    return db.scalar(stmt) is not None


def create_booking(db: Session, user: User, data: BookingCreate) -> Booking:
    if not db.get(Room, data.room_id):
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Room not found")

    if _overlaps(db, data.room_id, data.start_time, data.end_time):
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Room is already booked for this time slot",
        )

    booking = Booking(
        user_id=user.id,
        room_id=data.room_id,
        start_time=data.start_time,
        end_time=data.end_time,
        status="confirmed",
    )
    db.add(booking)
    db.commit()
    db.refresh(booking)
    send_booking_notification.delay(booking.id, user.email, booking.room.name)
    return booking


def list_user_bookings(db: Session, user: User) -> list[Booking]:
    return list(
        db.scalars(
            select(Booking).where(Booking.user_id == user.id).order_by(Booking.id)
        ).all()
    )


def cancel_booking(db: Session, user: User, booking_id: int) -> Booking:
    booking = db.get(Booking, booking_id)
    if not booking:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Booking not found")
    if booking.user_id != user.id and user.role != "admin":
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not your booking")
    booking.status = "cancelled"
    db.commit()
    db.refresh(booking)
    return booking