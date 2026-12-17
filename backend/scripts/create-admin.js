require('dotenv').config();
const readline = require('node:readline');
const { stdin, stdout } = require('node:process');
const bcrypt = require('bcryptjs');
const { Pool } = require('pg');

const rl = readline.createInterface({ input: stdin, output: stdout });
function ask(question) {
  return new Promise(resolve => rl.question(question, resolve));
}
function askHidden(question) {
  return new Promise(resolve => {
    if (!stdin.isTTY || typeof stdin.setRawMode !== 'function') {
      throw new Error('Run this command in an interactive terminal to enter the password securely.');
    }
    stdout.write(question);
    let value = '';
    const onData = ch => {
      const key = ch.toString();
      if (key === '\u0003') process.exit(1);
      if (key === '\r' || key === '\n') {
        stdin.removeListener('data', onData);
        stdin.setRawMode(false);
        stdout.write('\n');
        resolve(value);
      } else if (key === '\u007f' || key === '\b') {
        value = value.slice(0, -1);
      } else if (key >= ' ') {
        value += key;
        stdout.write('*');
      }
    };
    stdin.setRawMode(true);
    stdin.resume();
    stdin.on('data', onData);
  });
}

(async () => {
  if (!process.env.DATABASE_URL) throw new Error('DATABASE_URL is required.');
  const email = (process.env.ADMIN_EMAIL || await ask('Super Admin e-mail: ')).trim().toLowerCase();
  const login = (process.env.ADMIN_LOGIN || await ask('Super Admin login: ')).trim();
  const fullName = (process.env.ADMIN_FULL_NAME || await ask('Ism-familiya: ')).trim();
  rl.close();
  const password = await askHidden('Yangi kuchli parol (kamida 12 belgi): ');
  if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email)) throw new Error('E-mail format is invalid.');
  if (!/^[a-zA-Z0-9_.-]{4,40}$/.test(login)) throw new Error('Login format is invalid.');
  if (password.length < 12) throw new Error('Password must be at least 12 characters.');
  const hash = await bcrypt.hash(password, 12);
  const pool = new Pool({
    connectionString: process.env.DATABASE_URL,
    ssl: process.env.NODE_ENV === 'production' ? { rejectUnauthorized: false } : undefined
  });
  try {
    await pool.query(
      \`INSERT INTO admin_users(email,login,full_name,password_hash,role,is_active)
       VALUES($1,$2,$3,$4,'super_admin',TRUE)
       ON CONFLICT (email) DO UPDATE SET login=EXCLUDED.login, full_name=EXCLUDED.full_name,
       password_hash=EXCLUDED.password_hash, role='super_admin', is_active=TRUE, updated_at=NOW()\`,
      [email, login, fullName, hash]
    );
    console.log('Super Admin account created/updated successfully.');
  } finally {
    await pool.end();
    rl.close();
  }
})().catch(err => {
  console.error(err.message);
  rl.close();
  process.exit(1);
});
