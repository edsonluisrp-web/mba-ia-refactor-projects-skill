'use strict';

const { NotFoundError, PaymentDeclinedError, ValidationError } = require('../utils/errors');
const { PAYMENT_STATUS } = require('../utils/constants');
const { hashPassword } = require('../utils/password');

class CheckoutService {
  constructor({ db, users, courses, enrollments, payments, auditLogs, paymentGateway, recentCheckouts, logger }) {
    Object.assign(this, { db, users, courses, enrollments, payments, auditLogs, paymentGateway, recentCheckouts, logger });
  }

  async checkout({ name, email, password, courseId, card }) {
    const course = await this.courses.findActiveById(courseId);
    if (!course) throw new NotFoundError('Curso não encontrado');

    const existingUser = await this.users.findByEmail(email);
    if (!existingUser && !password) {
      throw new ValidationError('Senha obrigatória para novo usuário');
    }

    const status = await this.paymentGateway.charge({ card, amount: course.price });
    if (status !== PAYMENT_STATUS.PAID) throw new PaymentDeclinedError();

    const { userId, enrollmentId } = await this.db.transaction(async (tx) => {
      const id = existingUser
        ? existingUser.id
        : await this.users.create({ name, email, passwordHash: hashPassword(password) }, tx);
      const newEnrollmentId = await this.enrollments.create({ userId: id, courseId: course.id }, tx);
      await this.payments.create({ enrollmentId: newEnrollmentId, amount: course.price, status }, tx);
      await this.auditLogs.record(`Checkout curso ${course.id} por ${id}`, tx);
      return { userId: id, enrollmentId: newEnrollmentId };
    });

    this.recentCheckouts.set(userId, course.title);
    this.logger.info(`Checkout concluído: matrícula ${enrollmentId}`);
    return { enrollmentId };
  }
}

module.exports = CheckoutService;
