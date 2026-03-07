import smtplib
import os
import logging
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from dotenv import load_dotenv

load_dotenv()
logger = logging.getLogger("EmailDispatcher")

def send_newsletter(html_path, recipient_email=None):
    """
    Sends the generated HTML newsletter via SMTP.
    """
    smtp_server = os.getenv("SMTP_SERVER")
    smtp_port = os.getenv("SMTP_PORT", 587)
    smtp_user = os.getenv("SMTP_USER")
    smtp_password = os.getenv("SMTP_PASSWORD")
    sender_email = os.getenv("SENDER_EMAIL")
    
    if not recipient_email:
        recipient_email = os.getenv("DEFAULT_RECIPIENT_EMAIL")

    if not all([smtp_server, smtp_user, smtp_password, sender_email, recipient_email]):
        logger.warning("Email credentials not fully configured. Skipping email dispatch.")
        logger.info(f"Target recipient would have been: {recipient_email}")
        return False

    if not os.path.exists(html_path):
        logger.error(f"Newsletter file not found: {html_path}")
        return False

    try:
        with open(html_path, "r", encoding="utf-8") as f:
            html_content = f.read()

        message = MIMEMultipart("alternative")
        message["Subject"] = f"Vendor Insights Report - {os.getenv('PROJECT_NAME', 'Automated Report')}"
        message["From"] = sender_email
        message["To"] = recipient_email

        part = MIMEText(html_content, "html")
        message.attach(part)

        logger.info(f"Connecting to SMTP server {smtp_server}...")
        with smtplib.SMTP(smtp_server, int(smtp_port)) as server:
            server.starttls()
            server.login(smtp_user, smtp_password)
            server.sendmail(sender_email, recipient_email, message.as_string())
        
        logger.info(f"Newsletter successfully sent to {recipient_email}")
        return True

    except Exception as e:
        logger.error(f"Failed to send email: {str(e)}")
        return False

if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    # Test run
    send_newsletter("results/monthly_newsletter.html")
