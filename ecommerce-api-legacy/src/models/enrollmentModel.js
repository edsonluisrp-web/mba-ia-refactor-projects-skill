'use strict';

class EnrollmentModel {
  constructor(db) {
    this.db = db;
  }

  async create({ userId, courseId }, conn = this.db) {
    const { lastID } = await conn.run('INSERT INTO enrollments (user_id, course_id) VALUES (?, ?)', [userId, courseId]);
    return lastID;
  }

  deleteByUserId(userId, conn = this.db) {
    return conn.run('DELETE FROM enrollments WHERE user_id = ?', [userId]);
  }
}

module.exports = EnrollmentModel;
