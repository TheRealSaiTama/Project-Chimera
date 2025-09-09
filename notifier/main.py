from fastapi import FastAPI
from pydantic import BaseModel, EmailStr

class Notification(BaseModel):
    email: EmailStr
    message: str

app = FastAPI()

@app.post("/api/v1/notify")
async def notify(payload: Notification):
    print(f"Email: {payload.email}, Message: {payload.message}")
    return {"status": "sent"}