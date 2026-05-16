from fastapi import APIRouter
import httpx
import os

router = APIRouter(prefix="/pdf", tags=["pdf"])

PDF_URL = os.getenv("PDF_URL", "http://localhost:8003")

@router.post("/upload")
async def upload_pdf(file_url: str, filename: str):
    async with httpx.AsyncClient() as client:
        resp = await client.post(f"{PDF_URL}/upload", json={"file": file_url, "filename": filename})
    return resp.json()

@router.post("/ask")
async def ask_pdf(question: str, filename: str):
    async with httpx.AsyncClient() as client:
        resp = await client.post(f"{PDF_URL}/ask", json={"question": question, "filename": filename})
    return resp.json()