
import os
from dotenv import load_dotenv
import logging
import hmac
import hashlib
import json
import sqlite3
import time

from datetime import datetime
from fastapi import FastAPI, HTTPException, Request, BackgroundTasks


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


# Create database table
def create_table():
    conn = sqlite3.connect("events.db")

    conn.execute("""
        CREATE TABLE IF NOT EXISTS events (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            source TEXT,
            payload TEXT,
            received_at TEXT,
            delivery_id TEXT,
            status TEXT DEFAULT 'pending'
        )
    """)

    cursor = conn.execute("PRAGMA table_info(events)")
    columns = [row[1] for row in cursor.fetchall()]

    if "delivery_id" not in columns:
        conn.execute(
            "ALTER TABLE events ADD COLUMN delivery_id TEXT"
        )

    if "status" not in columns:
        conn.execute(
            "ALTER TABLE events ADD COLUMN status TEXT DEFAULT 'pending'"
        )

    if "event_type" not in columns:
        conn.execute(
            "ALTER TABLE events ADD COLUMN event_type TEXT"
        )

    conn.execute("""
        CREATE UNIQUE INDEX IF NOT EXISTS idx_events_delivery_id
        ON events(delivery_id)
    """)

    conn.commit()
    conn.close()


create_table()



# Process webhook event
# Process webhook event
def process_event(event_id):
    
    logging.info(f"Processing started for event: {event_id}")

    conn = sqlite3.connect("events.db")

    try:
        cursor = conn.execute(
            "SELECT event_type, payload FROM events WHERE id = ?",
            (event_id,)
        )

        event = cursor.fetchone()

        if event is None:
            raise ValueError(f"Event not found: {event_id}")

        event_type, payload = event
        data = json.loads(payload)

        logging.info(f"Event type: {event_type}")

        if event_type == "push":
            logging.info(
                f"Processing GitHub push event for repository: "
                f"{data['repository']['name']}"
            )

        elif event_type == "star":
            logging.info(
                f"Processing GitHub star event for repository: "
                f"{data['repository']['name']}"
            )

        else:
            raise ValueError(f"Unsupported event type: {event_type}")

        conn.execute(
            "UPDATE events SET status = ? WHERE id = ?",
            ("processed", event_id)
        )

        conn.commit()

        logging.info(f"Event processed successfully: {event_id}")

    finally:
        conn.close()


# Retry failed processing
def process_with_retries(event_id):
    delays = [1, 2, 4]

    for attempt in range(4):
        try:
            logging.info(
                f"Attempt {attempt + 1} for event: {event_id}"
            )

            process_event(event_id)
            return

        except Exception:
            logging.exception(
                f"Attempt {attempt + 1} failed for event: {event_id}"
            )

            if attempt < 3:
                delay = delays[attempt]

                logging.info(
                    f"Retrying event {event_id} after {delay} seconds"
                )

                time.sleep(delay)

    # All attempts failed
    conn = sqlite3.connect("events.db")

    try:
        conn.execute(
            "UPDATE events SET status = ? WHERE id = ?",
            ("failed", event_id)
        )

        conn.commit()

        logging.error(
            f"Event permanently failed after 4 attempts: {event_id}"
        )

    finally:
        conn.close()


@app.get("/")
def home():
    return {"message": "running"}


# Receive and store webhook
@app.post("/webhook")
async def receive_webhook(
    request: Request,
    background_tasks: BackgroundTasks
):
    logging.info("Webhook request received")

    signature = request.headers.get("X-Hub-Signature-256")
    delivery_id = request.headers.get("X-GitHub-Delivery")
    event_type = request.headers.get("X-GitHub-Event")

    if not signature:
        logging.warning("Webhook rejected: Missing signature")
        raise HTTPException(status_code=401, detail="Missing signature")

    if not delivery_id:
        logging.warning("Webhook rejected: Missing delivery ID")
        raise HTTPException(status_code=400, detail="Missing delivery ID")

    payload = await request.body()

    if not verify_signature(payload, signature):
        logging.warning("Webhook rejected: Invalid signature")
        raise HTTPException(status_code=401, detail="Invalid signature")

    logging.info("Webhook signature verified successfully")

    try:
        data = json.loads(payload)

        if not isinstance(data, dict) or not isinstance(
            data.get("repository"), dict
        ):
            raise ValueError("Invalid webhook structure")

    except (json.JSONDecodeError, ValueError):
        logging.warning("Webhook rejected: Invalid webhook data")
        raise HTTPException(status_code=400, detail="Invalid webhook data")

    conn = None

    try:
        conn = sqlite3.connect("events.db")

        cursor = conn.execute(
            """
            INSERT OR IGNORE INTO events
            (source, event_type, payload, received_at, delivery_id, status)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (
                "GitHub",
                event_type,
                json.dumps(data),
                datetime.now().isoformat(),
                delivery_id,
                "pending"
            )
        )

        conn.commit()

        if cursor.rowcount == 0:
            logging.info("Duplicate webhook delivery ignored")
            return {"message": "Duplicate webhook ignored"}

        event_id = cursor.lastrowid

    except sqlite3.Error:
        logging.exception("Database error while saving webhook")
        raise HTTPException(status_code=500, detail="Database error")

    finally:
        if conn:
            conn.close()

    logging.info(f"Webhook event saved successfully: {event_id}")

    # Schedule retry-enabled background processing
    background_tasks.add_task(process_with_retries, event_id)

    logging.info(f"Background task scheduled for event: {event_id}")

    return {
        "message": "Webhook received and saved successfully",
        "event_id": event_id,
        "status": "pending"
    }


# Display saved events with optional status filter
@app.get("/events")
def get_events(status: str = None):
    conn = sqlite3.connect("events.db")

    try:
        if status:
            cursor = conn.execute(
                "SELECT * FROM events WHERE status = ?",
                (status,)
            )
        else:
            cursor = conn.execute("SELECT * FROM events")

        events = cursor.fetchall()

    finally:
        conn.close()

    return {"events": events}
