"""Views/Routes: apenas mapeiam URL + método → controller. Sem lógica."""
from flask import Blueprint

from src.middlewares.auth import require_admin


def create_blueprint(produtos, usuarios, pedidos, relatorios, system):
    bp = Blueprint("api", __name__)
    route = bp.add_url_rule

    route("/", "index", system.index, methods=["GET"])
    route("/health", "health_check", system.health, methods=["GET"])

    route("/produtos", "listar_produtos", produtos.listar, methods=["GET"])
    route("/produtos/busca", "buscar_produtos", produtos.buscar, methods=["GET"])
    route("/produtos/<int:id>", "buscar_produto", produtos.buscar_por_id, methods=["GET"])
    route("/produtos", "criar_produto", produtos.criar, methods=["POST"])
    route("/produtos/<int:id>", "atualizar_produto", produtos.atualizar, methods=["PUT"])
    route("/produtos/<int:id>", "deletar_produto", produtos.deletar, methods=["DELETE"])

    route("/usuarios", "listar_usuarios", usuarios.listar, methods=["GET"])
    route("/usuarios/<int:id>", "buscar_usuario", usuarios.buscar_por_id, methods=["GET"])
    route("/usuarios", "criar_usuario", usuarios.criar, methods=["POST"])
    route("/login", "login", usuarios.login, methods=["POST"])

    route("/pedidos", "criar_pedido", pedidos.criar, methods=["POST"])
    route("/pedidos", "listar_todos_pedidos", pedidos.listar_todos, methods=["GET"])
    route("/pedidos/usuario/<int:usuario_id>", "listar_pedidos_usuario", pedidos.listar_por_usuario, methods=["GET"])
    route("/pedidos/<int:pedido_id>/status", "atualizar_status_pedido", pedidos.atualizar_status, methods=["PUT"])

    route("/relatorios/vendas", "relatorio_vendas", relatorios.vendas, methods=["GET"])

    route("/admin/reset-db", "reset_database", require_admin(system.reset_db), methods=["POST"])
    route("/admin/query", "executar_query", require_admin(system.query), methods=["POST"])

    return bp
