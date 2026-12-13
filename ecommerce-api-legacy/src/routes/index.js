'use strict';

const express = require('express');
const asyncHandler = require('../middlewares/asyncHandler');

/** Views/Routes: só mapeiam URL + método → controller. */
function createRoutes({ checkoutController, reportController, userController, requireAdmin }) {
  const router = express.Router();

  router.post('/checkout', asyncHandler(checkoutController.checkout));
  router.get('/admin/financial-report', requireAdmin, asyncHandler(reportController.financialReport));
  router.delete('/users/:id', requireAdmin, asyncHandler(userController.deleteUser));

  return router;
}

module.exports = createRoutes;
