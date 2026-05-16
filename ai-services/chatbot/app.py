import os
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import Dict, Optional
import redis.asyncio as redis
from openai import OpenAI

app = FastAPI(title="AI Chatbot Service")

# Redis for session memory
redis_client = redis.from_url(os.getenv("REDIS_URL", "redis://localhost:6379"))

# OpenAI client
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

class ChatRequest(BaseModel):
    channel: str  # whatsapp, web, instagram
    message: str
    user_id: str
    language: Optional[str] = "tr"

class ChatResponse(BaseModel):
    reply: str
    intent: str
    handoff: bool = False

# FAQ learning - stores in Redis
FAQ_KEY = "faq_learning"

@app.post("/chat")
async def chat(request: ChatRequest):
    # Get conversation history
    history_key = f"history:{request.user_id}:{request.channel}"
    history_raw = await redis_client.lrange(history_key, 0, 10)
    history = [{"role": "user" if i % 2 == 0 else "assistant", "content": h.decode()} 
               for i, h in enumerate(history_raw)]
    
    # Check FAQ first
    faq = await check_faq(request.message)
    if faq:
        reply = faq["answer"]
        await save_to_history(history_key, request.message, reply)
        return {"reply": reply, "intent": "faq", "handoff": False}
    
    # AI response
    messages = [
        {"role": "system", "content": get_system_prompt(request.language)},
        *history,
        {"role": "user", "content": request.message}
    ]
    
    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=messages,
        temperature=0.7
    )
    
    reply = response.choices[0].message.content
    
    # Learn from conversation
    await learn_from_chat(request.message, reply)
    
    # Save history
    await save_to_history(history_key, request.message, reply)
    
    # Check for handoff
    handoff = await check_handoff(request.message)
    
    return {"reply": reply, "intent": "ai", "handoff": handoff}

async def save_to_history(key: str, user_msg: str, ai_reply: str):
    await redis_client.lpush(key, ai_reply, user_msg)
    await redis_client.ltrim(key, 0, 20)

async def check_faq(message: str) -> Optional[Dict]:
    # Simple FAQ lookup - can be enhanced with embeddings
    faqs = await redis_client.hgetall(FAQ_KEY)
    msg_lower = message.lower()
    for q, a in faqs.items():
        if q.decode().lower() in msg_lower:
            return {"question": q.decode(), "answer": a.decode()}
    return None

async def learn_from_chat(question: str, answer: str):
    # Store Q&A pair for FAQ learning
    key = f"faq_raw:{hash(question)}"
    await redis_client.hset(FAQ_KEY, question, answer)

async def check_handoff(message: str) -> bool:
    handoff_keywords = ["insan", "temsilci", "garson", "help", "yardım", " Problem"]
    return any(kw in message.lower() for kw in handoff_keywords)

def get_system_prompt(language: str) -> str:
    prompts = {
        "tr": "Sen yardımsever bir AI asistanısın. Kısa ve net yanıtlar ver.",
        "en": "You are a helpful AI assistant. Give short and clear answers.",
        "es": "Eres un asistente AI útil. Da respuestas cortas y claras."
    }
    return prompts.get(language, prompts["en"])