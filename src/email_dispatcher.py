import smtplib
import os
import logging
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from dotenv import load_dotenv

load_dotenv()
logger = logging.getLogger("EmailDispatcher")


def _smtp_config():
    return {
        "smtp_server": os.getenv("SMTP_SERVER"),
        "smtp_port": int(os.getenv("SMTP_PORT", 587)),
        "smtp_user": os.getenv("SMTP_USER"),
        "smtp_password": os.getenv("SMTP_PASSWORD"),
        "sender_email": os.getenv("SENDER_EMAIL"),
    }


def _create_message(html_content, sender_email, recipient_email):
    message = MIMEMultipart("alternative")
    message["Subject"] = f"Vendor Insights Report - {os.getenv('PROJECT_NAME', 'Automated Report')}"
    message["From"] = sender_email
    message["To"] = recipient_email
    message.attach(MIMEText(html_content, "html"))
    return message


def send_newsletter_bulk(html_path, recipient_emails):
    """
    Sends one HTML newsletter to multiple recipients using a single SMTP session.
    Returns: (success_count, failed_emails)
    """
    config = _smtp_config()
    recipient_emails = [e.strip() for e in recipient_emails if e and e.strip()]

    if not recipient_emails:
        logger.warning("No recipient emails provided for bulk dispatch.")
        return 0, []

    if not all([config["smtp_server"], config["smtp_user"], config["smtp_password"], config["sender_email"]]):
        logger.warning("Email credentials not fully configured. Skipping email dispatch.")
        logger.info(f"Target recipients would have been: {recipient_emails}")
        return 0, recipient_emails

    if not os.path.exists(html_path):
        logger.error(f"Newsletter file not found: {html_path}")
        return 0, recipient_emails

    try:
        with open(html_path, "r", encoding="utf-8") as f:
            html_content = f.read()

        logger.info(f"Connecting to SMTP server {config['smtp_server']}...")
        success_count = 0
        failed_emails = []

        with smtplib.SMTP(config["smtp_server"], config["smtp_port"]) as server:
            server.starttls()
            server.login(config["smtp_user"], config["smtp_password"])

            for recipient_email in recipient_emails:
                try:
                    message = _create_message(html_content, config["sender_email"], recipient_email)
                    server.sendmail(config["sender_email"], recipient_email, message.as_string())
                    success_count += 1
                except Exception as send_error:
                    logger.error(f"Failed to send to {recipient_email}: {send_error}")
                    failed_emails.append(recipient_email)

        logger.info(f"Bulk dispatch finished. Sent={success_count}, Failed={len(failed_emails)}")
        return success_count, failed_emails

    except Exception as e:
        logger.error(f"Failed to send newsletters: {str(e)}")
        return 0, recipient_emails


def send_newsletter(html_path, recipient_email=None):
    """
    Backward-compatible single-recipient wrapper around bulk send.
    """
    if not recipient_email:
        recipient_email = os.getenv("DEFAULT_RECIPIENT_EMAIL")

    success_count, failed_emails = send_newsletter_bulk(html_path, [recipient_email] if recipient_email else [])
    if success_count == 1:
        logger.info(f"Newsletter successfully sent to {recipient_email}")
        return True

    if failed_emails:
        logger.error(f"Failed to send email to {failed_emails[0]}")
    return False


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    # Test run
    send_newsletter("results/monthly_newsletter.html")
