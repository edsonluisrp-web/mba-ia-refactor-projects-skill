'use strict';

const sqlite3 = require('sqlite3');
const { hashPassword } = require('../utils/password');

const SCHEMA = [
  'CREATE TABLE IF NOT EXISTS users (id INTEGER PRIMARY KEY, name TEXT, email TEXT, pass TEXT)',
  'CREATE TABLE IF NOT EXISTS courses (id INTEGER PRIMARY KEY, title TEXT, price REAL, active INTEGER)',
  'CREATE TABLE IF NOT EXISTS enrollments (id INTEGER PRIMARY KEY, user_id INTEGER, course_id INTEGER)',
  'CREATE TABLE IF NOT EXISTS payments (id INTEGER PRIMARY KEY, enrollment_id INTEGER, amount REAL, status TEXT)',
  'CREATE TABLE IF NOT EXISTS audit_logs (id INTEGER PRIMARY KEY, action TEXT, created_at DATETIME)',
];

/**
 * Abre o SQLite e expõe uma API baseada em Promises (run/get/all/transaction).
 * Transações são enfileiradas porque há uma única conexão compartilhada.
 */
function openDatabase(path) {
  const raw = new sqlite3.Database(path);
  let queue = Promise.resolve();

  const db = {
    run(sql, params = []) {
      return new Promise((resolve, reject) => {
        raw.run(sql, params, function onRun(err) {
          if (err) return reject(err);
          return resolve({ lastID: this.lastID, changes: this.changes });
        });
      });
    },
    get(sql, params = []) {
      return new Promise((resolve, reject) => {
        raw.get(sql, params, (err, row) => (err ? reject(err) : resolve(row)));
      });
    },
    all(sql, params = []) {
      return new Promise((resolve, reject) => {
        raw.all(sql, params, (err, rows) => (err ? reject(err) : resolve(rows)));
      });
    },
    transaction(work) {
      const result = queue.then(async () => {
        await db.run('BEGIN');
        try {
          const value = await work(db);
          await db.run('COMMIT');
          return value;
        } catch (err) {
          await db.run('ROLLBACK');
          throw err;
        }
      });
      queue = result.catch(() => {});
      return result;
    },
    close() {
      return new Promise((resolve, reject) => raw.close((err) => (err ? reject(err) : resolve())));
    },
  };
  return db;
}

async function initDatabase(db) {
  for (const ddl of SCHEMA) {
    await db.run(ddl);
  }
  const { total } = await db.get('SELECT COUNT(*) AS total FROM users');
  if (total > 0) return;

  // Seed de desenvolvimento (senha gravada apenas como hash).
  await db.run('INSERT INTO users (name, email, pass) VALUES (?, ?, ?)', ['Leonan', 'leonan@fullcycle.com.br', hashPassword('123')]);
  await db.run('INSERT INTO courses (title, price, active) VALUES (?, ?, 1), (?, ?, 1)', ['Clean Architecture', 997.0, 'Docker', 497.0]);
  await db.run('INSERT INTO enrollments (user_id, course_id) VALUES (?, ?)', [1, 1]);
  await db.run('INSERT INTO payments (enrollment_id, amount, status) VALUES (?, ?, ?)', [1, 997.0, 'PAID']);
}

module.exports = { openDatabase, initDatabase };
