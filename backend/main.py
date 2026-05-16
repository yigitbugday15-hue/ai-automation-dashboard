from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.routers import chatbot, workflow, pdf, leads, analytics

app = FastAPI(
    title="AI Automation SaaS API",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(chatbot.router)
app.include_router(workflow.router)
app.include_router(pdf.router)
app.include_router(leads.router)
app.include_router(analytics.router)