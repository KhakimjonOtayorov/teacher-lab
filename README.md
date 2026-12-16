# DARS LAB

DARS LAB — O‘zbekiston ta’lim tizimi uchun AI yordamidagi pedagogik loyihalash va metodik ish platformasi.

## Repository tuzilishi
- `index.html` — hozirgi GitHub Pages bosh sahifasi.
- `preview.html` — yangi vizual dizayn prototipi.
- `platform-mvp.html` — brauzerda ishlaydigan dastlabki funksional prototip.
- `backend/` — FastAPI backend poydevori.
- `docs/PRODUCT_SCOPE.md` — mahsulot talablari va MVP mezonlari.

## Ishlab chiqish
Faol ishlab chiqish branch'i: `feature/full-platform-mvp`.

Backendni ishga tushirish bo‘yicha ko‘rsatma: `backend/README.md`.
Mahalliy sozlamalar uchun `backend/.env.example` faylidan foydalaning.

## Xavfsizlik
- Hech qachon parol, API kaliti yoki production secret'larni GitHub'ga joylamang.
- `JWT_SECRET` deploy oldidan kuchli tasodifiy qiymatga almashtirilishi shart.
- Hozirgi backend dastlabki ishlab chiqish poydevori; ommaviy ishga tushirishdan oldin migratsiya, email tasdiqlash, parolni tiklash, audit, rate limiting, tenant ruxsatlari va testlar yakunlanishi kerak.
- Asosiy `main` branch va GitHub Pages sayti hozircha o‘zgartirilmagan.


## Super Admin and backend deployment (MVP)

The Super Admin dashboard is available at `/admin.html` after the backend is deployed:
- Set `SUPER_ADMIN_EMAILS` to one or more administrator email addresses.
- Register an account using one of those addresses and verify the email.
- Open `admin.html`, enter the API base URL, and sign in with that account.
- Dashboard API endpoints are under `/api/v1/admin/*`.

### Self-host the API
1. Copy `backend/.env.production.example` to `backend/.env`.
2. Set a strong unique `JWT_SECRET`, Resend credentials, PlayMobile credentials and sender ID, the verified Super Admin email allowlist, and the actual frontend URL in `CORS_ORIGINS`.
3. Create a root `.env` file containing at least `POSTGRES_PASSWORD` with a strong database password. Optionally set `POSTGRES_USER` and `POSTGRES_DB`.
4. Run `docker compose up --build -d`.
5. Check `https://YOUR_API_HOST/health` and `https://YOUR_API_HOST/docs`.
6. In `admin.html`, enter `https://YOUR_API_HOST/api/v1` as the API base URL.

The included container bootstrap creates the SQLAlchemy tables for the initial MVP. Before a high-availability production launch, replace this bootstrap with reviewed Alembic migrations and configure HTTPS reverse proxy, backups, monitoring, rate limits, provider delivery callbacks, and a proper deployment secret manager.

**Important:** This repository change does not itself provision a cloud server, DNS, TLS certificates, provider accounts, verified sender domain, or API credentials. Real SMS/email delivery and public availability require those external resources to be configured and smoke-tested.
