import os
import hashlib
from fastapi import FastAPI, HTTPException, Request
from pydantic import BaseModel
from typing import Dict, Optional
import redis.asyncio as redis
from openai import OpenAI

app = FastAPI(title="AI Chatbot Service")

redis_client = redis.from_url(os.getenv("REDIS_URL", "redis://localhost:6379"))
openai_client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

class ChatRequest(BaseModel):
    channel: str
    message: str
    user_id: str
    language: Optional[str] = "tr"

# WhatsApp Webhook Verification
@app.get("/webhook/whatsapp")
async def verify_webhook(request: Request):
    mode = request.query_params.get("hub.mode")
    token = request.query_params.get("hub.verify_token")
    challenge = request.query_params.get("hub.challenge")
    
    if mode == "subscribe" and token == os.getenv("WHATSAPP_VERIFY_TOKEN"):
        return int(challenge)
    return "Forbidden", 403

@app.post("/webhook/whatsapp")
async def whatsapp_webhook(request: Request):
    data = await request.json()
    
    # Extract message from WhatsApp webhook
    try:
        entry = data["entry"][0]
        changes = entry["changes"][0]
        value = changes["value"]
        messages = value.get("messages", [])
        
        for msg in messages:
            user_id = msg["from"]
            text = msg["text"]["body"]
            
            # Process with AI
            response = await process_message({
                "channel": "whatsapp",
                "message": text,
                "user_id": user_id
            })
            
            # Send reply via WhatsApp API (mock)
            await send_whatsapp_reply(user_id, response["reply"])
    
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))
    
    return {"status": "ok"}

async def send_whatsapp_reply(to: str, message: str):
    # Mock - replace with actual WhatsApp Business API
    print(f"Sending to {to}: {message}")

async def process_message(request: Dict):
    history_key = f"history:{request['user_id']}:{request['channel']}"
    history_raw = await redis_client.lrange(history_key, 0, 10)
    history = [{"role": "user" if i % 2 == 0 else "assistant", "content": h.decode()} 
               for i, h in enumerate(history_raw)]
    
    messages = [
        {"role": "system", "content": get_system_prompt(request.get("language", "tr"))},
        *history,
        {"role": "user", "content": request["message"]}
    ]
    
    response = openai_client.chat.completions.create(
        model="gpt-4o-mini",
        messages=messages,
        temperature=0.7
    )
    
    reply = response.choices[0].message.content
    
    # FAQ learning
    await update_faq_cache(request["message"], reply)
    
    # Save history
    await redis_client.lpush(history_key, reply, request["message"])
    await redis_client.ltrim(history_key, 0, 20)
    
    return {"reply": reply}

FAQ_KEY = "faq_cache"

async def update_faq_cache(question: str, answer: str):
    q_hash = hashlib.md5(question.encode()).hexdigest()
    await redis_client.hset(FAQ_KEY, q_hash, f"{question}|{answer}")

def get_system_prompt(language: str) -> str:
    prompts = {
        "tr": "Sen yardımsever bir AI asistanısın. Kısa ve net yanıtlar ver.",
        "en": "You are a helpful AI assistant.",
        "es": "Eres un asistente AI útil."
    }
    return prompts.get(language, prompts["en"])