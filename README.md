# Agentic AI Data Analyst

An AI-powered data analyst that converts natural-language business questions into SQL queries, executes them safely on PostgreSQL, and generates insights and visualizations.

## Features

- Ask business questions in natural language
- Generate PostgreSQL queries using Google Gemini
- Validate SQL queries using SQLGlot
- Execute read-only queries against PostgreSQL
- Generate AI-powered insights from query results
- Visualize results with interactive Plotly charts
- Support conversational follow-up questions
- Maintain query history within the Streamlit app

## Tech Stack

Python · PostgreSQL · Pandas · SQLAlchemy · Google Gemini API · LangGraph · SQLGlot · Streamlit · Plotly

## Workflow

```text
User Question
     ↓
Gemini SQL Generation
     ↓
SQL Validation (SQLGlot)
     ↓
PostgreSQL Execution
     ↓
AI Insight Generation
     ↓
Results & Visualizations
```

## Dataset

**Olist Brazilian E-Commerce Dataset**

- 9 source datasets
- 112,650 records in the analytics fact table
- One row per order item
- Duplicate order items: 0
- Unmatched customer, product, and seller references: 0

## Run Locally

1. Clone the repository.
2. Create and activate a Python virtual environment.
3. Install dependencies:

```bash
pip install -r requirements.txt
```

4. Configure the `.env` file with your PostgreSQL credentials and Gemini API key.
5. Set up the PostgreSQL database and load the dataset.
6. Start the application:

```bash
streamlit run frontend/app.py
```

## Project Status

Version 1 — Local AI-powered analytics application.
