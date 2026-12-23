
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


# Load environment variables
load_dotenv(dotenv_path=".env")
WEBHOOK_SECRET = os.getenv("WEBHOOK_SECRET")

if not WEBHOOK_SECRET:
    raise ValueError("WEBHOOK_SECRET is missing from .env file")


# Logging configuration
logging.basicConfig(
    filename="webhook.log",
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)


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
            received_at TEXT,
            delivery_id TEXT
        )
    """)

    # Update an existing database if needed
    cursor = conn.execute("PRAGMA table_info(events)")
    columns = [row[1] for row in cursor.fetchall()]

    if "delivery_id" not in columns:
        conn.execute(
            "ALTER TABLE events ADD COLUMN delivery_id TEXT"
        )

    # Prevent duplicate delivery IDs
    conn.execute("""
        CREATE UNIQUE INDEX IF NOT EXISTS idx_events_delivery_id
        ON events(delivery_id)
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
    delivery_id = request.headers.get("X-GitHub-Delivery")

    if not signature:
        logging.warning("Webhook rejected: Missing signature")
        raise HTTPException(
            status_code=401,
            detail="Missing signature"
        )

    if not delivery_id:
        logging.warning("Webhook rejected: Missing delivery ID")
        raise HTTPException(
            status_code=400,
            detail="Missing delivery ID"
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

    # Save webhook with duplicate prevention
    conn = None

    try:
        conn = sqlite3.connect("events.db")

        cursor = conn.execute(
            """
            INSERT OR IGNORE INTO events
            (source, payload, received_at, delivery_id)
            VALUES (?, ?, ?, ?)
            """,
            (
                "GitHub",
                json.dumps(validated_data.model_dump()),
                datetime.now().isoformat(),
                delivery_id
            )
        )

        conn.commit()

        if cursor.rowcount == 0:
            logging.info("Duplicate webhook delivery ignored")

            return {
                "message": "Duplicate webhook ignored"
            }

    except sqlite3.Error:
        logging.exception("Database error while saving webhook")

        if conn:
            conn.close()

        raise HTTPException(
            status_code=500,
            detail="Database error"
        )

    finally:
        if conn:
            conn.close()

    logging.info("Webhook event saved successfully")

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
