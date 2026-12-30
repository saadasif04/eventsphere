
from fastapi import APIRouter, Depends, Query, HTTPException, status
from sqlalchemy.orm import Session

from app.db.dependencies import get_db
from app.schemas.event import (
    EventCreate,
    EventUpdate,
    EventResponse,
    EventListResponse,
)
from app.services import event_service
from app.core.dependencies import get_current_user, require_roles
from app.models import User


router = APIRouter(
    prefix="/events",
    tags=["Events"]
)


# Create event: organizers and admins only
@router.post(
    "/",
    response_model=EventResponse,
    status_code=status.HTTP_201_CREATED
)
def create_event(
    event_data: EventCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(
        require_roles("organizer", "admin")
    ),
) -> EventResponse:
    return event_service.create_event(
        db=db,
        event_data=event_data,
        organizer_id=current_user.id,
    )


# List events: any authenticated user
@router.get("/", response_model=EventListResponse)
def get_events(
    page: int = Query(default=1, ge=1),
    limit: int = Query(default=10, ge=1, le=100),
    search: str | None = None,
    category: str | None = None,
    location: str | None = None,
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
) -> EventListResponse:
    return event_service.get_events(
        db=db,
        page=page,
        limit=limit,
        search=search,
        category=category,
        location=location,
    )


# Get individual event: any authenticated user
@router.get("/{event_id}", response_model=EventResponse)
def get_event(
    event_id: int,
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
) -> EventResponse:
    event = event_service.get_event(db, event_id)

    if not event:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Event not found",
        )

    return event


# Update event: owning organizer or admin
@router.put("/{event_id}", response_model=EventResponse)
def update_event(
    event_id: int,
    event_data: EventUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(
        require_roles("organizer", "admin")
    ),
) -> EventResponse:
    event = event_service.get_event(db, event_id)

    if not event:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Event not found",
        )

    if (
        current_user.role != "admin"
        and event.organizer_id != current_user.id
    ):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You cannot modify another organizer's event",
        )

    return event_service.update_event(db, event, event_data)


# Delete event: owning organizer or admin
@router.delete(
    "/{event_id}",
    status_code=status.HTTP_204_NO_CONTENT
)
def delete_event(
    event_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(
        require_roles("organizer", "admin")
    ),
) -> None:
    event = event_service.get_event(db, event_id)

    if not event:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Event not found",
        )

    if (
        current_user.role != "admin"
        and event.organizer_id != current_user.id
    ):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You cannot delete another organizer's event",
        )

    event_service.delete_event(db, event)
