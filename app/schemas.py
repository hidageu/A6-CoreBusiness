from pydantic import BaseModel
from datetime import datetime

class IoTData(BaseModel):
    deviceId: str
    temperature: float
    humidity: float

class VisionData(BaseModel):
    cameraId: str
    personDetected: bool
    isAuthorized: bool

class EventCreate(BaseModel):
    type: str
    message: str
    source: str

class EventUpdate(BaseModel):
    type: str
    message: str
    source: str

class EventResponse(BaseModel):
    id: int
    type: str
    message: str
    source: str
    time: datetime

    class Config:
        from_attributes = True