from flask import Blueprint

from middlewares.auth import optional_auth, require_admin, require_auth


def create_user_blueprint(controller):
    # Acesso: login e cadastro (papel padrão) são anônimos; ver/alterar um usuário exige ser
    # o próprio ou admin (checado no service); listar e excluir usuários exige admin.
    bp = Blueprint('users', __name__)
    bp.add_url_rule('/users', 'get_users', require_admin(controller.list), methods=['GET'])
    bp.add_url_rule('/users/<int:user_id>', 'get_user', require_auth(controller.get), methods=['GET'])
    bp.add_url_rule('/users', 'create_user', optional_auth(controller.create), methods=['POST'])
    bp.add_url_rule('/users/<int:user_id>', 'update_user', require_auth(controller.update), methods=['PUT'])
    bp.add_url_rule('/users/<int:user_id>', 'delete_user', require_admin(controller.delete), methods=['DELETE'])
    bp.add_url_rule('/users/<int:user_id>/tasks', 'get_user_tasks', require_auth(controller.tasks), methods=['GET'])
    bp.add_url_rule('/login', 'login', controller.login, methods=['POST'])
    return bp
