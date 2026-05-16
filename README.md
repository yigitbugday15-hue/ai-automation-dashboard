# AI Automation SaaS Dashboard

Kapsamlı AI otomasyon platformu - Chatbot, Workflow, PDF AI, Lead Generation ve Analytics.

## 🚀 Servisler

| Servis | Açıklama | Teknoloji |
|--------|---------|-----------|
| **Chatbot Service** | WhatsApp, Web, Instagram DM | Python, FastAPI, OpenAI |
| **Workflow Engine** | Gmail → AI Summary → Notion → Slack | Celery, FastAPI, React |
| **PDF Intelligence** | PDF analiz, özet, Q&A, veri çıkarma | OCR, Vector DB, LLM |
| **Lead Generator** | Şirket scrape, email bulma, outreach | Playwright, OpenAI |
| **Analytics Dashboard** | İşlem takibi, metrikler | React, FastAPI |

## 📁 Proje Yapısı

```
ai-automation-dashboard/
├── backend/          # FastAPI ana API
├── frontend/         # React dashboard
├── ai-services/
│   ├── chatbot/      # Multi-channel chatbot
│   ├── workflow/     # Automation engine  
│   ├── pdf-ai/       # PDF processing
│   └── lead-gen/     # Lead generation
└── docs/             # Dokümantasyon
```

## 🛠️ Hızlı Başlangıç

```bash
# 1. Ortam değişkenlerini ayarla
cp .env.example .env
# OPENAI_API_KEY, NOTION_TOKEN, SLACK_WEBHOOK doldur

# 2. Docker ile başlat
docker-compose up -d

# 3. Servislere eriş
# Backend: http://localhost:8000
# Chatbot: http://localhost:8001
# Frontend: http://localhost:3000
```

## 🔑 Ortam Değişkenleri (.env)

```env
# API Keys
OPENAI_API_KEY=sk-...

# Services
NOTION_TOKEN=secret_...
NOTION_DB_ID=...
SLACK_WEBHOOK=https://hooks.slack.com/...
WHATSAPP_VERIFY_TOKEN=your_verify_token

# Database
DATABASE_URL=postgresql://postgres:postgres@localhost:5432/ai_dashboard
REDIS_URL=redis://localhost:6379
```

## 📊 API Endpoints

### Chatbot
```bash
POST /chatbot/message
{
  "channel": "whatsapp",
  "message": "Merhaba",
  "user_id": "123"
}
```

### PDF AI
```bash
POST /pdf/upload
POST /pdf/ask
{
  "question": "Fatura tutarı nedir?",
  "filename": "fatura.pdf"
}
```

### Workflow
```bash
POST /workflow/trigger
{
  "name": "email_to_notion",
  "payload": {...}
}
```

## 🏗️ Geliştirme

```bash
# Backend geliştirme
cd backend && uvicorn main:app --reload

# Chatbot servis
cd ai-services/chatbot && uvicorn app:app --port 8001 --reload

# Frontend
cd frontend && npm run dev
```

## 🚀 Production Deployment

```bash
# Build images
docker-compose build

# Deploy
docker-compose up -d
```

## 📈 Roadmap

- [ ] Voice support (Whisper API)
- [ ] Multi-agent system (CrewAI)
- [ ] Vector DB clustering
- [ ] Custom workflow builder UI
- [ ] Billing & subscriptions