from flask import Blueprint

from middlewares.auth import require_auth


def create_report_blueprint(controller):
    # Acesso: index e health são públicos; relatórios exigem login (o relatório de um usuário
    # só pode ser visto por ele mesmo ou por admin — checado no service).
    bp = Blueprint('reports', __name__)
    bp.add_url_rule('/', 'index', controller.index, methods=['GET'])
    bp.add_url_rule('/health', 'health', controller.health, methods=['GET'])
    bp.add_url_rule('/reports/summary', 'summary_report', require_auth(controller.summary), methods=['GET'])
    bp.add_url_rule('/reports/user/<int:user_id>', 'user_report', require_auth(controller.user_report), methods=['GET'])
    return bp
