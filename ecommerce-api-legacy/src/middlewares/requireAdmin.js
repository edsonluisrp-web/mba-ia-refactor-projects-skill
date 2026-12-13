'use strict';

const crypto = require('crypto');
const { ForbiddenError } = require('../utils/errors');

function safeEqual(a, b) {
  const left = Buffer.from(String(a));
  const right = Buffer.from(String(b));
  return left.length === right.length && crypto.timingSafeEqual(left, right);
}

/** Exige header X-Admin-Token igual ao ADMIN_TOKEN configurado (vazio = rota desabilitada). */
module.exports = (adminToken) => (req, res, next) => {
  const provided = req.get('X-Admin-Token') || '';
  if (!adminToken || !safeEqual(provided, adminToken)) return next(new ForbiddenError());
  return next();
};
