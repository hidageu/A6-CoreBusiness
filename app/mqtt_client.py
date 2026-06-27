import os
import json
import ssl
import paho.mqtt.client as mqtt

from app.database.db import SessionLocal
from app.models import Event


MQTT_BROKER_HOST = os.getenv("MQTT_BROKER_HOST")
MQTT_BROKER_PORT = int(os.getenv("MQTT_BROKER_PORT", "8883"))
MQTT_USERNAME = os.getenv("MQTT_USERNAME")
MQTT_PASSWORD = os.getenv("MQTT_PASSWORD")

MQTT_SENSOR_TOPIC = os.getenv("MQTT_SENSOR_TOPIC", "smart-campus/events/sensor")
MQTT_ACCESS_TOPIC = os.getenv("MQTT_ACCESS_TOPIC", "smart-campus/events/access")


def save_event(event_type: str, message: str, source: str):
    db = SessionLocal()
    try:
        event = Event(
            type=event_type,
            message=message,
            source=source
        )

        db.add(event)
        db.commit()
        db.refresh(event)

        print(f"Event saved: {event.type} - id={event.id}", flush=True)

    except Exception as e:
        print("Save event error:", e, flush=True)

    finally:
        db.close()


def handle_sensor_event(payload: dict):
    device_id = payload.get("device_id", "unknown-device")
    location = payload.get("location", "unknown-location")
    temperature = payload.get("temperature_c")
    co2 = payload.get("co2_ppm")
    smoke = payload.get("smoke_ppm")
    status = payload.get("status")
    alert_level = payload.get("alert_level")
    reason = payload.get("reason")

    print("Processing A1 sensor event:", payload, flush=True)

    if status in ["warning", "danger"] or alert_level in ["medium", "high"]:
        if reason == "temperature_too_high":
            save_event(
                event_type="HIGH_TEMPERATURE",
                message=f"Temperature too high: {temperature}°C at {location}",
                source=device_id
            )

        elif reason == "high_co2":
            save_event(
                event_type="HIGH_CO2",
                message=f"High CO2 level: {co2} ppm at {location}",
                source=device_id
            )

        elif reason == "smoke_detected":
            save_event(
                event_type="SMOKE_DETECTED",
                message=f"Smoke detected: {smoke} ppm at {location}",
                source=device_id
            )

        elif reason == "device_not_registered":
            save_event(
                event_type="INVALID_DEVICE",
                message=f"Invalid device detected: {device_id}",
                source=device_id
            )

        else:
            save_event(
                event_type="SENSOR_ALERT",
                message=f"Sensor alert from {device_id}, reason: {reason}",
                source=device_id
            )
    else:
        print("Sensor status normal, no event created", flush=True)


def handle_access_event(payload: dict):
    access_result = payload.get("access_result")
    status = payload.get("status")
    uid = payload.get("uid", "unknown")
    full_name = payload.get("full_name", "unknown")
    door_id = payload.get("door_id", "unknown-door")
    location = payload.get("location", "unknown-location")
    reason = payload.get("reason", "unknown-reason")

    print("Processing A3 access event:", payload, flush=True)

    if access_result == "denied" or status == "DENIED":
        save_event(
            event_type="ACCESS_DENIED",
            message=f"Access denied: {full_name}, UID {uid}, door {door_id}, location {location}, reason {reason}",
            source=door_id
        )
    else:
        print("Access granted, no event created", flush=True)


def on_connect(client, userdata, flags, rc):
    print("MQTT connected with code:", rc, flush=True)

    if rc == 0:
        client.subscribe(MQTT_SENSOR_TOPIC)
        client.subscribe(MQTT_ACCESS_TOPIC)

        print("Subscribed topic:", MQTT_SENSOR_TOPIC, flush=True)
        print("Subscribed topic:", MQTT_ACCESS_TOPIC, flush=True)

    else:
        print("MQTT connection failed", flush=True)


def on_message(client, userdata, msg):
    try:
        payload = json.loads(msg.payload.decode("utf-8"))
        topic = msg.topic

        print("MQTT message received", flush=True)
        print("Topic:", topic, flush=True)
        print("Payload:", payload, flush=True)

        if topic == MQTT_SENSOR_TOPIC:
            handle_sensor_event(payload)

        elif topic == MQTT_ACCESS_TOPIC:
            handle_access_event(payload)

        else:
            print("Unknown topic, ignored:", topic, flush=True)

    except Exception as e:
        print("MQTT processing error:", e, flush=True)


def start_mqtt_client():
    print("Starting MQTT client...", flush=True)

    if not MQTT_BROKER_HOST:
        print("MQTT_BROKER_HOST missing, MQTT skipped", flush=True)
        return

    if not MQTT_USERNAME or not MQTT_PASSWORD:
        print("MQTT_USERNAME or MQTT_PASSWORD missing, MQTT skipped", flush=True)
        return

    client = mqtt.Client()
    client.username_pw_set(MQTT_USERNAME, MQTT_PASSWORD)
    client.tls_set(cert_reqs=ssl.CERT_REQUIRED)

    client.on_connect = on_connect
    client.on_message = on_message

    print("Connecting MQTT broker:", MQTT_BROKER_HOST, flush=True)

    client.connect(MQTT_BROKER_HOST, MQTT_BROKER_PORT, 60)
    client.loop_start()