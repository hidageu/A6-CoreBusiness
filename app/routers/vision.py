from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.database.db import get_db
from app.schemas import VisionData, EventResponse
from app.services.business_service import create_event

router = APIRouter()

@router.post("/vision")
async def receive_vision_data(data: VisionData, db: Session = Depends(get_db)):
    if data.personDetected and not data.isAuthorized:
        event = await create_event(
            db=db,
            event_type="UNAUTHORIZED_PERSON",
            message="Unauthorized person detected",
            source=data.cameraId
        )

        return {
            "success": True,
            "message": "Unauthorized person detected",
            "event": EventResponse.model_validate(event)
        }

    return {
        "success": True,
        "message": "Vision data processed normally",
        "data": data
    }