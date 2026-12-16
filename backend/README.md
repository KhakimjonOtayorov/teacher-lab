# DARS LAB API — backend foundation

FastAPI backend for a multi-tenant education platform.

## Implemented in this branch
- Registration using email, phone, or both; at least one contact is required.
- Password hashing with Argon2.
- Login using either email address or phone number plus password.
- JWT bearer access token and `/auth/me`.
- Email/phone verification-code endpoints with a development-only code preview.
- PostgreSQL models for users, organizations, memberships and verification codes.
- Organization creation and membership request endpoints.
- Alembic migration environment.

## Local setup
1. Create a PostgreSQL database.
2. Copy `.env.example` to `.env`; set a strong random `JWT_SECRET`.
3. Create a virtual environment and install `pip install -r requirements.txt`.
4. From this directory run `alembic revision --autogenerate -m "initial schema"`, inspect the generated migration, then `alembic upgrade head`.
5. Run `uvicorn app.main:app --reload`.
6. API docs: `/docs`.

## Registration API
- `POST /api/v1/auth/register`: `full_name`, `password`, and at least one of `email` or `phone`.
- `POST /api/v1/auth/login`: `identifier` (email or international phone format) and `password`.
- `GET /api/v1/auth/me`: authenticated profile.
- `POST /api/v1/auth/verification/request`: authenticated request with `channel=email|phone`.
- `POST /api/v1/auth/verification/confirm`: authenticated confirmation with `channel` and six-digit `code`.

## Verification delivery status
Email and SMS providers are not connected yet. In development only, the request endpoint returns a temporary development code so the flow can be tested. In non-development environments it returns HTTP 503 until a real delivery provider is configured. Do not deploy the development code preview.

## Production blockers
This is not production-ready yet. Before public launch, implement real email/SMS providers, email/phone change verification, rate limiting and resend cooldowns, password reset, refresh-token rotation, migrations reviewed and applied to the real database, tenant-level permission enforcement for all resources, admin approval endpoints, audit logs, backups, monitoring and automated tests. Do not deploy with the example JWT secret.
