# BidDesk AI

Single-owner tender discovery and bid-preparation workspace for India.

## Product scope
- Exactly one owner login; registration is one-time and can be restricted with OWNER_EMAIL. No invitations, shared accounts or team seats.
- Multiple company profiles and bid workspaces under that owner.
- Intended source coverage: GeM, CPPP and State Government portals across India. Live feeds are not claimed until each source is authorized, connected and validated.
- AI support: tender summarization, evidence-oriented eligibility review, compliance checklists, document readiness and BOQ planning.
- Final bid submission is always performed by the authorized seller on the official portal. The product does not collect portal passwords/OTPs, bypass CAPTCHA or auto-submit bids.

## Repository
- apps/web: Next.js landing, sign-in/register, owner dashboard and document vault UI
- apps/mobile: Expo Android source foundation
- services/api: FastAPI auth, workspaces, tender search, AI analysis history, private document vault, usage metering, source readiness and Razorpay foundation
- database/schema.sql and database/migrations: PostgreSQL schema and incremental migrations
- docs: architecture and production launch requirements

## Database setup
Apply in order:
1. database/schema.sql
2. database/migrations/002_auth_admin.sql
3. database/migrations/003_single_owner_security_vault.sql
4. database/migrations/004_analysis_history.sql
5. database/migrations/005_billing_lifecycle.sql
6. database/migrations/006_webhook_idempotency.sql

After creating and verifying the owner's account, grant platform-admin access manually in a trusted database session:
UPDATE users SET is_platform_admin=true WHERE email=lower('OWNER_EMAIL');

## Local development
1. Copy services/api/.env.example to services/api/.env and configure DATABASE_URL plus a random JWT_SECRET of at least 32 characters.
2. Install API dependencies: pip install -r services/api/requirements.txt.
3. Start API from services/api: uvicorn app.main:app --reload --port 8000.
4. Copy apps/web/.env.example to apps/web/.env.local, set NEXT_PUBLIC_API_URL, then run npm install && npm run dev from apps/web.
5. Configure private S3-compatible storage before document upload; configure OpenRouter before AI analysis; configure Razorpay test keys before billing tests.

Never commit secrets. Use separate development and production infrastructure. This project must not use or depend on ROSO AI infrastructure.

## Implemented foundation
- Password hashing and signed access-token login/register.
- Personal and company workspace creation and authenticated workspace access.
- Search over tender records already ingested into PostgreSQL.
- OpenRouter structured analysis with persisted history, evidence payload, token counts and estimated usage cost.
- PDF/DOCX text extraction, private S3-compatible object storage upload, checksum and short-lived signed download URLs.
- Authorized tender-feed readiness registry; no fake/live data is generated.
- Razorpay order creation, signed webhook event idempotency and monthly subscription activation/cancellation foundation.
- Owner-only admin metrics endpoints.
- Web login/register, dashboard and document-vault UI.
- GitHub Actions CI workflow.

## Not yet production-ready
- Email verification, password reset, refresh-token rotation, rate limiting and hardened HttpOnly-cookie sessions.
- Malware scanning/quarantine, OCR for scanned PDFs, retention/deletion workflows and independent security review.
- Actual authorized GeM/CPPP/state data contracts and working per-portal adapters.
- Recurring auto-debit, tax invoices, refunds, payment reconciliation and full admin support workflows.
- Production hosting/domain, secrets, backups, monitoring, restore drills and penetration testing.
- Android release build, private signing key setup and real-device installation testing.

See docs/integrations-and-launch-checklist.md before production deployment.