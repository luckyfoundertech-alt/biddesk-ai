# Integration and launch checklist

## Accounts and security
- [x] Password hashing, signed access tokens, authenticated API routes
- [x] Personal workspace at registration; company workspace creation
- [ ] Email verification, password reset, refresh-token rotation, rate limiting and login audit
- [ ] Fine-grained workspace role checks on every company-scoped route
- [ ] Independent security review and penetration test

## Tender data
- [x] Normalized tender model and search over ingested records
- [ ] Obtain documented, authorized GeM, CPPP and state-portal data access
- [ ] Build per-source adapters, pagination, retry, deduplication, corrigendum versioning and monitoring
- [ ] Validate source terms, rate limits, provenance and update frequency

No live tender feed is claimed until source access is authorized and tested with real records.

## AI and documents
- [x] OpenRouter analysis provider interface with evidence-oriented structured output
- [ ] PDF/DOCX extraction, malware scanning, private object storage and signed download URLs
- [ ] Persist analysis, page-level evidence and token/cost logs
- [ ] Human review of eligibility decisions

## Billing and admin
- [x] Subscription/payment schema foundation
- [ ] Razorpay account, order creation, webhook signature verification, idempotency and reconciliation
- [x] Platform admin metrics endpoint (requires explicit database admin flag)
- [ ] Admin user/tenant controls, support tooling, audit screens and payment reconciliation

## Release
- [ ] Production database, Redis, private storage, secrets and domain
- [ ] HTTPS, backups, monitoring, privacy policy and terms
- [ ] CI build/test, dependency scanning and deployment approval
- [ ] Android release build, app signing and device testing
- [ ] End-to-end tests with test accounts and test payments
