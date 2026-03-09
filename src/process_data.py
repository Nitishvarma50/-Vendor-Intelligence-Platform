import pandas as pd
import json
import os
import logging
from dotenv import load_dotenv

# Load env vars
load_dotenv()

# Setup Logging
logger = logging.getLogger("DataPipeline")

from src.nlp_engine import analyze_vendor_feedback

def process_vendor_data(input_file="data/vendor_feedback.csv", output_dir="results"):
    logger.info(f"Processing vendor data from: {input_file}")
    
    if not os.path.exists(input_file):
        logger.error(f"Input file not found: {input_file}")
        return False
    
    # Load data
    df = pd.read_csv(input_file, encoding='utf-8')
    df['Timestamp'] = pd.to_datetime(df['Timestamp'])
    
    # Aggregated Metrics per Vendor per Month
    monthly_stats = df.groupby(['Vendor', 'Timestamp']).agg({
        'NPS': 'mean',
        'CSAT': 'mean',
        'Performance': 'mean',
        'Cost_Efficiency': 'mean'
    }).reset_index()
    
    # Latest Month Metrics
    latest_month = df['Timestamp'].max()
    latest_df = df[df['Timestamp'] == latest_month]
    
    vendor_latest_stats = latest_df.groupby('Vendor').agg({
        'NPS': 'mean',
        'CSAT': 'mean',
        'Performance': 'mean',
        'Comments': lambda x: " | ".join(x.unique())
    }).reset_index()

    # Portfolio Health (Status distribution should be 1 per vendor)
    vendor_statuses = latest_df.groupby('Vendor')['Project_Status'].first()
    
    portfolio_health = {
        "avg_nps": float(latest_df['NPS'].mean()),
        "avg_csat": float(latest_df['CSAT'].mean()),
        "status_distribution": vendor_statuses.value_counts().to_dict(),
        "total_vendors": int(len(vendor_statuses))
    }

    # Prepare data for AI
    vendor_comments = latest_df.groupby('Vendor')['Comments'].apply(list).to_dict()

    # NLP Analysis (Sentiment + Topics)
    nlp_results = analyze_vendor_feedback(vendor_comments)

    # Compile result
    result = {
        "portfolio_health": portfolio_health,
        "vendor_metrics": vendor_latest_stats.to_dict(orient='records'),
        "monthly_trends": monthly_stats.to_json(orient='records', date_format='iso'),
        "raw_comments_for_ai": vendor_comments,
        "nlp_insights": nlp_results
    }

    os.makedirs(output_dir, exist_ok=True)
    output_path = os.path.join(output_dir, "processed_data.json")
    
    with open(output_path, 'w') as f:
        json.dump(result, f, indent=4)
    
    logger.info(f"Aggregated data saved to {output_path}")
    return True

if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    process_vendor_data()
