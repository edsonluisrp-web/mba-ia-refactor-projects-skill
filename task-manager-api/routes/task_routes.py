from flask import Blueprint

from middlewares.auth import require_auth


def create_task_blueprint(controller):
    # Acesso: todas as rotas de tasks exigem usuário autenticado.
    bp = Blueprint('tasks', __name__)
    bp.add_url_rule('/tasks', 'get_tasks', require_auth(controller.list), methods=['GET'])
    bp.add_url_rule('/tasks/<int:task_id>', 'get_task', require_auth(controller.get), methods=['GET'])
    bp.add_url_rule('/tasks', 'create_task', require_auth(controller.create), methods=['POST'])
    bp.add_url_rule('/tasks/<int:task_id>', 'update_task', require_auth(controller.update), methods=['PUT'])
    bp.add_url_rule('/tasks/<int:task_id>', 'delete_task', require_auth(controller.delete), methods=['DELETE'])
    bp.add_url_rule('/tasks/search', 'search_tasks', require_auth(controller.search), methods=['GET'])
    bp.add_url_rule('/tasks/stats', 'task_stats', require_auth(controller.stats), methods=['GET'])
    return bp
