# Reliable Webhook Delivery & Razorpay Payment System

A webhook processing and payment integration system built with **Python, FastAPI, PostgreSQL, and Razorpay**.

The project receives and processes GitHub and Razorpay webhook events, verifies webhook signatures, stores event data, handles duplicate deliveries, and tracks payment and order statuses.

## Live Demo

**Live Application:** https://reliable-webhook-delivery-system.onrender.com

## Features

- GitHub webhook integration.
- Razorpay payment gateway integration.
- Webhook signature verification.
- PostgreSQL database for persistent storage.
- Background event processing using FastAPI BackgroundTasks.
- Automatic retry mechanism for failed event processing.
- Duplicate webhook delivery detection.
- Razorpay order creation and payment verification.
- Order status tracking.
- Event and payment status monitoring.
- Logging for debugging and monitoring.
- Docker support and Render deployment.

## Technologies Used

- Python
- FastAPI
- PostgreSQL
- Psycopg
- Razorpay Python SDK
- HTML, CSS and JavaScript
- Uvicorn
- Python-dotenv
- Requests
- Docker
- Render
- Git and GitHub

## Project Structure

```text
Reliable-webhook-delivery-system/
│
├── main.py
├── static/
│   ├── index.html
│   └── index_backup.html
├── screenshots/
│   ├── 01-shop.png
│   ├── 02-checkout.png
│   ├── 03-order-status.png
│   ├── 04-events.png
│   └── 05-razorpay-demo.mp4
├── test_razorpay.py
├── requirements.txt
├── Dockerfile
├── .gitignore
└── README.md
```

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/` | Opens the application |
| POST | `/webhook` | Receives GitHub webhook events |
| POST | `/webhook/razorpay` | Receives Razorpay webhook events |
| GET | `/events` | Retrieves webhook events |
| GET | `/orders` | Retrieves orders |
| GET | `/orders/{order_id}` | Retrieves a specific order's status |
| POST | `/create-order` | Creates a Razorpay order |
| POST | `/create-razorpay-order` | Creates a Razorpay order |
| POST | `/verify-razorpay-payment` | Verifies Razorpay payment details |

## How It Works

### GitHub Webhook Flow

1. GitHub sends an event to the FastAPI webhook endpoint.
2. The application verifies the webhook signature.
3. The event is stored in PostgreSQL.
4. Background processing handles the event.
5. Failed processing attempts are retried.
6. Duplicate deliveries are detected and ignored.

### Razorpay Payment Flow

1. The customer opens the shop page.
2. The customer clicks **Buy Now**.
3. FastAPI creates a Razorpay order.
4. Razorpay Checkout opens for payment.
5. Razorpay sends a webhook notification to the application.
6. The application verifies the webhook signature.
7. Payment and order details are stored and updated in PostgreSQL.
8. The customer can check the order status.

## Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/habiba125web/Reliable-webhook-delivery-system.git
cd Reliable-webhook-delivery-system
```

### 2. Create a virtual environment

```bash
python -m venv .venv
```

Activate it on Windows:

```powershell
.venv\Scripts\Activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure environment variables

Create a `.env` file in the project root:

```env
WEBHOOK_SECRET=your_github_webhook_secret
RAZORPAY_WEBHOOK_SECRET=your_razorpay_webhook_secret
DATABASE_URL=your_postgresql_database_url
RAZORPAY_KEY_ID=your_razorpay_key_id
RAZORPAY_KEY_SECRET=your_razorpay_key_secret
```

Replace the placeholders with your own credentials.

**Important:** Never commit your `.env` file or expose API keys and webhook secrets publicly.

### 5. Run the application

```bash
uvicorn main:app --reload
```

Open the application at:

```text
http://127.0.0.1:8000
```

A PostgreSQL database and valid Razorpay credentials are required for the corresponding integrations.

## Screenshots

### Shop Page

![Shop Page](screenshots/01-shop.png)

### Razorpay Checkout

![Razorpay Checkout](screenshots/02-checkout.png)

### Order Status

![Order Status](screenshots/03-order-status.png)

### Webhook Event Processing

![Webhook Events](screenshots/04-events.png)

### Project Demo

[Watch the Razorpay Payment Demo](screenshots/05-razorpay-demo.mp4)

## Deployment

The application is deployed using **Render** with PostgreSQL for persistent database storage.

Live URL:

https://reliable-webhook-delivery-system.onrender.com

## Security

- GitHub webhook signatures are verified.
- Razorpay webhook signatures are verified.
- Sensitive credentials are stored in environment variables.
- The `.env` file is excluded from Git tracking.
- Duplicate webhook deliveries are handled to prevent repeated processing.

## Future Improvements

- Add user authentication.
- Improve the payment dashboard.
- Add advanced monitoring and analytics.
- Add automated integration tests.

## Author

Developed as a practical project to explore webhook processing, payment gateway integration, backend development, and reliable event handling.