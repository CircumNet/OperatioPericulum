# MultiChain Ad & Token Distribution Platform

Linux-first starter for transparent campaigns, token eligibility, read-only wallet monitoring, authorized treasury workflows, and controlled Web3 security research.

## Safety boundaries
- Production wallet integration is read-only until a user explicitly approves a clearly displayed transaction.
- Never request seed phrases, private keys, exchange passwords, or visitor API secrets.
- The security lab uses synthetic wallets and simulated events only. It does not cloak malicious pages, harvest credentials, build asset-draining approvals, or retry rejected signatures.
- Campaign pages must identify the real operator and project; no impersonation.
- Treasury withdrawals require authenticated operators, allowlisted destinations, and explicit approval.

## Networks
Ethereum (1), BNB Smart Chain (56), Polygon (137), Base (8453), TRON, and Solana. Native balance reads are implemented; token-account indexing and contract-specific claim support are extension points.

## Docker quick start
```bash
cp .env.example .env
# Set APP_SECRET_KEY and RPC URLs in .env
docker compose up --build
```
API: http://localhost:8000/docs | Frontend: http://localhost:5173

## Linux host
Requires Python 3.12+, Node 20+, PostgreSQL 16+, Redis 7+.
```bash
bash scripts/install.sh
cp .env.example .env
# edit .env, start PostgreSQL and Redis
bash scripts/start.sh
```

## CLI
```bash
source .venv/bin/activate
python -m cli.main health
python -m cli.main networks
python -m cli.main balance --network ethereum --address 0x0000000000000000000000000000000000000000
python -m cli.main lab simulate-rejection --attempts 3
```

## Database
SQLAlchemy models are in `backend/app/models.py`. Development:
```bash
python -m backend.app.init_db
```
Use Alembic migrations in production. Tables: users, campaigns, wallets, claims, transactions, withdrawal_requests, audit_events.

## API
- GET /health
- GET /api/v1/networks
- GET /api/v1/wallets/{network}/{address}/balance
- POST/GET /api/v1/campaigns
- POST /api/v1/claims/eligibility
- POST /api/v1/lab/simulate-signature-rejection

This is a development scaffold, not a production-ready financial service. Before public deployment add OIDC/passkeys, role authorization, rate limits, strict CORS, TLS, audited claim contracts, transaction simulation, monitoring, backups, and key rotation.
