from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from app.database.db import get_db
from app.schemas import EventCreate, EventUpdate, EventResponse
from app.services.business_service import (
    get_all_events,
    get_event_by_id,
    create_manual_event,
    update_event,
    delete_event
)

router = APIRouter()

@router.get("/events", response_model=List[EventResponse])
def list_events(db: Session = Depends(get_db)):
    return get_all_events(db)


@router.get("/events/{event_id}", response_model=EventResponse)
def get_event(event_id: int, db: Session = Depends(get_db)):
    event = get_event_by_id(db, event_id)

    if not event:
        raise HTTPException(status_code=404, detail="Event not found")

    return event


@router.post("/events", response_model=EventResponse)
def create_event(data: EventCreate, db: Session = Depends(get_db)):
    return create_manual_event(db, data)


@router.put("/events/{event_id}", response_model=EventResponse)
def edit_event(event_id: int, data: EventUpdate, db: Session = Depends(get_db)):
    event = update_event(db, event_id, data)

    if not event:
        raise HTTPException(status_code=404, detail="Event not found")

    return event


@router.delete("/events/{event_id}")
def remove_event(event_id: int, db: Session = Depends(get_db)):
    event = delete_event(db, event_id)

    if not event:
        raise HTTPException(status_code=404, detail="Event not found")

    return {
        "success": True,
        "message": "Event deleted successfully"
    }