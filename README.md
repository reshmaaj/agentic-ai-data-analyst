# Agentic AI Data Analyst

An AI-powered data analyst that converts natural-language business questions into SQL queries, executes them safely on PostgreSQL, and generates insights and visualizations.

## Features

- Convert natural-language questions into SQL
- Validate SQL queries using SQLGlot
- Execute read-only queries on PostgreSQL
- Generate AI-powered insights
- Create interactive Plotly visualizations
- Support conversational follow-up questions
- Maintain query history

## Tech Stack

Python · PostgreSQL · Pandas · SQLAlchemy · LLM API · LangGraph · SQLGlot · Streamlit · Plotly

## Workflow

```text
User Question
     ↓
SQL Generation
     ↓
SQL Validation
     ↓
PostgreSQL Execution
     ↓
AI Insight Generation
     ↓
Results & Visualizations
```

```mermaid
flowchart TD
    A[User Question] --> B[Gemini SQL Generation]
    B --> C[SQL Validation - SQLGlot]
    C --> D[PostgreSQL Execution]
    D --> E[AI Insight Generation]
    E --> F[Results and Plotly Charts]
```

## Dataset

**Olist Brazilian E-Commerce Dataset**
**Source:** [Brazilian E-Commerce Public Dataset by Olist (Kaggle)](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce)
- 9 source datasets
- 112,650 records in the analytics fact table
- One row per order item
- 0 duplicate order items
- 0 unmatched customer, product, and seller references

## Project Status

Version 1 - Local AI-powered analytics application.
