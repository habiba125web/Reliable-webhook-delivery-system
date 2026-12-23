import os
from dotenv import load_dotenv
import logging
import hmac
import hashlib
import json
import sqlite3

from datetime import datetime
from pydantic import BaseModel, ValidationError
from fastapi import FastAPI, HTTPException, Request


# Logging configuration
logging.basicConfig(
    filename="webhook.log",
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)


load_dotenv(dotenv_path=".env")
WEBHOOK_SECRET = os.getenv("WEBHOOK_SECRET")
if not WEBHOOK_SECRET:
    raise ValueError("WEBHOOK_SECRET is missing from .env file")


app = FastAPI()


# Verify GitHub signature
def verify_signature(payload: bytes, signature: str):
    expected_signature = "sha256=" + hmac.new(
        WEBHOOK_SECRET.encode(),
        payload,
        hashlib.sha256
    ).hexdigest()

    return hmac.compare_digest(expected_signature, signature)


class WebhookPayload(BaseModel):
    ref: str
    before: str
    after: str
    repository: dict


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
async def receive_webhook(request: Request):

    logging.info("Webhook request received")

    signature = request.headers.get("X-Hub-Signature-256")

    if not signature:
        logging.warning("Webhook rejected: Missing signature")
        raise HTTPException(
            status_code=401,
            detail="Missing signature"
        )

    payload = await request.body()

    if not verify_signature(payload, signature):
        logging.warning("Webhook rejected: Invalid signature")
        raise HTTPException(
            status_code=401,
            detail="Invalid signature"
        )

    logging.info("Webhook signature verified successfully")

    try:
        data = json.loads(payload)
        validated_data = WebhookPayload.model_validate(data)

    except (json.JSONDecodeError, ValidationError):
        logging.warning("Webhook rejected: Invalid webhook data")
        raise HTTPException(
            status_code=400,
            detail="Invalid webhook data"
        )

    # Database error handling
    conn = None

    try:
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
        conn = None

    except sqlite3.Error:
        logging.exception("Database error while saving webhook")

        if conn:
            conn.close()

        raise HTTPException(
            status_code=500,
            detail="Database error"
        )

    logging.info("Webhook event saved to database successfully")

    return {
        "message": "Webhook received and saved successfully"
    }


# Display saved events
@app.get("/events")
def get_events():

    conn = sqlite3.connect("events.db")

    cursor = conn.execute("SELECT * FROM events")

    events = cursor.fetchall()

    conn.close()

    return {"events": events}
