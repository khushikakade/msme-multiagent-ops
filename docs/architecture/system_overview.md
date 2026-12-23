# System Overview

## Purpose
This system automates and coordinates operations for Indian micro, small, and D2C businesses handling customised and made-to-order products (e.g., custom T-shirts, personalised gifting, wedding/event merchandise, and handmade goods).

## Architectural Principles
1. **Modular Monolith First**: Clean separation between API, domain rules, services, ML pipelines, agent orchestration, and database persistence without premature microservices.
2. **Deterministic Financial Calculations**: All INR pricing, tax, discount, margin, and payment calculations use Python `Decimal` in `backend/app/domain/`, never LLM arithmetic.
3. **Genuine ML Predictions**: Supplier reliability, delivery-time prediction, order risk, and demand forecasting live in `backend/app/ml/` with explicit evaluation and versioning.
4. **Human-in-the-Loop Governance**: Consequential actions (sending final quotations, committing to suppliers, executing payments, confirming delivery commitments) require explicit human approval.
5. **Multi-Tenant Isolation**: Every business-owned record is scoped by `business_id`.
