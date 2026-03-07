import json
import datetime
import os
import logging
from dotenv import load_dotenv

load_dotenv()
logger = logging.getLogger("NewsletterGenerator")

def generate_newsletter(results_dir="results", template_file="newsletter_template.html"):
    logger.info("Generating final newsletter...")
    
    processed_file = os.path.join(results_dir, "processed_data.json")
    insights_file = os.path.join(results_dir, "insights.json")
    output_file = os.path.join(results_dir, "monthly_newsletter.html")

    if not os.path.exists(processed_file) or not os.path.exists(insights_file):
        logger.error("Required data files (processed_data.json or insights.json) missing.")
        return False

    with open(processed_file, 'r') as f:
        processed_data = json.load(f)
    with open(insights_file, 'r') as f:
        insights_data = json.load(f)
    
    if not os.path.exists(template_file):
        logger.error(f"Template file {template_file} missing.")
        return False

    with open(template_file, 'r') as f:
        template = f.read()

    # Data Preparation
    month_name = datetime.date.today().strftime("%B %Y")
    exec_summary = insights_data['executive_summary']
    portfolio_nps = f"{processed_data['portfolio_health']['avg_nps']:.1f}"
    portfolio_csat = f"{processed_data['portfolio_health']['avg_csat']:.1f}"
    at_risk_count = processed_data['portfolio_health']['status_distribution'].get('At-Risk', 0)
    
    # Dashboard URL (local mock)
    dashboard_url = "index.html"

    # 1. Build Vendor Rows
    vendor_rows = ""
    for v_insight in insights_data['vendor_insights']:
        nps = f"{v_insight['metrics']['nps']:.1f}"
        status_class = f"status-{v_insight['status'].lower().replace(' ', '-')}"
        
        row = f"""
        <tr>
            <td><strong>{v_insight['vendor']}</strong></td>
            <td><span class="status-pill {status_class}">{v_insight['status']}</span></td>
            <td>{nps}</td>
            <td style="color: #495057; font-size: 13px;">{v_insight['recommendation']}</td>
        </tr>
        """
        vendor_rows += row

    # 2. Build Watch List items
    watch_list_html = ""
    if insights_data.get('watch_list'):
        for vendor_name in insights_data['watch_list']:
            insight = next((i for i in insights_data['vendor_insights'] if i['vendor'] == vendor_name), None)
            reason = insight['key_weakness'] if insight else "Below threshold performance"
            watch_list_html += f"<li><strong>{vendor_name}:</strong> Critical risk in {reason}. Recommendation: {insight['recommendation']}</li>"
    else:
        watch_list_html = "<li>No vendors currently meet the leadership alert threshold.</li>"

    # Templating
    html_content = template.replace("{{REPORT_MONTH}}", month_name)
    html_content = html_content.replace("{{EXECUTIVE_SUMMARY}}", exec_summary)
    html_content = html_content.replace("{{PORTFOLIO_NPS}}", portfolio_nps)
    html_content = html_content.replace("{{PORTFOLIO_CSAT}}", portfolio_csat)
    html_content = html_content.replace("{{AT_RISK_COUNT}}", str(at_risk_count))
    html_content = html_content.replace("{{VENDOR_ROWS}}", vendor_rows)
    html_content = html_content.replace("{{WATCH_LIST_ITEMS}}", watch_list_html)
    html_content = html_content.replace("{{DASHBOARD_URL}}", dashboard_url)

    with open(output_file, 'w', encoding='utf-8') as f:
        f.write(html_content)
    
    logger.info(f"Newsletter successfully generated at: {output_file}")
    return True

if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    generate_newsletter()
