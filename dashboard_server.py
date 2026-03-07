from fastapi import FastAPI, BackgroundTasks, Request
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse, JSONResponse
from pydantic import BaseModel
from typing import List
import uvicorn
import os
import subprocess
import logging
import json
from src.email_dispatcher import send_newsletter

# Setup Logging
import logging
import json
import datetime
from src.email_dispatcher import send_newsletter

# Setup Logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("DashboardServer")

HISTORY_FILE = "results/sent_history.json"

app = FastAPI(title="Vendor Insights Dashboard Server")

# Mount the results directory as static files
# This allows access to index.html, style.css, dashboard.js, and JSON data
RESULTS_DIR = os.path.join(os.getcwd(), "results")
if not os.path.exists(RESULTS_DIR):
    os.makedirs(RESULTS_DIR)

app.mount("/dashboard", StaticFiles(directory=RESULTS_DIR, html=True), name="results")

@app.get("/")
async def root():
    return {
        "message": "Vendor Insights Dashboard API is running",
        "dashboard_url": "/dashboard/index.html",
        "newsletter_url": "/dashboard/monthly_newsletter.html"
    }

class NewsletterUpdate(BaseModel):
    html_content: str

class SendRequest(BaseModel):
    emails: List[str]

@app.get("/api/newsletter")
async def get_newsletter():
    newsletter_path = os.path.join(RESULTS_DIR, "monthly_newsletter.html")
    if os.path.exists(newsletter_path):
        with open(newsletter_path, "r", encoding="utf-8") as f:
            return {"html": f.read()}
    return JSONResponse(status_code=404, content={"message": "Newsletter not found. Please run pipeline first."})

@app.post("/api/newsletter/save")
async def save_newsletter(data: NewsletterUpdate):
    newsletter_path = os.path.join(RESULTS_DIR, "monthly_newsletter.html")
    try:
        with open(newsletter_path, "w", encoding="utf-8") as f:
            f.write(data.html_content)
        return {"status": "success", "message": "Newsletter saved successfully"}
    except Exception as e:
        return JSONResponse(status_code=500, content={"status": "error", "message": str(e)})

@app.post("/api/newsletter/send")
async def send_newsletter_api(request: SendRequest):
    newsletter_path = os.path.join(RESULTS_DIR, "monthly_newsletter.html")
    if not os.path.exists(newsletter_path):
        return JSONResponse(status_code=400, content={"message": "Newsletter file not found"})
    
    success_count = 0
    failed_emails = []
    
    for email in request.emails:
        if send_newsletter(newsletter_path, recipient_email=email.strip()):
            success_count += 1
        else:
            failed_emails.append(email)
            
    # Log to history
    if success_count > 0:
        log_sent_history(request.emails, newsletter_path)
            
    return {
        "status": "completed",
        "sent_count": success_count,
        "failed_emails": failed_emails
    }

def log_sent_history(emails, html_path):
    history = []
    if os.path.exists(HISTORY_FILE):
        try:
            with open(HISTORY_FILE, "r") as f:
                history = json.load(f)
        except:
            history = []
            
    with open(html_path, "r", encoding="utf-8") as f:
        content_preview = f.read()[:500] + "..." # Store a snippet or keep it simple
        
    entry = {
        "timestamp": datetime.datetime.now().isoformat(),
        "recipients": emails,
        "subject": f"Vendor Insights Report - {datetime.date.today().strftime('%b %Y')}"
    }
    history.insert(0, entry)
    with open(HISTORY_FILE, "w") as f:
        json.dump(history, f, indent=4)

@app.get("/api/history")
async def get_history():
    if os.path.exists(HISTORY_FILE):
        with open(HISTORY_FILE, "r") as f:
            return json.load(f)
    return []

@app.post("/run-pipeline")
async def trigger_pipeline(background_tasks: BackgroundTasks):
    """
    Triggers the main pipeline as a background task.
    """
    background_tasks.add_task(run_main_pipeline)
    return {"status": "Pipeline execution started in background"}

def run_main_pipeline():
    logger.info("Triggering main.py pipeline...")
    try:
        # Run main.py using the current python interpreter
        result = subprocess.run(["python", "main.py"], capture_output=True, text=True)
        if result.returncode == 0:
            logger.info("Pipeline executed successfully via API")
        else:
            logger.error(f"Pipeline execution failed: {result.stderr}")
    except Exception as e:
        logger.error(f"Error running pipeline: {str(e)}")

if __name__ == "__main__":
    print("\n" + "="*50)
    print("VENDOR INSIGHTS DASHBOARD SERVER")
    print("="*50)
    print("View Dashboard: http://localhost:8000/dashboard/index.html")
    print("View Newsletter: http://localhost:8000/dashboard/monthly_newsletter.html")
    print("="*50 + "\n")
    
    uvicorn.run(app, host="0.0.0.0", port=8000)
