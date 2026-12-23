# Agent Architecture

## Specialised Agents
1. **Order Intelligence Agent**: Extracts structured requirements from natural-language enquiries, detects missing fields, and identifies order modifications.
2. **Pricing Agent**: Computes quotations using deterministic pricing tools, estimates margins, and explains pricing decisions.
3. **Supplier Intelligence Agent**: Evaluates supplier quotes on price, reliability, lead time, and quality.
4. **Inventory Agent**: Checks material availability, estimates shortages, and calculates procurement needs.
5. **Production Planning Agent**: Evaluates capacity, estimates completion times, and re-plans on order changes.
6. **Payment Agent**: Tracks advances, balances, and overdue payments (never executes payments without approval).
7. **Fulfilment Agent**: Tracks dispatch, delivery commitments, and exceptions.
8. **Customer Communication Agent**: Drafts quotations and updates using approved order data.
9. **Orchestrator**: Coordinates agent execution via LangGraph, manages shared `AgentState`, handles retries, and enforces human approval gates.
