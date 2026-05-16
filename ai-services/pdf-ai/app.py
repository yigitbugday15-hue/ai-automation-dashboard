import os
import fitz
import pytesseract
from PIL import Image
from fastapi import FastAPI, UploadFile
from openai import OpenAI
import chromadb

app = FastAPI(title="PDF Intelligence Service")

client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
chroma_client = chromadb.PersistentClient(path="./chroma_db")
collection = chroma_client.get_or_create_collection("pdf_knowledge")

def extract_text_with_ocr(pdf_bytes: bytes) -> str:
    text = ""
    doc = fitz.open(stream=pdf_bytes, filetype="pdf")
    
    for page_num in range(len(doc)):
        page = doc[page_num]
        page_text = page.get_text()
        
        if page_text.strip():
            text += page_text
        else:
            # OCR fallback
            pix = page.get_pixmap()
            img = Image.frombytes("RGB", [pix.width, pix.height], pix.samples)
            text += pytesseract.image_to_string(img)
    
    return text

@app.post("/upload")
async def upload_pdf(file: UploadFile):
    content = await file.read()
    text = extract_text_with_ocr(content)
    
    paragraphs = [p.strip() for p in text.split("\n\n") if len(p.strip()) > 50]
    
    for i, para in enumerate(paragraphs):
        embedding = client.embeddings.create(
            model="text-embedding-3-small",
            input=para[:8000]
        ).data[0].embedding
        
        collection.add(
            ids=[f"{file.filename}_{i}"],
            documents=[para],
            embeddings=[embedding],
            metadatas=[{"filename": file.filename, "page": i // 5 + 1}]
        )
    
    return {"status": "uploaded", "chunks": len(paragraphs)}

@app.post("/ask")
async def ask_pdf(question: str, filename: str):
    q_emb = client.embeddings.create(
        model="text-embedding-3-small",
        input=question
    ).data[0].embedding
    
    results = collection.query(
        query_embeddings=[q_emb],
        n_results=5,
        where={"filename": filename}
    )
    
    context = "\n".join(results["documents"][0])
    
    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[
            {"role": "system", "content": f"Answer based ONLY on this context:\n\n{context}"},
            {"role": "user", "content": question}
        ]
    )
    
    return {"answer": response.choices[0].message.content, "sources": results["ids"][0]}