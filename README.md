# 🚀 Vendor Insights AI: GenAI RAG Pipeline & Dashboard

[![Python](https://img.shields.io/badge/Python-3.8+-blue.svg)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-Framework-green.svg)](https://fastapi.tiangolo.com/)
[![OpenAI](https://img.shields.io/badge/AI-OpenAI%20GPT--4o-orange.svg)](https://openai.com/)
[![RAG](https://img.shields.io/badge/Engine-RAG%20%2B%20FAISS-red.svg)](https://github.com/facebookresearch/faiss)

A high-performance Enterprise GenAI pipeline designed for Procurement Intelligence. This system transforms fragmented vendor feedback into context-aware executive insights using a **Hybrid AI/ML Architecture**.

---

## 🌟 Key Features (The "10/10" Portfolio Stack)

### 🤖 1. GenAI RAG Engine (Context-Aware Reasoning)

Unlike standard LLM summaries, this pipeline uses **Retrieval Augmented Generation**.

- **Vector DB**: Utilizes **FAISS** for ultra-fast similarity search.
- **Local Embeddings**: Powered by `sentence-transformers` (`all-MiniLM-L6-v2`) to embed corporate SLA documents.
- **SLA Validation**: GPT-4o automatically retrieves relevant contract terms (SLAs) from the knowledge base to validate monthly performance.
- **Strategic Impact**: Recommendations are no longer generic; they reference specific contractual obligations and historical data.

### 🧠 2. Hybrid NLP Analysis (Traditional ML + LLMs)

A multi-layered approach to unstructured text:

- **Sentiment Analysis**: TextBlob-powered polarity and subjectivity scoring for every vendor.
- **Topic Modeling (NMF)**: Uses Non-Negative Matrix Factorization to cluster global "Complaint Themes" across the entire portfolio.
- **Keyword Extraction**: Identifies top risk keywords driving negative sentiment.

### 📈 3. Interactive Executive Dashboard

A premium FastAPI-based monitoring hub:

- **KPI Scorecards**: Real-time NPS, CSAT, and On-Time performance metrics.
- **Sentiment Tracking**: Visual color-coded sentiment labels derived from ML models.
- **NLP Theme Cards**: Automated clustering of global vendor issues displayed as thematic cards.
- **Draft Editor**: Live HTML preview/editor for the executive newsletter before dispatch.

### 📧 4. Automated Reporting Suite

- **Jinja2 Templating**: High-impact HTML newsletters.
- **SMTP Dispatch**: secure email delivery via Gmail (App Passwords supported).
- **Audit Logs**: Full governance tracking for AI-generated content.

---

## 🏗️ Architecture & Workflow

```mermaid
graph LR
    A[Raw CSV Data] --> B[Data Engine]
    B --> C[Hybrid NLP Engine]
    C --> D[Sentiment/Topics]
    B --> E[RAG Engine]
    F[SLA Knowledge Base] --> G[Vector Store]
    D --> H[GPT-4o Reasoning]
    G --> H
    H --> I[Newsletter Generator]
    I --> J[Email Dispatcher]
    I --> K[FastAPI Dashboard]
```

---

## 📂 Project Structure

```text
NewsLetter_Automation/
├── src/                    
│   ├── rag_engine.py       # FAISS Vector Storage & Retrieval
│   ├── nlp_engine.py       # Sentiment & NMF Topic Modeling
│   ├── ai_engine.py        # GPT-4o Reasoning with RAG Context
│   ├── process_data.py     # Metric Engine (NPS/CSAT)
│   ├── generate_newsletter.py # Jinja2 Rendering
│   └── email_dispatcher.py # SMTP Service
├── data/knowledge_base/    # PDF/Text SLAs for RAG
├── results/                # Real-time JSON & HTML Outputs
├── dashboard_server.py     # FastAPI Web Server
├── main.py                 # Pipeline Orchestrator
└── requirements.txt        # Enterprise Stack
```

---

## 🛠️ Technology Stack

- **AI/LLM**: OpenAI GPT-4o
- **Vector Search**: FAISS (Facebook AI Similarity Search)
- **Embeddings**: Sentence-Transformers
- **ML/NLP**: Scikit-Learn (NMF), TextBlob, Pandas
- **Backend**: FastAPI, Uvicorn
- **UI**: Vanilla JS, Chart.js, CSS Flexbox

---

## ⚙️ Setup & Installation

### 1. Environment Config

Create a `.env` file:

```env
OPENAI_API_KEY=your_key
SMTP_SERVER=smtp.gmail.com
SMTP_PORT=587
SMTP_USER=your_email@gmail.com
SMTP_PASSWORD=your_app_password
SENDER_EMAIL=your_email@gmail.com
DEFAULT_RECIPIENT_EMAIL=stakeholder@example.com
```

### 2. Quick Start

```powershell
python -m venv venv
.\venv\Scripts\activate
pip install -r requirements.txt
```

---

## 📖 Execution

### Run Full Intelligence Pipeline

```powershell
python main.py
```

### Launch Dashboard

```powershell
python dashboard_server.py
```

*Visit `http://localhost:8000/dashboard/index.html`*

---
*Created for High-Impact Procurement Intelligence.*

## Streamlit Dashboard

To run the Python-first dashboard instead of the HTML/CSS/JS dashboard:

```powershell
streamlit run streamlit_app.py
```

This keeps the project easier to explain in interviews because the UI is now also written in Python.
