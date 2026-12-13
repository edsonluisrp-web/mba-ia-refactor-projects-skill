'use strict';

const { AppError } = require('../utils/errors');

/** Error handler central: erros de domínio viram status + mensagem; o resto vira 500 sem detalhes. */
module.exports = (logger) => (err, req, res, next) => { // eslint-disable-line no-unused-vars
  if (err instanceof AppError) {
    return res.status(err.statusCode).send(err.message);
  }
  if (err.type === 'entity.parse.failed') {
    return res.status(400).send('Bad Request');
  }
  logger.error(`Erro não tratado em ${req.method} ${req.originalUrl}:`, err);
  return res.status(500).send('Erro interno');
};
