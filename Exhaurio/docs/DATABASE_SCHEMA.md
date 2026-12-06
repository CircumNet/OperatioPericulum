# Database schema

Canonical SQLAlchemy models: `backend/app/models.py`.

| Table | Purpose |
|---|---|
| users | Operator identities and roles |
| campaigns | Campaign, network, token, allocation, destination, active window |
| wallets | Public addresses associated with users |
| claims | Eligibility and claim lifecycle |
| transactions | Observed/submitted transaction metadata |
| withdrawal_requests | Request, separate approver, destination, amount, status |
| audit_events | Administrative and security audit trail |

Production additions: unique `(campaign_id, network, wallet_address)` claim constraint; idempotency keys;
NUMERIC(78,0) token base-unit quantities; restrictive DB roles; immutable audit permissions; maker/checker
withdrawal approvals; address allowlists; retention and backup policies.
