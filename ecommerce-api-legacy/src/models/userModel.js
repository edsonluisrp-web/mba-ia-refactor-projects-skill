'use strict';

class UserModel {
  constructor(db) {
    this.db = db;
  }

  findById(id, conn = this.db) {
    return conn.get('SELECT id, name, email FROM users WHERE id = ?', [id]);
  }

  findByEmail(email, conn = this.db) {
    return conn.get('SELECT id, name, email FROM users WHERE email = ?', [email]);
  }

  async create({ name, email, passwordHash }, conn = this.db) {
    const { lastID } = await conn.run('INSERT INTO users (name, email, pass) VALUES (?, ?, ?)', [name, email, passwordHash]);
    return lastID;
  }

  async deleteById(id, conn = this.db) {
    const { changes } = await conn.run('DELETE FROM users WHERE id = ?', [id]);
    return changes;
  }
}

module.exports = UserModel;
