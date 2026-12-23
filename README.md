# BidDesk AI

Multi-tenant tender discovery and bid-preparation SaaS for India.

## Product scope
- Tender coverage: GeM, CPPP and State Government portals, all India.
- Accounts: individual users and multiple company workspaces with team roles.
- AI assistance: tender summarization, eligibility evidence, compliance checklist, document readiness and BOQ planning.
- Submission: the authorized seller reviews and submits on the official procurement portal. This product does not collect GeM passwords/OTPs, bypass CAPTCHA or auto-submit bids.

## Monorepo
- `apps/web`: Next.js web SaaS
- `apps/mobile`: Expo React Native Android app
- `services/api`: FastAPI API
- `database/schema.sql`: PostgreSQL initial schema
- `docs/architecture.md`: architecture and implementation plan

## Local development
See each app's README. Never commit secrets. Copy `.env.example` to a local env file and configure separate development services. This repository does not use or depend on ROSO AI infrastructure.

## Status
Foundation scaffold. Production launch requires configured auth, approved tender data feeds, storage, AI provider, Razorpay account/webhooks, Android signing and end-to-end security/testing.
