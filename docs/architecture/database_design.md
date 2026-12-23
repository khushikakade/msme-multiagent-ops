# Database Design

## Multi-Tenant Relational Model
All business-owned tables include `business_id` for strict tenant isolation.

### Core Tables
- `businesses`, `users`
- `customers`, `orders`, `order_items`, `product_variants`
- `suppliers`, `supplier_quotes`
- `materials`, `inventory`
- `quotations`, `payments`
- `production_tasks`, `shipments`
- `agent_runs`, `agent_messages`, `approval_requests`, `audit_logs`

Database access is encapsulated in `backend/app/db/repositories/` so agents never execute raw SQL directly.
