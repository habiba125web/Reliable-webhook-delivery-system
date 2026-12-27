# GitHub Webhook Processing System

A Python-based webhook processing system built using FastAPI. It receives GitHub webhook events, verifies their signatures, stores event data in SQLite, and processes events in the background with automatic retries.

## Features

- **Signature Verification:** Validates incoming GitHub webhook requests using HMAC SHA-256.
- **Event Storage:** Stores webhook data in an SQLite database.
- **Background Processing:** Processes events without delaying the webhook response.
- **Retry Mechanism:** Automatically retries failed events with increasing delays.
- **Duplicate Detection:** Prevents duplicate webhook deliveries using delivery IDs.
- **Logging:** Records webhook activity, processing results, and errors.

## Technologies Used

- Python
- FastAPI
- SQLite
- Uvicorn
- Python-dotenv
- Git and GitHub

## Project Setup

### 1. Clone the repository

```bash
git clone https://github.com/habiba125web/Reliable-webhook-delivery-system.git
cd webhook-system
```

### 2. Create a virtual environment

```bash
python -m venv .venv
```

### 3. Activate the environment

Windows:

```bash
.venv\Scripts\activate
```

### 4. Install dependencies

```bash
pip install -r requirements.txt
```

### 5. Configure environment variables

Create a `.env` file in the project folder:

```env
WEBHOOK_SECRET=your_github_webhook_secret
```

### 6. Run the application

```bash
uvicorn main:app --reload
```

The application will run at:

`http://127.0.0.1:8000`

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/` | Checks application status |
| POST | `/webhook` | Receives GitHub webhook events |
| GET | `/events` | Displays stored events |
| GET | `/events?status=processed` | Filters events by status |

## Example Webhook Response

```json
{
  "message": "Webhook received and saved successfully",
  "event_id": 1,
  "status": "pending"
}
```

## Event Processing

1. GitHub sends a webhook event.
2. The system verifies its signature.
3. The event is validated and stored in SQLite.
4. Background processing begins.
5. Failed processing attempts are automatically retried.
6. The event status is updated to `processed` or `failed`.

## Security

The webhook secret is stored in an environment variable and should never be committed to GitHub.

## Future Improvements

- Cloud deployment
- Persistent production database
- Advanced monitoring and alerting
Retry testing in progress.
