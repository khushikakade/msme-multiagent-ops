# Workflow Diagrams

## Order Modification Impact Workflow

```mermaid
flowchart TD
    A[Customer Modifies Order] --> B[Order Intelligence Agent: Detect Delta]
    B --> C[Pricing Agent: Recalculate Cost & Margin]
    B --> D[Inventory Agent: Check Material Delta]
    B --> E[Production Agent: Re-evaluate Capacity & Deadline]
    C --> F[Orchestrator: Aggregate Impact]
    D --> F
    E --> F
    F --> G{Human Approval Required?}
    G -->|Yes| H[Approval Manager: Request Owner Sign-off]
    H --> I[Customer Communication Agent: Send Approved Update]
```
