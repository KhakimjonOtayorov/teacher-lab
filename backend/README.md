# DARS LAB API — foundation

FastAPI backend foundation for the multi-tenant DARS LAB platform.

## Included
- User registration, login and current-user endpoint
- Password hashing (Argon2 via pwdlib)
- JWT access tokens
- Organization creation and memberships
- Teacher join requests with pending approval status
- Role and organization-type enums
- PostgreSQL persistence through SQLAlchemy

## Local setup
1. Create a PostgreSQL database.
2. Copy `.env.example` to `.env` and set a long random `JWT_SECRET`.
3. Create and activate a virtual environment.
4. Install: `pip install -r requirements.txt`
5. Run migrations (Alembic setup is the next implementation task), then start: `uvicorn app.main:app --reload` from this directory.

API docs: `/docs`.

## Important production gaps
This is a development foundation, not production-ready authentication. Before public deployment add Alembic migrations, email verification, password reset, refresh-token rotation, rate limiting, audit logs, organization-admin approval endpoints, permission checks on every tenant resource, secure cookie/session strategy, secrets management, backups and automated tests. Do not deploy with the example JWT secret.
