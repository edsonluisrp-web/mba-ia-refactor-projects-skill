'use strict';

// Encaminha rejeições de handlers async para o error handler central (Express 4).
module.exports = (handler) => (req, res, next) => Promise.resolve(handler(req, res, next)).catch(next);
