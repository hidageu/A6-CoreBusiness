from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.database.db import get_db
from app.schemas import IoTData, EventResponse
from app.services.business_service import create_event

router = APIRouter()

@router.post("/iot")
async def receive_iot_data(data: IoTData, db: Session = Depends(get_db)):
    if data.temperature > 40:
        event = await create_event(
            db=db,
            event_type="HIGH_TEMPERATURE",
            message=f"Temperature is too high: {data.temperature}",
            source=data.deviceId
        )

        return {
            "success": True,
            "message": "High temperature detected",
            "event": EventResponse.model_validate(event)
        }

    return {
        "success": True,
        "message": "IoT data processed normally",
        "data": data
    }