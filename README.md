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
