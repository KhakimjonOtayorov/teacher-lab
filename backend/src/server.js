require('dotenv').config();
const express = require('express');
const session = require('express-session');
const PgSession = require('connect-pg-simple')(session);
const { Pool } = require('pg');
const bcrypt = require('bcryptjs');
const cors = require('cors');
const helmet = require('helmet');
const rateLimit = require('express-rate-limit');
const path = require('node:path');
const fs = require('node:fs');

const required = ['DATABASE_URL', 'SESSION_SECRET', 'ALLOWED_ORIGINS'];
for (const key of required) {
  if (!process.env[key]) {
    console.error('Missing required environment variable:', key);
    process.exit(1);
  }
}
if (process.env.SESSION_SECRET.length < 32) {
  console.error('SESSION_SECRET must contain at least 32 characters.');
  process.exit(1);
}

const app = express();
const pool = new Pool({
  connectionString: process.env.DATABASE_URL,
  ssl: process.env.NODE_ENV === 'production' ? { rejectUnauthorized: false } : undefined
});
const allowedOrigins = process.env.ALLOWED_ORIGINS.split(',').map(x => x.trim()).filter(Boolean);

app.set('trust proxy', 1);
app.disable('x-powered-by');
app.use(helmet({ crossOriginResourcePolicy: { policy: 'cross-origin' } }));
app.use(cors({
  origin(origin, callback) {
    if (!origin || allowedOrigins.includes(origin)) return callback(null, true);
    return callback(new Error('Origin is not allowed'));
  },
  credentials: true
}));
app.use(express.json({ limit: '20kb' }));

// Serve the separate central-admin frontend from the same origin as this API.
// This keeps the session cookie first-party and avoids third-party-cookie blocking.
const adminDirectory = path.resolve(__dirname, '../../admin');
app.use(express.static(adminDirectory, { index: false, maxAge: process.env.NODE_ENV === 'production' ? '1h' : 0 }));
app.get('/', (_req, res) => res.sendFile(path.join(adminDirectory, 'index.html')));
app.get('/admin', (_req, res) => res.redirect('/'));
app.use(session({
  store: new PgSession({
    pool,
    tableName: 'admin_sessions',
    createTableIfMissing: true,
    pruneSessionInterval: 15 * 60
  }),
  name: 'darslab_admin_session',
  secret: process.env.SESSION_SECRET,
  resave: false,
  saveUninitialized: false,
  cookie: {
    httpOnly: true,
    secure: process.env.NODE_ENV === 'production',
    sameSite: 'lax',
    maxAge: 8 * 60 * 60 * 1000,
    ...(process.env.COOKIE_DOMAIN ? { domain: process.env.COOKIE_DOMAIN } : {})
  }
}));

const loginLimiter = rateLimit({
  windowMs: 15 * 60 * 1000,
  limit: 8,
  standardHeaders: 'draft-7',
  legacyHeaders: false,
  message: { error: 'Urinishlar soni oshib ketdi. 15 daqiqadan keyin qayta urinib ko‘ring.' }
});

function requireAllowedOrigin(req, res, next) {
  const origin = req.get('origin');
  if (origin && !allowedOrigins.includes(origin)) {
    return res.status(403).json({ error: 'So‘rov manbasi ruxsat etilmagan.' });
  }
  next();
}

function requireSuperAdmin(req, res, next) {
  if (!req.session.admin || req.session.admin.role !== 'super_admin') {
    return res.status(401).json({ error: 'Avval administrator sifatida tizimga kiring.' });
  }
  next();
}

async function audit(req, adminId, event) {
  try {
    await pool.query(
      'INSERT INTO admin_audit_logs(admin_user_id,event_type,ip_address,user_agent) VALUES($1,$2,$3,$4)',
      [adminId || null, event, req.ip || null, req.get('user-agent') || null]
    );
  } catch (err) {
    console.error('Audit log error:', err.message);
  }
}

app.get('/api/health', async (_req, res) => {
  try {
    await pool.query('SELECT 1');
    res.json({ status: 'ok', service: 'dars-lab-central-admin-api' });
  } catch {
    res.status(503).json({ status: 'unavailable' });
  }
});

app.post('/api/auth/login', requireAllowedOrigin, loginLimiter, async (req, res, next) => {
  try {
    const { identifier, email, password } = req.body || {};
    const suppliedEmail = String(email || '').trim().toLowerCase();
    const suppliedIdentifier = String(identifier || '').trim();
    if (!password || (!suppliedEmail && !suppliedIdentifier) || String(password).length > 200) {
      return res.status(400).json({ error: 'Login/e-mail va parolni kiriting.' });
    }

    const result = await pool.query(
      `SELECT id,email,login,full_name,password_hash,role,is_active
       FROM admin_users
       WHERE (LOWER(email)=LOWER($1) OR login=$2)
       LIMIT 1`,
      [suppliedEmail || suppliedIdentifier, suppliedIdentifier || suppliedEmail]
    );
    const admin = result.rows[0];
    const emailMatches = !suppliedEmail || admin && admin.email.toLowerCase() === suppliedEmail;
    const valid = admin && admin.is_active && emailMatches &&
      await bcrypt.compare(String(password), admin.password_hash);

    if (!valid) {
      await audit(req, admin?.id, 'login_failed');
      return res.status(401).json({ error: 'Kiritilgan ma’lumotlar noto‘g‘ri yoki hisob faol emas.' });
    }

    req.session.regenerate(async err => {
      if (err) return next(err);
      req.session.admin = {
        id: admin.id,
        email: admin.email,
        login: admin.login,
        fullName: admin.full_name,
        role: admin.role
      };
      req.session.save(async saveErr => {
        if (saveErr) return next(saveErr);
        await pool.query('UPDATE admin_users SET last_login_at=NOW() WHERE id=$1', [admin.id]);
        await audit(req, admin.id, 'login_success');
        res.json({ authenticated: true, admin: req.session.admin });
      });
    });
  } catch (err) {
    next(err);
  }
});

app.get('/api/auth/me', requireSuperAdmin, (req, res) => {
  res.json({ authenticated: true, admin: req.session.admin });
});

app.post('/api/auth/logout', requireAllowedOrigin, (req, res, next) => {
  const adminId = req.session?.admin?.id;
  req.session.destroy(async err => {
    if (err) return next(err);
    res.clearCookie('darslab_admin_session', {
      httpOnly: true, secure: process.env.NODE_ENV === 'production', sameSite: 'none'
    });
    await audit(req, adminId, 'logout');
    res.json({ authenticated: false });
  });
});

app.get('/api/admin/summary', requireSuperAdmin, async (_req, res, next) => {
  try {
    const { rows } = await pool.query(
      `SELECT COUNT(*)::int AS total_admins,
              COUNT(*) FILTER (WHERE is_active)::int AS active_admins
       FROM admin_users`
    );
    res.json({ adminAccounts: rows[0], note: 'Pedagoglar va darslar statistikasi keyingi integratsiya bosqichida ulanadi.' });
  } catch (err) { next(err); }
});

app.use((err, _req, res, _next) => {
  console.error(err);
  res.status(500).json({ error: 'Serverda kutilmagan xatolik yuz berdi.' });
});

const port = Number(process.env.PORT || 8080);
async function start() {
  const schemaPath = path.resolve(__dirname, '../db/schema.sql');
  const schema = fs.readFileSync(schemaPath, 'utf8');
  await pool.query(schema);
  app.listen(port, () => console.log(`DARS LAB central admin listening on ${port}`));
}
start().catch(err => {
  console.error('Database initialization failed:', err.message);
  process.exit(1);
});
