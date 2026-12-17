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

## Render + Neon deployment

The repository root contains `render.yaml`. In Render, create a new Blueprint and connect `darslabuz/dars-lab.uz` on branch `main`. Render reads the Blueprint and creates the Node web service `dars-lab-central-admin`. The service serves both the administrator UI and its API from the same origin.

1. Create a Neon project and database. In the Neon Console, open **Connect**, select the project branch, database and role, and copy the **pooled** connection string (the hostname includes `-pooler`; keep `sslmode=require`).
2. In Render's Blueprint setup, provide that connection string for the secret `DATABASE_URL`. Do not paste it into GitHub or a chat.
3. Apply the Blueprint. Render generates `SESSION_SECRET`; the service initializes the administrator tables at startup.
4. Open the deployed service URL, which is the administrator site and API origin. Health check: `/api/health`.
5. Create the first Super Admin from the Render service Shell by running `npm run admin:create` in the service's `backend` working directory. Enter the confirmed e-mail `khakimjonotayorov27@gmail.com`, login `admin007`, display name, and a new password of at least 12 characters when prompted. Password input is masked and only its bcrypt hash is stored.
6. Sign in at the Render service URL. Keep the original GitHub Pages admin URL as a code preview only; it has no backend connection configured.

The current blueprint uses Render's free web-service plan for an initial prototype. Free instances may sleep when idle; choose an appropriate paid plan before relying on continuous production availability. Neon database plan, compute, region and usage limits depend on the project selected in the Neon Console.

Do not share the Neon connection string, Render environment values, session secret, or administrator password in chat. Add and manage them only in the respective service dashboards.

## API

- `POST /api/auth/login` — JSON: `{ "identifier": "admin007", "email": "khakimjonotayorov27@gmail.com", "password": "..." }`
- `GET /api/auth/me` — current session.
- `POST /api/auth/logout` — end session.
- `GET /api/admin/summary` — protected Super Admin endpoint.

## Deployment

Deploy this directory to a Node.js hosting service that supports persistent environment variables and PostgreSQL connectivity. Set the exact admin frontend origin in `ALLOWED_ORIGINS`. Configure the frontend API base URL after the backend has a public HTTPS URL. GitHub Pages alone cannot run this API or host PostgreSQL.
