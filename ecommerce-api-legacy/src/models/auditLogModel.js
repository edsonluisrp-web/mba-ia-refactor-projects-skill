'use strict';

class AuditLogModel {
  constructor(db) {
    this.db = db;
  }

  record(action, conn = this.db) {
    return conn.run("INSERT INTO audit_logs (action, created_at) VALUES (?, datetime('now'))", [action]);
  }
}

module.exports = AuditLogModel;
