
from math import ceil

from sqlalchemy.orm import Session

from app.models import Event
from app.schemas.event import EventCreate, EventUpdate


def create_event(
    db: Session,
    event_data: EventCreate,
    organizer_id: int,
) -> Event:

    event = Event(
        **event_data.model_dump(),
        organizer_id=organizer_id,
        available_capacity=event_data.total_capacity,
        status="pending_review",
    )

    db.add(event)
    db.commit()
    db.refresh(event)

    return event


def get_events(
    db: Session,
    page: int = 1,
    limit: int = 10,
    search: str | None = None,
    category: str | None = None,
    location: str | None = None,
) -> dict:

    query = db.query(Event).filter(Event.status == "approved")

    if search:
        query = query.filter(Event.title.ilike(f"%{search}%"))

    if category:
        query = query.filter(Event.category.ilike(f"%{category}%"))

    if location:
        query = query.filter(Event.venue.ilike(f"%{location}%"))

    total = query.count()

    offset = (page - 1) * limit
    events = query.offset(offset).limit(limit).all()

    pages = ceil(total / limit) if total else 0

    return {
        "items": events,
        "total": total,
        "page": page,
        "limit": limit,
        "pages": pages,
    }


def get_event(db: Session, event_id: int) -> Event | None:
    return db.query(Event).filter(Event.id == event_id).first()


def update_event(
    db: Session,
    event: Event,
    event_data: EventUpdate,
) -> Event:

    updates = event_data.model_dump(exclude_unset=True)

    for field, value in updates.items():
        setattr(event, field, value)

    db.commit()
    db.refresh(event)

    return event


def delete_event(db: Session, event: Event) -> None:
    db.delete(event)
    db.commit()
