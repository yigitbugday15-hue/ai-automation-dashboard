from fastapi import APIRouter
import httpx
import os

router = APIRouter(prefix="/workflow", tags=["workflow"])

WORKFLOW_URL = os.getenv("WORKFLOW_URL", "http://localhost:8002")

@router.post("/trigger")
async def trigger_workflow(name: str, payload: dict):
    async with httpx.AsyncClient() as client:
        resp = await client.post(f"{WORKFLOW_URL}/workflow/{name}", json=payload)
    return resp.json()