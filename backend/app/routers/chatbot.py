from fastapi import APIRouter
import httpx
import os

router = APIRouter(prefix="/chatbot", tags=["chatbot"])

CHATBOT_SERVICE_URL = os.getenv("CHATBOT_SERVICE_URL", "http://localhost:8001")

@router.post("/message")
async def send_message(channel: str, message: str, user_id: str):
    async with httpx.AsyncClient() as client:
        resp = await client.post(
            f"{CHATBOT_SERVICE_URL}/chat",
            json={"channel": channel, "message": message, "user_id": user_id}
        )
    return resp.json()