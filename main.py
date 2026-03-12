import logging
import os
import sys
from dotenv import load_dotenv

# Add src to path
sys.path.append(os.path.join(os.getcwd(), 'src'))

from src.process_data import process_vendor_data
from src.ai_engine import extract_insights
from src.generate_newsletter import generate_newsletter
from src.email_dispatcher import send_newsletter

# Setup central logging
os.makedirs('logs', exist_ok=True)
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler("logs/pipeline_execution.log"),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger("WorkflowManager")


def run_pipeline(dispatch_email=True):
    logger.info("--- Starting Vendor Insights Pipeline ---")

    # 1. Process Data
    if not process_vendor_data(input_file="data/vendor_feedback.csv", output_dir="results"):
        logger.error("Data processing failed. Terminating.")
        return

    # 2. AI Insight Extraction
    if not extract_insights(processed_data_path="results/processed_data.json", output_path="results/insights.json"):
        logger.error("AI Insight extraction failed.")
        return

    # 3. Generate Newsletter
    if not generate_newsletter(results_dir="results", template_file="newsletter_template.html"):
        logger.error("Newsletter generation failed.")
        return

    # 4. Dispatch Email
    if dispatch_email:
        send_newsletter(html_path="results/monthly_newsletter.html")
    else:
        logger.info("Skipping automatic email dispatch for this run.")

    logger.info("--- Pipeline Completed Successfully ---")
    logger.info("View results in the 'results/' folder.")


if __name__ == "__main__":
    run_pipeline(dispatch_email=True)
