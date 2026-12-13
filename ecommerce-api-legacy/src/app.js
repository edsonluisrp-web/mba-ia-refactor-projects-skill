'use strict';

const express = require('express');

const UserModel = require('./models/userModel');
const CourseModel = require('./models/courseModel');
const EnrollmentModel = require('./models/enrollmentModel');
const PaymentModel = require('./models/paymentModel');
const AuditLogModel = require('./models/auditLogModel');
const PaymentGateway = require('./services/paymentGateway');
const CheckoutService = require('./services/checkoutService');
const ReportService = require('./services/reportService');
const UserService = require('./services/userService');
const CheckoutController = require('./controllers/checkoutController');
const ReportController = require('./controllers/reportController');
const UserController = require('./controllers/userController');
const createRoutes = require('./routes');
const requireAdmin = require('./middlewares/requireAdmin');
const errorHandler = require('./middlewares/errorHandler');

/** Composition root: recebe infraestrutura pronta e monta models → services → controllers → rotas. */
function createApp({ db, config, logger }) {
  const users = new UserModel(db);
  const courses = new CourseModel(db);
  const enrollments = new EnrollmentModel(db);
  const payments = new PaymentModel(db);
  const auditLogs = new AuditLogModel(db);

  const checkoutService = new CheckoutService({
    db,
    users,
    courses,
    enrollments,
    payments,
    auditLogs,
    paymentGateway: new PaymentGateway({ apiKey: config.paymentGatewayKey, logger }),
    recentCheckouts: new Map(),
    logger,
  });
  const reportService = new ReportService({ courses });
  const userService = new UserService({ db, users, enrollments, payments, logger });

  const app = express();
  app.use(express.json());
  app.use('/api', createRoutes({
    checkoutController: new CheckoutController(checkoutService),
    reportController: new ReportController(reportService),
    userController: new UserController(userService),
    requireAdmin: requireAdmin(config.adminToken),
  }));
  app.use(errorHandler(logger));
  return app;
}

module.exports = { createApp };
