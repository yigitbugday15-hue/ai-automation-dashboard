from fastapi import APIRouter
import httpx
import os

router = APIRouter(prefix="/leads", tags=["leads"])

LEAD_URL = os.getenv("LEAD_URL", "http://localhost:8004")

@router.post("/find")
async def find_leads(company: str):
    async with httpx.AsyncClient() as client:
        resp = await client.post(f"{LEAD_URL}/find", json={"company": company})
    return resp.json()