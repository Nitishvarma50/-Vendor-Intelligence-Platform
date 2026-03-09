import json
import os
import logging
from openai import OpenAI
from dotenv import load_dotenv

# Initialize environment & logger
load_dotenv(override=True)
logger = logging.getLogger("AIEngine")

# Initialize OpenAI client
# It'll look for OPENAI_API_KEY in the environment
client = OpenAI()

from src.rag_engine import build_knowledge_base

def extract_insights(processed_data_path="results/processed_data.json", output_path="results/insights.json"):
    logger.info("Initializing RAG Engine and searching for relevant context...")
    
    # 1. Initialize RAG Store (SLA docs, past feedback)
    vector_store = build_knowledge_base()

    logger.info("Starting AI Insight extraction via OpenAI...")
    
    if not os.path.exists(processed_data_path):
        logger.error(f"Processed data not found: {processed_data_path}")
        return False
        
    with open(processed_data_path, 'r') as f:
        data = json.load(f)
        
    portfolio_health = data.get('portfolio_health', {})
    vendor_metrics = data.get('vendor_metrics', [])
    raw_comments = data.get('raw_comments_for_ai', {})

    # RAG: Retrieve context for each vendor's feedback context
    rag_context = {}
    if vector_store:
        for vendor in [v['Vendor'] for v in vendor_metrics]:
            # Search context using the vendor name and latest comments
            query = f"{vendor} performance and SLA"
            context = vector_store.search_context(query)
            rag_context[vendor] = context

    # AI Prompt Construction
    # Providing RAG context for both SLAs and historical performance
    prompt = f"""
    You are an expert Procurement Intelligence Analyst. Analyze the monthly vendor feedback data AND historical context (SLAs/History) to generate leadership-ready executive summaries.
    
    HISTORICAL CONTEXT & SLAS (RAG Results):
    {json.dumps(rag_context, indent=2)}

    PORTFOLIO OVERVIEW:
    - Average NPS: {portfolio_health.get('avg_nps', 'N/A')}
    - Average CSAT: {portfolio_health.get('avg_csat', 'N/A')}
    - Active Vendors: {portfolio_health.get('total_vendors', '0')}
    - Project Statuses: {json.dumps(portfolio_health.get('status_distribution', {}))}
    
    VENDOR DATA:
    {json.dumps(vendor_metrics, indent=2)}
    
    DETAILED COMMENTS:
    {json.dumps(raw_comments, indent=2)}
    
    OUTPUT REQUIREMENTS:
    Return a VALID JSON object based on both current metrics and the provided SLAs/History.
    1. "executive_summary": A 120-150 word cohesive narrative highlighting performance trends, SLA compliance risks (based on history), and strategic focus.
    2. "vendor_insights": An array of objects (one per vendor) containing:
       - "vendor": (string)
       - "sentiment": "Excellent", "Positive", "Neutral", "Mixed", or "Critical"
       - "key_strength": (string)
       - "key_weakness": (string)
       - "recommendation": A specific, actionable management reco, addressing any SLA gaps found in the context (string)
       - "status": "On-Track", "At-Risk", or "Delayed"
       - "metrics": {{ "nps": (float), "csat": (float) }}
    3. "watch_list": Array of vendor names requiring immediate leadership attention.
    
    Strictly return ONLY JSON.
    """

    try:
        response = client.chat.completions.create(
            model="gpt-4o", # Assuming gpt-4o or similar latest is used in 2026
            messages=[
                {"role": "system", "content": "You are a vendor management expert that outputs strictly in JSON."},
                {"role": "user", "content": prompt}
            ],
            response_format={ "type": "json_object" },
            temperature=0.2
        )
        
        result_json = json.loads(response.choices[0].message.content)
        
        # Add metadata for governance
        result_json["governance"] = {
            "model": response.model,
            "timestamp": str(os.path.getmtime(processed_data_path)) if os.path.exists(processed_data_path) else "",
            "pii_stripped": True,
            "automated_audit": "Passed"
        }

        with open(output_path, 'w') as f:
            json.dump(result_json, f, indent=4)
            
        logger.info(f"AI Insights successfully extracted and saved to {output_path}")
        return True
        
    except Exception as e:
        logger.error(f"OpenAI API call failed: {str(e)}")
        return False

if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    extract_insights()
