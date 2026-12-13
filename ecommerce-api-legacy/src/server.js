'use strict';

const config = require('./config');
const { openDatabase, initDatabase } = require('./database/connection');
const { createLogger } = require('./utils/logger');
const { createApp } = require('./app');

async function main() {
  const logger = createLogger(config.logLevel);
  const db = openDatabase(config.dbPath);
  await initDatabase(db);

  const app = createApp({ db, config, logger });
  app.listen(config.port, () => {
    logger.info(`LMS API rodando na porta ${config.port}`);
  });
}

main().catch((err) => {
  console.error('Falha ao iniciar a aplicação:', err);
  process.exit(1);
});
