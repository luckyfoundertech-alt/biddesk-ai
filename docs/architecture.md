# BidDesk AI architecture

## Services
- Next.js web client and Expo Android client share a versioned FastAPI API.
- PostgreSQL stores tenant-scoped business data. Every company-owned row carries company_id and is checked against active membership on the server.
- Redis/Celery (to be added) handles ingestion, PDF extraction, AI analysis and notifications.
- Private object storage (S3-compatible) stores tender and company documents; never expose public bucket URLs for private files.
- Payment provider webhooks are signature-verified and idempotent before changing subscription entitlements.

## Tenant model
A user may have a personal workspace and may belong to multiple company workspaces. Roles: owner, admin, bid_manager, member, viewer. Company membership is the authorization boundary. Never trust company_id supplied by a client without verifying membership.

## Tender sources
Use official public portals, documented APIs, licensed feeds or otherwise authorized access. Each adapter records source URL, fetched_at, last_seen_at and source attribution. Respect source terms, robots/rate limits and applicable law. Do not depend on brittle private endpoints or evade access controls.

## AI safety
AI outputs are decision support, not a legal/financial guarantee. Preserve page/section evidence for extracted requirements; distinguish explicit facts from uncertain/missing fields. Never fabricate eligibility, exemptions, EMD or experience claims. Require human review before a bid is finalized.

## Security baseline before production
Email verification, MFA option, rate limits, secure sessions, CSRF protection, strict CORS, upload MIME/size scanning, malware scanning, encryption at rest, audit logs, backups, retention controls, tenant isolation tests and secrets management.
