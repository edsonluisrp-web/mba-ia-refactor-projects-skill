'use strict';

const { validateCheckout } = require('../utils/validators');

class CheckoutController {
  constructor(checkoutService) {
    this.checkoutService = checkoutService;
    this.checkout = this.checkout.bind(this);
  }

  async checkout(req, res) {
    const input = validateCheckout(req.body);
    const { enrollmentId } = await this.checkoutService.checkout(input);
    res.status(200).json({ msg: 'Sucesso', enrollment_id: enrollmentId });
  }
}

module.exports = CheckoutController;
