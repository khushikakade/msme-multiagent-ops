# Multi-Agent AI/ML Operations System for Indian MSME & D2C Businesses

An industry-oriented, multi-agent AI/ML system for automating and intelligently coordinating the operations of Indian micro, small, and D2C businesses handling customised and made-to-order products (e.g., custom T-shirt & merchandise brands like DwiSakhi, personalised gifting, wedding/event merchandise, and handmade product businesses).

## Objectives

- **Structured Order Intake & Impact Analysis**: Capture enquiries from WhatsApp, Instagram, websites, and direct channels, and propagate order modifications across pricing, materials, suppliers, production, and delivery.
- **Deterministic Financial & Business Rules**: Perform all INR pricing, tax, discount, margin, and payment calculations using Python `Decimal`—never LLM arithmetic.
- **Predictive ML Models**: Build and evaluate genuine ML models for supplier reliability, delivery-time prediction, order risk classification, and demand forecasting.
- **Human-in-the-Loop Multi-Agent Orchestration**: Coordinate specialised agents (Order Intelligence, Pricing, Supplier, Inventory, Production, Payment, Fulfilment, Customer Communication) with explicit human approval gates for consequential actions.
- **Multi-Tenant Isolation & Auditability**: Isolate all business data by `business_id` with full traceability and audit logs.

## Technology Stack

- **Language**: Python 3.10+ (tested on Python 3.10.11)
- **Backend**: FastAPI, Pydantic v2, SQLAlchemy, PostgreSQL
- **Agent Orchestration**: LangGraph (introduced incrementally)
- **ML & Data**: NumPy, Pandas, SciPy, scikit-learn, MLflow
- **Frontend**: React + TypeScript
- **Testing & Quality**: pytest, Ruff

## Project Structure

- `backend/app/core/`: Configuration, constants, exceptions, logging, and security
- `backend/app/domain/`: Domain models, schemas, enums, and deterministic business rules
- `backend/app/agents/`: Specialised agents, shared state, and orchestration
- `backend/app/workflows/`: Explicit operational workflows (order creation, modification, quotation, etc.)
- `backend/app/ml/`: Data pipelines, feature engineering, models, training, evaluation, and inference
- `backend/app/db/`: SQLAlchemy models, repositories, session management, and migrations
- `backend/app/integrations/`: External channel and service abstractions (WhatsApp, Instagram, Razorpay, shipping, email)
- `frontend/`: React + TypeScript business dashboard
- `docs/`: System architecture, agent design, database schema, workflows, and learning notes

## Setup

```bash
python -m venv .venv
# Windows PowerShell:
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

Run tests and linter from `multi-agent-ml-system/`:

```bash
pytest
ruff check backend
```
