'use strict';

const { parseId } = require('../utils/validators');

class UserController {
  constructor(userService) {
    this.userService = userService;
    this.deleteUser = this.deleteUser.bind(this);
  }

  async deleteUser(req, res) {
    await this.userService.deleteUser(parseId(req.params.id));
    res.send('Usuário deletado, junto com suas matrículas e pagamentos.');
  }
}

module.exports = UserController;
