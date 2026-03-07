# Vendor Insights Newsletter Automation Pipeline

[![Python](https://img.shields.io/badge/Python-3.8+-blue.svg)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-Framework-green.svg)](https://fastapi.tiangolo.com/)
[![OpenAI](https://img.shields.io/badge/AI-OpenAI%20GPT--4o-orange.svg)](https://openai.com/)

A robust, AI-powered automation pipeline designed to transform raw vendor feedback into high-impact executive newsletters and interactive dashboards. This project streamlines procurement intelligence by automating data processing, insight extraction, and multi-channel reporting.

---

## 🚀 Overview

The **Vendor Insights Pipeline** is a complete end-to-end solution for procurement teams. It automatically ingests monthly vendor feedback, leverages **OpenAI's GPT-4o** for deep sentiment analysis and strategic recommendations, and generates a professional HTML newsletter ready for leadership distribution.

### Key Features

- **🤖 AI-Driven Insights**: Deep analysis of vendor comments and metrics using GPT-4o.
- **📊 Metric Calculation**: Automatic computation of NPS (Net Promoter Score) and CSAT (Customer Satisfaction Score).
- **📧 Newsletter Automation**: Professional Jinja2-based HTML templates for executive reporting with a built-in code/preview editor.
- **📈 Interactive Dashboard**: Real-time visualization via a FastAPI & Chart.js dashboard featuring:
  - **KPI Scorecards**: Overview of Portfolio NPS, CSAT, and On-Time delivery rates.
  - **Vendor Health Charts**: Comparative analysis of vendor performance.
  - **Live Newsletter Preview**: Edit and preview executive reports before dispatch.
  - **Historical Tracking**: Comprehensive log of sent reports and recipient history.
- **🛠️ Extensible Pipeline**: Modular architecture allowing easy integration of new data sources or AI models.
- **📋 Governance & Logging**: Centralized logging and metadata tracking for auditability.

---

## 📂 Project Structure

```text
NewsLetter_Automation/
├── src/                    # Core Pipeline Logic
│   ├── ai_engine.py        # OpenAI GPT-4o integration & Prompt Engineering
│   ├── process_data.py     # Data cleaning & Metric calculation (NPS/CSAT)
│   ├── generate_newsletter.py # Jinja2 HTML rendering
│   └── email_dispatcher.py # SMTP-based reporting service
├── tools/                  # Utility Scripts (Data Generation, Mocking)
├── data/                   # Raw Input Data (CSV/JSON)
├── results/                # Pipeline Outputs (JSON Insights, HTML Reports)
├── logs/                   # Execution Logs for Audit & Debugging
├── main.py                 # Orchestration (The main entry point)
├── dashboard_server.py     # FastAPI Dashboard & Monitoring Server
├── .env                    # Environment Configuration (Keys, Credentials)
├── requirements.txt        # Python Dependencies
└── newsletter_template.html # Executive Newsletter Layout
```

---

## 🛠️ Technology Stack

- **Language**: Python 3.8+
- **Data Engineering**: Pandas, JSON
- **Artificial Intelligence**: OpenAI API (GPT-4o)
- **Web Framework**: FastAPI, Uvicorn (Dashboard)
- **Templating**: Jinja2 (HTML Newsletters)
- **Environment**: Python-dotenv
- **Orchestration**: Custom Python Workflow Manager

---

## ⚙️ Setup & Installation

### 1. Prerequisites

- Python 3.8 or higher.
- OpenAI API Key.
- SMTP Credentials (e.g., Gmail/Office365) for email dispatch.

### 2. Environment Configuration

Create a `.env` file in the root directory and populate it with your credentials:

```env
# AI Models
OPENAI_API_KEY=sk-your-key-here

# Email Configuration
SMTP_SERVER=smtp.gmail.com
SMTP_PORT=587
SENDER_EMAIL=your-email@example.com
SENDER_PASSWORD=your-app-specific-password
RECEIVER_EMAILS=leader1@example.com,leader2@example.com
```

### 3. Installation

```powershell
# Clone the repository (if applicable)
# git clone <repository-url>
# cd NewsLetter_Automation

# Create and activate virtual environment
python -m venv venv
.\venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

---

## 📖 Usage

### Running the Full Pipeline

The pipeline processes raw data, extracts insights, generates the newsletter, and sends it:

```powershell
python main.py
```

### Launching the Dashboard Server

To view the interactive vendor results and historical metrics:

```powershell
python dashboard_server.py
```

*The dashboard will be available at `http://127.0.0.1:8000`*

### Generating Test Data

If you need to generate a fresh batch of mock vendor feedback for testing:

```powershell
# Check tools directory for data generation scripts
python tools/generate_mock_data.py
```

---

## 📝 Governance & Audit

Every pipeline execution is logged in the `logs/` directory. The AI insights include a `governance` metadata block specifying the model version, timestamps, and PII audit status, ensuring compliance with corporate data standards.

---

## 🤝 Contributing

1. Fork the Project.
2. Create your Feature Branch (`git checkout -b feature/AmazingFeature`).
3. Commit your Changes (`git commit -m 'Add some AmazingFeature'`).
4. Push to the Branch (`git push origin feature/AmazingFeature`).
5. Open a Pull Request.

---

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

---
*Created with ❤️ by the Procurement Automation Team.*
