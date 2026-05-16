import os
import json
from playwright.sync_api import sync_playwright
from openai import OpenAI

client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

class LeadGenerator:
    def __init__(self):
        self.playwright = sync_playwright().start()
        self.browser = self.playwright.chromium.launch(headless=False)
        self.page = self.browser.new_page()
    
    def find_emails(self, company: str) -> dict:
        results = {"company": company, "emails": [], "contacts": []}
        
        # Google search
        self.page.goto("https://google.com")
        self.page.fill("textarea[name='q']", f"site:linkedin.com/company {company}")
        self.page.keyboard.press("Enter")
        
        # Try to get LinkedIn page
        try:
            linkedin_link = self.page.locator("a:has-text('LinkedIn'):visible").first
            if linkedin_link.count() > 0:
                linkedin_url = linkedin_link.get_attribute("href")
                
                # Extract emails from site
                self.page.goto(linkedin_url)
                content = self.page.content()
                
                import re
                emails = re.findall(r'[\w\.-]+@[\w\.-]+\.\w+', content)
                results["emails"] = list(set(emails))
        except:
            pass
        
        return results
    
    def generate_message(self, lead_data: dict, tone: str = "professional") -> str:
        prompt = f"""
        Write a personalized outreach message in Turkish to {lead_data.get('name', 'there')}.
        Company: {lead_data.get('company', '')}
        Value: AI automation can increase business efficiency
        Tone: {tone}
        Keep under 100 words.
        """
        
        return client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[{"role": "user", "content": prompt}]
        ).choices[0].message.content
    
    def close(self):
        self.browser.close()
        self.playwright.stop()

# FastAPI wrapper
from fastapi import FastAPI
app = FastAPI()

@app.post("/find")
async def find_company(company: str):
    gen = LeadGenerator()
    result = gen.find_emails(company)
    gen.close()
    return result

@app.post("/message")
async def generate_message(lead: dict):
    gen = LeadGenerator()
    message = gen.generate_message(lead)
    gen.close()
    return {"message": message}

if __name__ == "__main__":
    gen = LeadGenerator()
    result = gen.find_emails("Trendyol")
    print(json.dumps(result, indent=2))