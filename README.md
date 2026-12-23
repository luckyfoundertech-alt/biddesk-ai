# BidDesk AI

Multi-tenant tender discovery and bid-preparation SaaS for India.

## Product scope
- Tender coverage: GeM, CPPP and State Government portals, all India.
- Accounts: individual users and multiple company workspaces with team roles.
- AI assistance: tender summarization, eligibility evidence, compliance checklist, document readiness and BOQ planning.
- Submission: authorized sellers review and submit on the official procurement portal. The product does not collect GeM passwords/OTPs, bypass CAPTCHA or auto-submit bids.

## Monorepo
- `apps/web`: Next.js web app with landing, login/register and workspace dashboard starter
- `apps/mobile`: Expo React Native Android app source
- `services/api`: FastAPI authentication, workspaces, tender search, AI provider and Razorpay integration foundation
- `database/schema.sql`: PostgreSQL schema
- `database/migrations`: incremental migrations
- `docs/`: architecture and launch requirements

## Local development
1. Create a PostgreSQL database and apply `database/schema.sql`, then `database/migrations/002_auth_admin.sql`.
2. Copy `services/api/.env.example` to `.env`, set `DATABASE_URL` and a random `JWT_SECRET` of at least 32 characters.
3. Install API dependencies with `pip install -r services/api/requirements-dev.txt`.
4. Start API from `services/api` with `uvicorn app.main:app --reload --port 8000`.
5. Copy `apps/web/.env.example` to `apps/web/.env.local`, then run `npm install && npm run dev` from `apps/web`.
6. Configure OpenRouter and Razorpay keys only when ready to test those integrations.

Never commit secrets. Use separate development and production infrastructure. This repository does not use or depend on ROSO AI infrastructure.

## Implemented in this repository
- Password hashing and signed access-token login/register endpoints
- Personal workspace creation and company workspace creation
- Authenticated workspace listing and tender search over records already ingested into PostgreSQL
- OpenRouter-based structured tender-analysis provider interface
- Razorpay order creation and signed webhook verification foundation
- Admin overview endpoint guarded by a database-only platform-admin flag
- Web login/register and workspace dashboard starter
- CI workflow for API tests and web production build

## Not yet production-ready
- Email verification, password reset, refresh-token rotation, throttling and complete role enforcement
- Live GeM/CPPP/state tender connectors; no live feed is claimed
- Private document upload, malware scanning, extraction and retention controls
- Persisted AI analyses, evidence page mapping and AI usage metering
- Full admin UI, user support workflows and finance reconciliation
- Razorpay end-to-end verification with your live/test account and subscription lifecycle
- Production hosting/domain, secrets, backups, monitoring, security review and signed Android APK

See [docs/integrations-and-launch-checklist.md](docs/integrations-and-launch-checklist.md).