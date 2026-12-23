# Hostinger deployment and Android APK handoff

## Website deployment

The supplied temporary domain is:
https://fluffy-honeydew-wasp-14.hostingersite.com

Hostinger supports Next.js through its Node.js Web App deployment flow. In hPanel:
1. Websites → Create site → Web App.
2. Choose the temporary domain above.
3. Import GitHub repository `luckyfoundertech-alt/biddesk-ai`, branch `main`.
4. Set app root directory to `apps/web` if the monorepo root selector is available.
5. Framework: Next.js; Node: 20 or 22; package manager: npm.
6. Build command: `npm run build`.
7. Start command: `npm run start` (the package script binds to `$PORT`).
8. Set `NEXT_PUBLIC_API_URL` to the separately deployed API base URL, e.g. `https://api.example.com` (base URL only; do not append /v1), before build.
9. Deploy, then verify homepage and sign-in page.

Do not deploy the FastAPI API into the Next.js Node app's root. It is a separate Python service and needs a Python-capable host/container runtime, PostgreSQL, and private object storage. The web app is not fully functional until the API URL and its services are deployed and configured. If the Hostinger plan only exposes Node.js Web Apps, use a separate Python-capable service for FastAPI or a suitable Hostinger VPS purchased specifically for BidDesk AI; never reuse ROSO AI infrastructure.

## Required production service configuration

API environment variables are documented in `services/api/.env.example`. At minimum configure:
- PostgreSQL `DATABASE_URL`
- strong random `JWT_SECRET`
- `OWNER_EMAIL` set to the one authorized owner email before opening registration
- `WEB_ORIGIN` set to the website origin above
- private S3-compatible bucket credentials and endpoint
- OpenRouter API key/model
- Razorpay key ID, key secret and webhook secret

Apply `database/schema.sql` then migrations 002 through 006 in order. Create the one owner account once. Promote the owner to platform admin only after verifying the email, using the documented SQL. Never put secrets in GitHub source files.

## Android APK

The Expo EAS build workflow is `.github/workflows/android-apk.yml`. To use it:
1. Create/sign in to an Expo account and initialize EAS from `apps/mobile`.
2. Generate an Expo access token in Expo account settings.
3. Add it to GitHub repository Settings → Secrets and variables → Actions as `EXPO_TOKEN`.
4. Run GitHub Actions → Build Android APK → Run workflow, select `preview`.
5. EAS can generate/manage Android signing credentials during first setup; retain and back up the keystore securely. Never commit it.
6. Download the APK from the EAS build page and install on a real Android device.

The APK uses `EXPO_PUBLIC_API_URL` at build time. Set it to the deployed API URL before the EAS build. The source-code export CI job does not itself produce a signed APK.

## Remaining launch gates

- Hostinger account access and successful deployment are required to make the site live.
- A Python-capable API runtime, managed PostgreSQL, private object storage, AI provider credentials and Razorpay credentials are required for live functionality.
- Expo account token and signing setup are required to produce a signed APK.
- Physical device installation, login, upload, API connectivity and payment sandbox testing must be completed before calling the release production-ready.
