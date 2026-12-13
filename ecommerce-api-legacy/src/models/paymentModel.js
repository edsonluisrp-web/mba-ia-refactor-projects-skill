'use strict';

class PaymentModel {
  constructor(db) {
    this.db = db;
  }

  async create({ enrollmentId, amount, status }, conn = this.db) {
    const { lastID } = await conn.run(
      'INSERT INTO payments (enrollment_id, amount, status) VALUES (?, ?, ?)',
      [enrollmentId, amount, status],
    );
    return lastID;
  }

  deleteByUserId(userId, conn = this.db) {
    return conn.run(
      'DELETE FROM payments WHERE enrollment_id IN (SELECT id FROM enrollments WHERE user_id = ?)',
      [userId],
    );
  }
}

module.exports = PaymentModel;
