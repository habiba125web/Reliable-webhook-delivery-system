
import os
import hmac
import hashlib
import json
from dotenv import load_dotenv
from urllib.request import Request, urlopen
from urllib.error import HTTPError, URLError

load_dotenv(override=True)

secret = os.getenv("RAZORPAY_WEBHOOK_SECRET", "").strip()

if not secret:
    raise ValueError("RAZORPAY_WEBHOOK_SECRET is missing from .env")

BASE_URL="https://reliable-webhook-delivery-system.onrender.com/webhook/razorpay"

events = [
    {
        "event": "payment.captured",
        "payment": {
            "id": "pay_test_101",
            "order_id": "order_test_101",
            "amount": 100000,
            "currency": "INR"
        }
    },
    {
    "event": "payment.failed",
    "payment": {
        "id": "pay_test_101",
        "order_id": "order_test_101",
        "amount": 100000,
        "currency": "INR"
    }
},
    {
        "event": "order.paid",
        "order": {
            "id": "order_test_103",
            "amount": 300000,
            "currency": "INR",
            "status": "paid"
        }
    }
]


def send_event(event, event_id):
    event_type = event["event"]

    if event_type == "order.paid":
        payload_data = {
            "event": event_type,
            "payload": {
                "order": {
                    "entity": event["order"]
                }
            }
        }
    else:
        payload_data = {
            "event": event_type,
            "payload": {
                "payment": {
                    "entity": event["payment"]
                }
            }
        }

    payload = json.dumps(
        payload_data,
        separators=(",", ":")
    ).encode("utf-8")

    signature = hmac.new(
        secret.encode("utf-8"),
        payload,
        hashlib.sha256
    ).hexdigest()

    request = Request(
        BASE_URL,
        data=payload,
        headers={
            "Content-Type": "application/json",
            "X-Razorpay-Signature": signature,
            "x-razorpay-event-id": event_id
        },
        method="POST"
    )

    try:
        with urlopen(request) as response:
            print(
                event_type,
                "| Event ID:", event_id,
                "| Status:", response.status,
                "| Response:", response.read().decode()
            )

    except HTTPError as error:
        print("HTTP Error:", error.code)
        print(error.read().decode())

    except URLError as error:
        print("Connection Error:", error.reason)


print("\n--- Testing Razorpay Events ---")

for index, event in enumerate(events, start=1):
    send_event(event, f"status_guard_test_20261230_{index}")

print("\n--- Testing Duplicate Event ---")

send_event(events[0], "duplicate_check_20261230_01")
send_event(events[0], "duplicate_check_20261230_01")

print("\n--- All Test Requests Sent ---")

send_event(events[0], "test_payment_event_1")

print("\n--- All Test Requests Sent ---")
print("\n--- Testing Bad Payload ---")

payload = b"not-json"

signature = hmac.new(
    secret.encode("utf-8"),
    payload,
    hashlib.sha256
).hexdigest()

request = Request(
        BASE_URL,
    data=payload,
    headers={
        "Content-Type": "application/json",
        "X-Razorpay-Signature": signature,
        "x-razorpay-event-id": "bad_payload_test_01"
    },
    method="POST"
)

try:
    with urlopen(request) as response:
        print("Status:", response.status)
except HTTPError as error:
    print("Status:", error.code)
    print(error.read().decode())
