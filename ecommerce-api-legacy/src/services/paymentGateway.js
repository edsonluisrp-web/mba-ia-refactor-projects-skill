'use strict';

const { PAYMENT_STATUS, APPROVED_CARD_PREFIX } = require('../utils/constants');

/** Gateway de pagamento simulado. A chave é usada, nunca registrada em log. */
class PaymentGateway {
  constructor({ apiKey, logger }) {
    this.apiKey = apiKey;
    this.logger = logger;
  }

  async charge({ card, amount }) {
    this.logger.info(`Processando pagamento de ${amount} com cartão final ${card.slice(-4)}`);
    return card.startsWith(APPROVED_CARD_PREFIX) ? PAYMENT_STATUS.PAID : PAYMENT_STATUS.DENIED;
  }
}

module.exports = PaymentGateway;
