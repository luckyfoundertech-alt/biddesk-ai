# BidDesk AI — single-owner enterprise launch checklist

## Account model
Designed for a single owner account with no invitations, team seats or public role assignment. The owner may manage multiple company profiles and bid workspaces. Platform-admin status is granted out-of-band after identity verification.

## Security gates
- HTTPS, managed PostgreSQL with private networking, private S3-compatible bucket, encryption, short-lived signed download URLs and backups.
- Store secrets in the hosting provider's secret manager. Rotate JWT and provider credentials; never commit environment files.
- Add email verification, password reset, refresh-token rotation, login throttling, security headers, dependency scanning and independent penetration testing before public launch.
- Malware scanning and quarantine must be enabled at the object-storage boundary before accepting arbitrary uploads in production.
- PDF/DOCX extraction is text extraction only. Scanned PDFs need OCR; extracted content is untrusted input.

## Tender data integrations
- GeM, CPPP and each state portal are separate integrations. Obtain documented API/feed permission or explicit authorization for every source.
- Preserve source IDs, canonical URLs, fetched timestamps, payload hashes, corrigendum history and document provenance.
- Implement per-source adapters with retry/backoff, rate limits, health checks, deduplication and freshness indicators.
- Until an adapter is authorized, configured and validated, show that source as unavailable. Do not claim live coverage.
- Never collect portal passwords/OTPs, bypass CAPTCHA, impersonate a bidder or submit bids automatically.

## AI analysis and evidence
- Persist immutable runs with model/version, prompt version, input hash, source snapshot, evidence quote, page/section, confidence, tokens and estimated cost.
- Mark findings verified-from-source, inferred or missing. Never guarantee eligibility. Require owner review.
- Add quotas, monthly usage rollups, cost alerts and abuse limits before paid plans.

## Billing lifecycle
- Use Razorpay test mode first. Verify webhook signatures, persist event IDs, enforce idempotency, reconcile captured/refunded payments and implement trialing, active, past_due, cancelled and expired states.
- Never activate subscriptions from browser redirects. Only verified server-side events change entitlements.

## Deployment and Android release
- Use separate managed hosting for Next.js and FastAPI, managed PostgreSQL, queue and private object storage. Do not use ROSO AI infrastructure.
- Configure production domain, DNS, TLS, CORS, rate limiting, WAF, monitoring, error tracking, backups and restore drills.
- Build Android release APK/AAB in CI, sign with a private keystore stored outside GitHub, verify package ID and permissions, and test install/update/network/offline flows on real devices.
- A source repository or CI workflow alone does not mean a website is deployed or a signed APK has been tested.

## Official source discovery references
- CPPP provides a centralized tender-information discovery point and publishes tender notices, corrigenda and awards. Its public FAQ describes tender search and the role of departments publishing notices; it does not provide a general public developer API specification for third-party read access.
- NIC's official State/UT eProcurement directory is represented in services/api/app/state_portals.py. This is a link directory, not proof of API access or permission to crawl.
- GeM API material describes REST-based integrations but notes production endpoints are restricted to secured networks/VPN in the referenced government RFP. Obtain current written GeM integration approval and endpoint credentials before enabling any adapter.
- A commercial data syndication provider may be evaluated only after due diligence on source rights, freshness, coverage, document redistribution rights, SLA, security and contractual permission to re-display the data.
