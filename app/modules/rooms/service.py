from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import Room
from app.modules.rooms.schemas import RoomCreate


def create_room(db: Session, data: RoomCreate) -> Room:
    room = Room(name=data.name, capacity=data.capacity, description=data.description)
    db.add(room)
    db.commit()
    db.refresh(room)
    return room


def list_rooms(db: Session) -> list[Room]:
    return list(db.scalars(select(Room).order_by(Room.id)).all())


def get_room(db: Session, room_id: int) -> Room | None:
    return db.get(Room, room_id)