'use strict';

const LEVELS = { debug: 10, info: 20, warn: 30, error: 40 };

function createLogger(level = 'info') {
  const threshold = LEVELS[level] || LEVELS.info;
  const write = (lvl, stream) => (...args) => {
    if (LEVELS[lvl] < threshold) return;
    stream(`${new Date().toISOString()} ${lvl.toUpperCase()}`, ...args);
  };
  return {
    debug: write('debug', console.debug),
    info: write('info', console.info),
    warn: write('warn', console.warn),
    error: write('error', console.error),
  };
}

module.exports = { createLogger };
