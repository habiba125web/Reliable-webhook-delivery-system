from fastapi import FastAPI, Request

app = FastAPI()

@app.get("/")
def home():
    return {"message": "running"}

@app.post("/webhook")
async def receive_webhook(data: dict):
    print("Received webhook:", data)
    return {"message": "Webhook received successfully"}