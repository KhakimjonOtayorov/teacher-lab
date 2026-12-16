# DARS LAB API — backend foundation

FastAPI backend for a multi-tenant education platform.

## Implemented in this branch
- Registration using email, phone, or both; at least one contact is required.
- Password hashing with Argon2.
- Login using either email address or phone number plus password.
- JWT bearer access token and `/auth/me`.
- Verification delivery adapters: PlayMobile for SMS and Resend for email.
- Six-digit verification codes, ten-minute expiry and five-attempt verification limit.
- PostgreSQL models for users, organizations, memberships and verification codes.
- Organization creation and membership request endpoints.
- Alembic migration environment.

## Provider configuration
Copy `.env.example` to `.env` and provide credentials on the backend host only.

### Resend
- `RESEND_API_KEY`: API key from the Resend dashboard.
- `RESEND_FROM_EMAIL`: verified sender, for example `DARS LAB <auth@your-verified-domain.uz>`.
- Verify the sending domain in Resend and configure its DNS records before production use.

### PlayMobile
- `PLAYMOBILE_USERNAME` and `PLAYMOBILE_PASSWORD`: API credentials issued for the DARS LAB account.
- `PLAYMOBILE_ORIGINATOR`: approved sender name (originator) configured by PlayMobile.
- `PLAYMOBILE_API_URL`: defaults to the documented HTTPS endpoint.

The code uses PlayMobile HTTP API Basic authentication and its `messages` JSON payload. Phone numbers are sent as `998XXXXXXXXX` without a plus sign. A successful provider API acceptance is not proof of final handset delivery; delivery statuses can be added using PlayMobile's status callback.

## Local setup
1. Create a PostgreSQL database.
2. Copy `.env.example` to `.env`; set a strong random `JWT_SECRET` and provider credentials.
3. Create a virtual environment and install `pip install -r requirements.txt`.
4. From this directory run `alembic revision --autogenerate -m "initial schema"`, inspect the generated migration, then `alembic upgrade head`.
5. Run `uvicorn app.main:app --reload`.
6. API docs: `/docs`.

## Registration API
- `POST /api/v1/auth/register`: `full_name`, `password`, and at least one of `email` or `phone`.
- `POST /api/v1/auth/login`: `identifier` (email or international phone format) and `password`.
- `GET /api/v1/auth/me`: authenticated profile.
- `POST /api/v1/auth/verification/request`: authenticated request with `channel=email|phone`. Sends through Resend or PlayMobile.
- `POST /api/v1/auth/verification/confirm`: authenticated confirmation with `channel` and six-digit `code`.

## Production readiness notes
This is an integration foundation, not a production launch certification. Provider credentials and sender/domain approvals must be configured and tested in the respective dashboards. Add request throttling, resend cooldowns, provider delivery callbacks, password reset, refresh-token rotation, reviewed/applied database migrations, tenant-level permission enforcement, audit logs, backups, monitoring and automated integration tests before public launch. Never commit `.env`, provider credentials or production JWT secrets.
