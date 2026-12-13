'use strict';

const { NotFoundError } = require('../utils/errors');

class UserService {
  constructor({ db, users, enrollments, payments, logger }) {
    Object.assign(this, { db, users, enrollments, payments, logger });
  }

  /** Remove o usuário com suas matrículas e pagamentos, atomicamente. */
  async deleteUser(userId) {
    await this.db.transaction(async (tx) => {
      const user = await this.users.findById(userId, tx);
      if (!user) throw new NotFoundError('Usuário não encontrado');
      await this.payments.deleteByUserId(userId, tx);
      await this.enrollments.deleteByUserId(userId, tx);
      await this.users.deleteById(userId, tx);
    });
    this.logger.info(`Usuário ${userId} removido com matrículas e pagamentos`);
  }
}

module.exports = UserService;
