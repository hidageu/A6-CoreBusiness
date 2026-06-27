import os
import httpx
from app.models import Event

ANALYTICS_SERVICE_URL = os.getenv("ANALYTICS_SERVICE_URL", "")
NOTIFICATION_SERVICE_URL = os.getenv("NOTIFICATION_SERVICE_URL", "")


async def send_to_analytics(event_data: dict):
    if not ANALYTICS_SERVICE_URL:
        print("ANALYTICS_SERVICE_URL not configured, skip sending analytics")
        return

    try:
        async with httpx.AsyncClient(timeout=5.0) as client:
            await client.post(
                f"{ANALYTICS_SERVICE_URL}/events",
                json=event_data
            )
            print("Event sent to Analytics")
    except httpx.TimeoutException:
        print("Analytics service timeout")
    except httpx.RequestError as e:
        print("Cannot connect to Analytics:", e)


async def send_to_notification(event_data: dict):
    if not NOTIFICATION_SERVICE_URL:
        print("NOTIFICATION_SERVICE_URL not configured, skip sending notification")
        return

    notification_payload = {
        "alertType": event_data["type"],
        "message": event_data["message"],
        "source": event_data["source"],
        "priority": "HIGH"
    }

    try:
        async with httpx.AsyncClient(timeout=5.0) as client:
            await client.post(
                f"{NOTIFICATION_SERVICE_URL}/notify",
                json=notification_payload
            )
            print("Event sent to Notification")
    except httpx.TimeoutException:
        print("Notification service timeout")
    except httpx.RequestError as e:
        print("Cannot connect to Notification:", e)


async def create_event(db, event_type: str, message: str, source: str):
    event = Event(
        type=event_type,
        message=message,
        source=source
    )

    db.add(event)
    db.commit()
    db.refresh(event)

    event_data = {
        "id": event.id,
        "type": event.type,
        "message": event.message,
        "source": event.source,
        "time": event.time.isoformat()
    }

    await send_to_analytics(event_data)
    await send_to_notification(event_data)

    return event


def get_all_events(db):
    return db.query(Event).order_by(Event.id.desc()).all()


def get_event_by_id(db, event_id: int):
    return db.query(Event).filter(Event.id == event_id).first()


def create_manual_event(db, data):
    event = Event(
        type=data.type,
        message=data.message,
        source=data.source
    )

    db.add(event)
    db.commit()
    db.refresh(event)

    return event


def update_event(db, event_id: int, data):
    event = get_event_by_id(db, event_id)

    if not event:
        return None

    event.type = data.type
    event.message = data.message
    event.source = data.source

    db.commit()
    db.refresh(event)

    return event


def delete_event(db, event_id: int):
    event = get_event_by_id(db, event_id)

    if not event:
        return None

    db.delete(event)
    db.commit()

    return event