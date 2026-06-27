import time
from fastapi import FastAPI
from app.routers import health, iot, vision, events
from app.database.db import engine, Base
from app import models
from app.mqtt_client import start_mqtt_client

print("MAIN PY LOADED", flush=True)

app = FastAPI(
    title="A6 Core Business Service",
    description="Smart Campus Operations Platform",
    version="1.0.0"
)

@app.on_event("startup")
def startup():
    print("STARTUP FUNCTION RUNNING", flush=True)

    for i in range(10):
        try:
            Base.metadata.create_all(bind=engine)
            print("Database tables created successfully", flush=True)
            break
        except Exception as e:
            print("Database not ready, retrying...", e, flush=True)
            time.sleep(2)

    start_mqtt_client()

app.include_router(health.router, tags=["Health"])
app.include_router(iot.router, tags=["IoT Integration"])
app.include_router(vision.router, tags=["Vision Integration"])
app.include_router(events.router, tags=["Events"])