'use strict';

// Único módulo que lê variáveis de ambiente. Segredos não têm valor padrão.
const config = Object.freeze({
  port: Number(process.env.PORT) || 3000,
  dbPath: process.env.DB_PATH || ':memory:',
  paymentGatewayKey: process.env.PAYMENT_GATEWAY_KEY || '',
  smtpUser: process.env.SMTP_USER || '',
  // Header X-Admin-Token exigido nas rotas administrativas. Vazio = rotas admin desabilitadas.
  adminToken: process.env.ADMIN_TOKEN || '',
  logLevel: process.env.LOG_LEVEL || 'info',
});

module.exports = config;
