from pydantic import BaseModel, ValidationError
from fastapi import HTTPException
import json
from datetime import datetime
from fastapi import FastAPI, Body
import sqlite3
import json
from datetime import datetime

app = FastAPI()
class WebhookPayload(BaseModel):
    event: str
    message: str


# Create database table
def create_table():
    conn = sqlite3.connect("events.db")

    conn.execute("""
        CREATE TABLE IF NOT EXISTS events (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            source TEXT,
            payload TEXT,
            received_at TEXT
        )
    """)

    conn.commit()
    conn.close()


create_table()


@app.get("/")
def home():
    return {"message": "running"}


# Receive and store webhook
@app.post("/webhook")
async def receive_webhook(data: dict = Body(...)):

    try:
        validated_data = WebhookPayload.model_validate(data)

    except ValidationError:
        raise HTTPException(
            status_code=400,
            detail="Invalid webhook data"
        )

    conn = sqlite3.connect("events.db")

    conn.execute(
        "INSERT INTO events (source, payload, received_at) VALUES (?, ?, ?)",
        (
            "GitHub",
            json.dumps(validated_data.model_dump()),
            datetime.now().isoformat()
        )
    )

    conn.commit()
    conn.close()

    return {"message": "Webhook received and saved successfully"}


# Display saved events
@app.get("/events")
def get_events():

    conn = sqlite3.connect("events.db")

    cursor = conn.execute("SELECT * FROM events")

    events = cursor.fetchall()

    conn.close()

    return {"events": events}
