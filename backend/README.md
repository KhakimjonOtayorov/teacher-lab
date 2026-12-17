# DARS LAB — Central Admin API

This service provides server-side authentication for the separate central administrator site.

## Security model

- PostgreSQL stores administrator accounts and audit events.
- Passwords are hashed with bcrypt (12 rounds); plaintext passwords are never stored.
- Login is rate-limited.
- Authentication uses an HTTP-only, Secure (in production), SameSite=None session cookie.
- Only the `super_admin` role is accepted by protected routes.
- CORS must be restricted to the exact administrator-site origin.
- Never commit `.env`, database credentials, session secrets, or password hashes.

## Required environment

Copy `.env.example` to `.env` and set:
- `DATABASE_URL`: managed PostgreSQL connection string.
- `SESSION_SECRET`: at least 32 random characters.
- `ALLOWED_ORIGINS`: exact admin frontend origin(s), comma separated.
- `NODE_ENV=production` in production.

## Database setup

Run the SQL in `db/schema.sql` against the PostgreSQL database. The session store creates its own session table at startup.

## Create the first Super Admin

Install dependencies with `npm install`, then run `npm run admin:create`.
The script prompts for e-mail, login, display name and a hidden password. Use the authorized account details:
- E-mail: `khakimjonotayorov27@gmail.com`
- Login: `admin007`
- Display name: enter the administrator's confirmed full name when prompted.

Choose a new password of at least 12 characters. The password typed into the prompt is hashed before it is saved.

## Run locally

`npm start` starts the API. Health check: `GET /api/health`.

## API

- `POST /api/auth/login` — JSON: `{ "identifier": "admin007", "email": "khakimjonotayorov27@gmail.com", "password": "..." }`
- `GET /api/auth/me` — current session.
- `POST /api/auth/logout` — end session.
- `GET /api/admin/summary` — protected Super Admin endpoint.

## Deployment

Deploy this directory to a Node.js hosting service that supports persistent environment variables and PostgreSQL connectivity. Set the exact admin frontend origin in `ALLOWED_ORIGINS`. Configure the frontend API base URL after the backend has a public HTTPS URL. GitHub Pages alone cannot run this API or host PostgreSQL.
