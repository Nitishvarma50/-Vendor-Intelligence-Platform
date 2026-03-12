import datetime
import json
from pathlib import Path
from typing import Any

import pandas as pd
import streamlit as st
import streamlit.components.v1 as components

from main import run_pipeline
from src.email_dispatcher import send_newsletter_bulk


BASE_DIR = Path(__file__).resolve().parent
RESULTS_DIR = BASE_DIR / "results"
HISTORY_FILE = RESULTS_DIR / "sent_history.json"
NEWSLETTER_FILE = RESULTS_DIR / "monthly_newsletter.html"
PROCESSED_FILE = RESULTS_DIR / "processed_data.json"
INSIGHTS_FILE = RESULTS_DIR / "insights.json"


st.set_page_config(
    page_title="Vendor Insights Dashboard",
    page_icon=":bar_chart:",
    layout="wide",
)


def load_json(path: Path, default: Any) -> Any:
    if not path.exists():
        return default
    with path.open("r", encoding="utf-8") as file:
        return json.load(file)


def save_newsletter(html_content: str) -> None:
    NEWSLETTER_FILE.write_text(html_content, encoding="utf-8")


def log_sent_history(emails: list[str]) -> None:
    history = load_json(HISTORY_FILE, [])
    history.insert(
        0,
        {
            "timestamp": datetime.datetime.now().isoformat(),
            "recipients": emails,
            "subject": f"Vendor Insights Report - {datetime.date.today().strftime('%b %Y')}",
        },
    )
    HISTORY_FILE.write_text(json.dumps(history, indent=4), encoding="utf-8")


def compute_on_time_pct(status_distribution: dict[str, int]) -> int:
    total = sum(status_distribution.values())
    if not total:
        return 0
    return round((status_distribution.get("On-Track", 0) / total) * 100)


def load_dashboard_data() -> tuple[dict[str, Any], dict[str, Any], list[dict[str, Any]], str]:
    processed = load_json(PROCESSED_FILE, {})
    insights = load_json(INSIGHTS_FILE, {})
    history = load_json(HISTORY_FILE, [])
    newsletter_html = NEWSLETTER_FILE.read_text(encoding="utf-8") if NEWSLETTER_FILE.exists() else ""
    return processed, insights, history, newsletter_html


def build_vendor_table(processed: dict[str, Any], insights: dict[str, Any]) -> pd.DataFrame:
    metrics = processed.get("vendor_metrics", [])
    insight_by_vendor = {
        item["vendor"]: item for item in insights.get("vendor_insights", [])
    }
    nlp_by_vendor = processed.get("nlp_insights", {}).get("vendor_nlp", {})

    rows = []
    for vendor in metrics:
        name = vendor["Vendor"]
        insight = insight_by_vendor.get(name, {})
        nlp = nlp_by_vendor.get(name, {})
        rows.append(
            {
                "Vendor": name,
                "NPS": round(vendor.get("NPS", 0), 1),
                "CSAT": round(vendor.get("CSAT", 0), 1),
                "Sentiment": nlp.get("sentiment_label", insight.get("sentiment", "Unknown")),
                "Status": insight.get("status", "Unknown"),
                "Strength": insight.get("key_strength", ""),
                "Risk": insight.get("key_weakness", ""),
                "Recommendation": insight.get("recommendation", ""),
            }
        )
    return pd.DataFrame(rows)


def build_monthly_trends(processed: dict[str, Any]) -> pd.DataFrame:
    monthly_trends = processed.get("monthly_trends")
    if not monthly_trends:
        return pd.DataFrame()
    trend_df = pd.DataFrame(json.loads(monthly_trends))
    if trend_df.empty:
        return trend_df
    trend_df["Timestamp"] = pd.to_datetime(trend_df["Timestamp"])
    return trend_df.sort_values(["Vendor", "Timestamp"])


def render_overview(processed: dict[str, Any], insights: dict[str, Any]) -> None:
    portfolio = processed.get("portfolio_health", {})
    total_comments = sum(len(items) for items in processed.get("raw_comments_for_ai", {}).values())
    watch_list = insights.get("watch_list", [])

    st.title("Vendor Insights Dashboard")
    st.caption(
        f"Month: {datetime.date.today().strftime('%B %Y')} | "
        f"Vendors: {portfolio.get('total_vendors', 0)} | "
        f"Responses: {total_comments}"
    )

    metric_cols = st.columns(4)
    metric_cols[0].metric("Average NPS", f"{portfolio.get('avg_nps', 0):.1f}")
    metric_cols[1].metric("Average CSAT", f"{portfolio.get('avg_csat', 0):.1f}/5")
    metric_cols[2].metric("On-Time %", f"{compute_on_time_pct(portfolio.get('status_distribution', {}))}%")
    metric_cols[3].metric("Watch List", len(watch_list))

    vendor_df = build_vendor_table(processed, insights)
    chart_col, table_col = st.columns([1, 1.4])

    with chart_col:
        st.subheader("NPS by Vendor")
        if vendor_df.empty:
            st.info("Run the pipeline to generate dashboard data.")
        else:
            st.bar_chart(vendor_df.set_index("Vendor")["NPS"], height=350)

    with table_col:
        st.subheader("Vendor Scorecard")
        if vendor_df.empty:
            st.info("No vendor scorecard available yet.")
        else:
            st.dataframe(vendor_df, use_container_width=True, hide_index=True)

    st.subheader("Executive Summary")
    st.write(insights.get("executive_summary", "No executive summary generated yet."))

    st.subheader("Global Themes")
    themes = processed.get("nlp_insights", {}).get("global_themes", [])
    if not themes:
        st.info("No theme clusters available yet.")
    else:
        theme_cols = st.columns(len(themes))
        for col, theme in zip(theme_cols, themes):
            with col:
                st.markdown(f"**{theme.get('theme', 'Theme')}**")
                for keyword in theme.get("keywords", []):
                    st.caption(f"- {keyword}")

    trend_df = build_monthly_trends(processed)
    if not trend_df.empty:
        st.subheader("Monthly Trend")
        selected_vendor = st.selectbox("Vendor", trend_df["Vendor"].unique())
        vendor_trend = trend_df[trend_df["Vendor"] == selected_vendor].set_index("Timestamp")
        st.line_chart(vendor_trend[["NPS", "CSAT", "Performance"]], height=280)


def render_newsletter(newsletter_html: str) -> None:
    if "newsletter_html" not in st.session_state:
        st.session_state.newsletter_html = newsletter_html

    editor_col, action_col = st.columns([1.7, 1])

    with editor_col:
        st.subheader("Newsletter Draft")
        updated_html = st.text_area(
            "HTML content",
            value=st.session_state.newsletter_html,
            height=420,
            label_visibility="collapsed",
        )
        st.session_state.newsletter_html = updated_html

        preview_tab, code_tab = st.tabs(["Preview", "Code"])
        with preview_tab:
            if updated_html.strip():
                components.html(updated_html, height=600, scrolling=True)
            else:
                st.info("No newsletter draft available yet.")
        with code_tab:
            st.code(updated_html or "<empty>", language="html")

    with action_col:
        st.subheader("Actions")
        if st.button("Save Draft", use_container_width=True):
            save_newsletter(st.session_state.newsletter_html)
            st.success("Newsletter draft saved.")

        if st.button("Run Pipeline", use_container_width=True):
            with st.spinner("Running pipeline and refreshing results..."):
                run_pipeline(dispatch_email=False)
            st.success("Pipeline finished. Refresh the page sections to see updated results.")

        st.divider()
        st.subheader("Send Newsletter")
        recipients_text = st.text_area(
            "Recipient emails",
            placeholder="ceo@company.com, ops@company.com",
            height=120,
        )
        if st.button("Send to Recipients", type="primary", use_container_width=True):
            recipients = [email.strip() for email in recipients_text.split(",") if email.strip()]
            success_count, failed_emails = send_newsletter_bulk(str(NEWSLETTER_FILE), recipients)
            if success_count:
                log_sent_history(recipients)
            if failed_emails:
                st.warning(
                    f"Sent to {success_count} recipients. Failed: {', '.join(failed_emails)}"
                )
            else:
                st.success(f"Sent to {success_count} recipients.")


def render_history(history: list[dict[str, Any]]) -> None:
    st.subheader("Sent Newsletter History")
    if not history:
        st.info("No sent history yet.")
        return

    history_df = pd.DataFrame(history)
    history_df["timestamp"] = pd.to_datetime(history_df["timestamp"]).dt.strftime("%Y-%m-%d %H:%M")
    history_df["recipients"] = history_df["recipients"].apply(lambda items: ", ".join(items))
    history_df = history_df.rename(
        columns={
            "timestamp": "Timestamp",
            "subject": "Subject",
            "recipients": "Recipients",
        }
    )
    st.dataframe(history_df, use_container_width=True, hide_index=True)


def main() -> None:
    processed, insights, history, newsletter_html = load_dashboard_data()

    st.sidebar.title("Navigation")
    page = st.sidebar.radio("Go to", ["Overview", "Newsletter", "History"])
    if st.sidebar.button("Reload Results", use_container_width=True):
        st.session_state.newsletter_html = newsletter_html
        st.rerun()

    if page == "Overview":
        render_overview(processed, insights)
    elif page == "Newsletter":
        render_newsletter(newsletter_html)
    else:
        render_history(history)


if __name__ == "__main__":
    main()
