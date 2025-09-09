from fastapi import FastAPI
from pydantic import BaseModel

app = FastAPI()

class NotifyRequest(BaseModel):
    email: str
    message: str

@app.post("/api/v1/notify")
async def notify(request: NotifyRequest):
    print(request.message)
    return {"status": "notified"}