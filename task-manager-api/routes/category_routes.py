from flask import Blueprint

from middlewares.auth import require_auth


def create_category_blueprint(controller):
    # Acesso: listar categorias é público; criar/alterar/excluir exige usuário autenticado.
    bp = Blueprint('categories', __name__)
    bp.add_url_rule('/categories', 'get_categories', controller.list, methods=['GET'])
    bp.add_url_rule('/categories', 'create_category', require_auth(controller.create), methods=['POST'])
    bp.add_url_rule('/categories/<int:category_id>', 'update_category', require_auth(controller.update), methods=['PUT'])
    bp.add_url_rule('/categories/<int:category_id>', 'delete_category', require_auth(controller.delete), methods=['DELETE'])
    return bp
