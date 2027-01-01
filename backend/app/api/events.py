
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
from app.core.dependencies import require_roles
from app.models import User


router = APIRouter(
    prefix="/events",
    tags=["Events"],
)


# --------------------------------------------------
# ORGANIZER: CREATE EVENT
# --------------------------------------------------

@router.post(
    "/",
    response_model=EventResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_event(
    event_data: EventCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles("organizer")),
) -> EventResponse:
    return event_service.create_event(
        db=db,
        event_data=event_data,
        organizer_id=current_user.id,
    )


# --------------------------------------------------
# ORGANIZER: VIEW OWN EVENTS
# --------------------------------------------------

@router.get(
    "/mine",
    response_model=EventListResponse,
)
def get_my_events(
    page: int = Query(default=1, ge=1),
    limit: int = Query(default=10, ge=1, le=100),
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles("organizer")),
) -> EventListResponse:
    return event_service.get_organizer_events(
        db=db,
        organizer_id=current_user.id,
        page=page,
        limit=limit,
    )


# --------------------------------------------------
# ADMIN: VIEW EVENTS AWAITING REVIEW
# --------------------------------------------------

@router.get(
    "/admin/pending",
    response_model=EventListResponse,
)
def get_pending_events(
    page: int = Query(default=1, ge=1),
    limit: int = Query(default=10, ge=1, le=100),
    db: Session = Depends(get_db),
    _: User = Depends(require_roles("admin")),
) -> EventListResponse:
    return event_service.get_pending_events(
        db=db,
        page=page,
        limit=limit,
    )


# --------------------------------------------------
# PUBLIC: DISCOVER APPROVED EVENTS
# --------------------------------------------------

@router.get(
    "/",
    response_model=EventListResponse,
)
def get_events(
    page: int = Query(default=1, ge=1),
    limit: int = Query(default=10, ge=1, le=100),
    search: str | None = None,
    category: str | None = None,
    venue: str | None = None,
    db: Session = Depends(get_db),
) -> EventListResponse:
    return event_service.get_events(
        db=db,
        page=page,
        limit=limit,
        search=search,
        category=category,
        venue=venue,
    )


# --------------------------------------------------
# ADMIN: APPROVE EVENT
# --------------------------------------------------

@router.post(
    "/admin/{event_id}/approve",
    response_model=EventResponse,
)
def approve_event(
    event_id: int,
    db: Session = Depends(get_db),
    _: User = Depends(require_roles("admin")),
) -> EventResponse:
    event = event_service.get_event(db, event_id)

    if event is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Event not found",
        )

    try:
        return event_service.approve_event(db, event)
    except ValueError as error:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(error),
        )


# --------------------------------------------------
# ADMIN: REJECT EVENT
# --------------------------------------------------

@router.post(
    "/admin/{event_id}/reject",
    response_model=EventResponse,
)
def reject_event(
    event_id: int,
    db: Session = Depends(get_db),
    _: User = Depends(require_roles("admin")),
) -> EventResponse:
    event = event_service.get_event(db, event_id)

    if event is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Event not found",
        )

    try:
        return event_service.reject_event(db, event)
    except ValueError as error:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(error),
        )


# --------------------------------------------------
# PUBLIC: VIEW APPROVED EVENT DETAILS
# --------------------------------------------------

@router.get(
    "/{event_id}",
    response_model=EventResponse,
)
def get_event(
    event_id: int,
    db: Session = Depends(get_db),
) -> EventResponse:
    event = event_service.get_public_event(
        db=db,
        event_id=event_id,
    )

    if event is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Event not found",
        )

    return event


# --------------------------------------------------
# ORGANIZER: UPDATE OWN EVENT
# --------------------------------------------------

@router.put(
    "/{event_id}",
    response_model=EventResponse,
)
def update_event(
    event_id: int,
    event_data: EventUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles("organizer")),
) -> EventResponse:
    event = event_service.get_event(db, event_id)

    if event is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Event not found",
        )

    if event.organizer_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You cannot modify another organizer's event",
        )

    try:
        return event_service.update_event(
            db=db,
            event_id=event_id,
            event_data=event_data,
        )
    except ValueError as error:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(error),
        )


# --------------------------------------------------
# ORGANIZER: SUBMIT EVENT FOR REVIEW
# --------------------------------------------------

@router.post(
    "/{event_id}/submit",
    response_model=EventResponse,
)
def submit_event(
    event_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles("organizer")),
) -> EventResponse:
    event = event_service.get_event(db, event_id)

    if event is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Event not found",
        )

    if event.organizer_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You cannot submit another organizer's event",
        )

    try:
        return event_service.submit_event(db, event)
    except ValueError as error:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(error),
        )


# --------------------------------------------------
# ORGANIZER: CANCEL OWN EVENT
# --------------------------------------------------

@router.post(
    "/{event_id}/cancel",
    response_model=EventResponse,
)
def cancel_event(
    event_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles("organizer")),
) -> EventResponse:
    event = event_service.get_event(db, event_id)

    if event is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Event not found",
        )

    if event.organizer_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You cannot cancel another organizer's event",
        )

    try:
        return event_service.cancel_event(db, event)
    except ValueError as error:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(error),
        )
