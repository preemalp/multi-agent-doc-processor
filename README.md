# Multi-Agent Document Processor

A LangGraph multi-agent pipeline that processes documents through specialized AI agents powered by **Vertex AI (Gemini 2.0 Flash)** on Google Cloud Platform.

## Architecture

```
Document Input (PDF / DOCX / TXT)
        ↓
Supervisor (LangGraph StateGraph)
        ↓
    ┌─────────────────────────────┐
    │           │                 │
Summarizer   Extractor        Q&A Agent
(Gemini)     (Gemini)         (Gemini)
    │           │                 │
4-6 sentence  Entities/dates/   5 preset
summary       amounts/topics    questions
    └─────────────────────────────┘
        ↓
Aggregator → SQLite Audit Trail → Streamlit Dashboard
```

## Features

- **Summarizer Agent** — generates a concise 4-6 sentence summary
- **Extractor Agent** — pulls entities, dates, monetary amounts, key topics, and document type as structured JSON
- **Q&A Agent** — answers 5 preset questions about the document
- **SQL Audit Trail** — every processed document is logged with full outputs
- **Streamlit Dashboard** — upload, process, and browse results in a clean UI
- **Sample Documents** — pre-loaded Finance Operations sample for immediate testing

## Tech Stack

| Component | Technology |
|---|---|
| Agent Orchestration | LangGraph |
| AI / LLM | Gemini 2.0 Flash (Vertex AI) |
| Cloud | Google Cloud Platform |
| Document Parsing | pdfplumber, python-docx |
| Storage | SQLite |
| Frontend | Streamlit |
| Language | Python 3.11+ |

## Setup

### 1. Clone the repo

```bash
git clone https://github.com/preemalp/multi-agent-doc-processor
cd multi-agent-doc-processor
```

### 2. Install dependencies

```bash
pip install -r requirements.txt
```

### 3. Configure GCP

```bash
# Authenticate with GCP
gcloud auth application-default login

# Set your project
gcloud config set project YOUR_PROJECT_ID
```

### 4. Set environment variables

```bash
cp .env.example .env
# Edit .env with your GCP project ID
```

### 5. Run

```bash
streamlit run app.py
```

## Project Structure

```
multi-agent-doc-processor/
├── agents/
│   ├── summarizer.py       # Summarizer sub-agent
│   ├── extractor.py        # Structured data extractor sub-agent
│   ├── qa_agent.py         # Q&A sub-agent
│   └── aggregator.py       # Combines all agent outputs
├── core/
│   ├── graph.py            # LangGraph StateGraph definition
│   ├── vertex.py           # Vertex AI / Gemini client
│   └── database.py         # SQLite audit trail
├── ingestion/
│   └── loader.py           # PDF, DOCX, TXT document loader
├── sample_docs/
│   └── q3_finance_review.txt
├── app.py                  # Streamlit dashboard
├── requirements.txt
└── .env.example
```

## Resume Description

> LangGraph pipeline routing documents through specialized Gemini-powered sub-agents (summarizer, extractor, Q&A) on Vertex AI — with SQL audit trail and Streamlit monitoring dashboard.
