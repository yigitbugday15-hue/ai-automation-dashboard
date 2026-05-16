import os
from celery import Celery
from openai import OpenAI
import httpx
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build

app = Celery('workflow', broker=os.getenv('REDIS_URL', 'redis://localhost:6379'))
openai = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

@app.task
def process_email_to_notion(email_data: dict):
    # AI summary
    summary = openai.chat.completions.create(
        model="gpt-4o-mini",
        messages=[
            {"role": "system", "content": "Summarize in 3 bullet points with action items"},
            {"role": "user", "content": email_data.get("body", "")}
        ]
    ).choices[0].message.content
    
    # Notion API
    notion_resp = httpx.post(
        "https://api.notion.com/v1/pages",
        headers={
            "Authorization": f"Bearer {os.getenv('NOTION_TOKEN')}",
            "Notion-Version": "2022-06-28"
        },
        json={
            "parent": {"database_id": os.getenv("NOTION_DB_ID")},
            "properties": {
                "Title": {"title": [{"text": {"content": email_data.get("subject", "")}}]},
                "Summary": {"rich_text": [{"text": {"content": summary}}]},
                "From": {"email": email_data.get("from", "")}
            }
        }
    )
    
    # Slack notification
    httpx.post(os.getenv("SLACK_WEBHOOK", ""), json={
        "text": f"📧 {email_data.get('subject')} processed - Notion entry created"
    })
    
    return {"status": "completed", "notion_id": notion_resp.json().get("id")}

@app.task
def gmail_watch():
    creds = Credentials(token=os.getenv("GMAIL_TOKEN"))
    service = build('gmail', 'v1', credentials=creds)
    
    results = service.users().messages().list(userId='me', q='is:unread').execute()
    messages = results.get('messages', [])
    
    for msg in messages[:5]:
        msg_data = service.users().messages().get(userId='me', id=msg['id']).execute()
        subject = next((h['value'] for h in msg_data['payload']['headers'] if h['name'] == 'Subject'), '')
        sender = next((h['value'] for h in msg_data['payload']['headers'] if h['name'] == 'From'), '')
        
        process_email_to_notion.delay({
            "subject": subject,
            "from": sender,
            "body": msg_data.get('snippet', '')
        })
        
        service.users().messages().modify(userId='me', id=msg['id'], body={'removeLabelIds': ['UNREAD']}).execute()
    
    return {"processed": len(messages)}