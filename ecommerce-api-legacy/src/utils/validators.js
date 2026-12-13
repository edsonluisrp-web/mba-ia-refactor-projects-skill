'use strict';

const { ValidationError } = require('./errors');

const EMAIL_PATTERN = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
// Gateway simulado: aceita apenas dígitos (validação de tamanho/Luhn fica a cargo do gateway real).
const CARD_PATTERN = /^\d{4,19}$/;

/**
 * Mapeia o payload do checkout (contrato legado: usr, eml, pwd, c_id, card)
 * para nomes internos expressivos e valida os campos.
 */
function validateCheckout(body) {
  const { usr: name, eml: email, pwd: password, c_id: courseId, card } = body || {};
  if (!name || !email || !courseId || !card) throw new ValidationError('Bad Request');
  if (typeof email !== 'string' || !EMAIL_PATTERN.test(email)) throw new ValidationError('Email inválido');
  const normalizedCard = String(card).replace(/\s+/g, '');
  if (!CARD_PATTERN.test(normalizedCard)) throw new ValidationError('Cartão inválido');
  const id = Number(courseId);
  if (!Number.isInteger(id) || id <= 0) throw new ValidationError('Curso inválido');
  return { name: String(name), email, password: password ? String(password) : '', courseId: id, card: normalizedCard };
}

function parseId(value) {
  const id = Number(value);
  if (!Number.isInteger(id) || id <= 0) throw new ValidationError('ID inválido');
  return id;
}

module.exports = { validateCheckout, parseId };
