import os
import hmac
import hashlib
import json
from dotenv import load_dotenv
from urllib.request import Request, urlopen
from urllib.error import HTTPError, URLError

load_dotenv()

secret = os.getenv("RAZORPAY_WEBHOOK_SECRET", "").strip()

if not secret:
    raise ValueError("RAZORPAY_WEBHOOK_SECRET is missing from .env")

payload = json.dumps(
    {
        "event": "order.paid",
        "payload": {
            "order": {
                "entity": {
                    "id": "order_test_003",
                    "amount": 100000,
                    "currency": "INR",
                    "status": "paid"
                }
            }
        }
    },
    separators=(",", ":")
).encode("utf-8")

signature = hmac.new(
    secret.encode("utf-8"),
    payload,
    hashlib.sha256
).hexdigest()

request = Request(
    "http://127.0.0.1:8000/webhook/razorpay",
    data=payload,
        headers={
        "Content-Type": "application/json",
        "X-Razorpay-Signature": signature,
        "x-razorpay-event-id": "test_order_paid_004"
    },
    method="POST"
)

try:
    with urlopen(request) as response:
        print("Status:", response.status)
        print("Response:", response.read().decode())
except HTTPError as error:
    print("Status:", error.code)
    print("Response:", error.read().decode())
except URLError as error:
    print("Connection error:", error.reason)