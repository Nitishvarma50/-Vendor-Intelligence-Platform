import csv
import random
import datetime
import os
import logging

# Setup Logging
os.makedirs('logs', exist_ok=True)
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler("logs/data_generation.log"),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger("DataGenerator")

# Configuration
VENDORS = [
    {"name": "TechNova Solutions", "category": "IT Services"},
    {"name": "Apex Marketing Group", "category": "Marketing"},
    {"name": "Lumina Logistics", "category": "Supply Chain"},
    {"name": "Quantum HR", "category": "Human Resources"},
    {"name": "Visionary Design Co", "category": "Creative Services"},
]
PROJECT_STATUSES = ["On-Track", "At-Risk", "Delayed"]
FEEDBACK_TEMPLATES = {
    "Positive": [
        "Highly impressed with the vendor's proactive communication.",
        "Delivered project milestones ahead of schedule.",
        "Quality of work exceeded expectations for the current sprint.",
        "Exceptional responsiveness to high-priority issues.",
        "Demonstrated deep understanding of our business requirements."
    ],
    "Neutral": [
        "Satisfactory performance, but slight delays in routine tasks.",
        "Good alignment with project goals overall.",
        "Standard delivery of services, no major concerns.",
        "Communication is consistent but could be more frequent.",
        "Project is moving along as expected."
    ],
    "Negative": [
        "Consistent delays in delivering weekly reports.",
        "Frequent turnover in vendor account management team.",
        "Communication gaps between vendor's offshore and onshore teams.",
        "Missed critical deadlines for Phase 1.2.",
        "Struggling to meet the quality standards for technical documentation."
    ]
}

PROJECT_UPDATES = [
    "Migration to cloud-based architecture underway.",
    "Drafting the new brand strategy for 2026.",
    "Optimizing inventory management with AI-driven models.",
    "Rolling out new internal training modules.",
    "Completing the user interface redesign for the mobile app."
]

def generate_data(output_path="data/vendor_feedback.csv"):
    logger.info("Starting data generation...")
    data = []
    today = datetime.date.today()
    
    # Ensure directory exists
    os.makedirs(os.path.dirname(output_path), exist_ok=True)

    for month_offset in range(6, -1, -1):
        target_date = today - datetime.timedelta(days=month_offset * 30)
        month_str = target_date.strftime("%Y-%m-01")

        for vendor in VENDORS:
            num_responses = random.randint(1, 3)
            for _ in range(num_responses):
                sentiment_roll = random.random()
                if sentiment_roll > 0.7:  # Positive
                    nps = random.randint(8, 10)
                    csat = random.randint(4, 5)
                    perf = random.randint(4, 5)
                    cost = random.randint(3, 5)
                    comment = random.choice(FEEDBACK_TEMPLATES["Positive"])
                elif sentiment_roll > 0.3:  # Neutral
                    nps = random.randint(6, 8)
                    csat = random.randint(3, 4)
                    perf = random.randint(3, 4)
                    cost = random.randint(3, 4)
                    comment = random.choice(FEEDBACK_TEMPLATES["Neutral"])
                else:  # Negative/Critical
                    nps = random.randint(3, 6)
                    csat = random.randint(1, 3)
                    perf = random.randint(1, 3)
                    cost = random.randint(1, 3)
                    comment = random.choice(FEEDBACK_TEMPLATES["Negative"])

                data.append({
                    "Timestamp": month_str,
                    "Vendor": vendor["name"],
                    "Category": vendor["category"],
                    "NPS": nps,
                    "CSAT": csat,
                    "Performance": perf,
                    "Cost_Efficiency": cost,
                    "Comments": comment,
                    "Project_Status": random.choice(PROJECT_STATUSES),
                    "Project_Updates": random.choice(PROJECT_UPDATES)
                })

    # Write to CSV
    keys = data[0].keys()
    with open(output_path, "w", newline="", encoding="utf-8") as f:
        dict_writer = csv.DictWriter(f, fieldnames=keys)
        dict_writer.writeheader()
        dict_writer.writerows(data)
    
    logger.info(f"Successfully generated {len(data)} records in {output_path}")

if __name__ == "__main__":
    generate_data()
