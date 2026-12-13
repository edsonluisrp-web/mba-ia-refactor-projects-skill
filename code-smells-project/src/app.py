"""Composition root: cria a app, instancia dependências e registra rotas/middlewares."""
import logging

from flask import Flask
from flask_cors import CORS

from src.config.settings import settings as default_settings
from src.controllers.pedido_controller import PedidoController
from src.controllers.produto_controller import ProdutoController
from src.controllers.relatorio_controller import RelatorioController
from src.controllers.system_controller import SystemController
from src.controllers.usuario_controller import UsuarioController
from src.database import connection
from src.middlewares.error_handler import register_error_handlers
from src.models.pedido_model import PedidoModel
from src.models.produto_model import ProdutoModel
from src.models.usuario_model import UsuarioModel
from src.services.admin_service import AdminService
from src.services.notification_service import NotificationService
from src.services.pedido_service import PedidoService
from src.services.produto_service import ProdutoService
from src.services.relatorio_service import RelatorioService
from src.services.system_service import SystemService
from src.services.usuario_service import UsuarioService
from src.views.routes import create_blueprint


def create_app(settings=default_settings):
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s [%(name)s] %(message)s")

    app = Flask(__name__)
    app.config.update(
        SECRET_KEY=settings.SECRET_KEY,
        DEBUG=settings.DEBUG,
        DATABASE_PATH=settings.DATABASE_PATH,
        ADMIN_TOKEN=settings.ADMIN_TOKEN,
    )
    CORS(app, origins=settings.CORS_ORIGINS)
    connection.init_app(app)

    get_db = connection.get_db
    produto_model = ProdutoModel(get_db)
    usuario_model = UsuarioModel(get_db)
    pedido_model = PedidoModel(get_db)

    blueprint = create_blueprint(
        produtos=ProdutoController(ProdutoService(produto_model)),
        usuarios=UsuarioController(UsuarioService(usuario_model)),
        pedidos=PedidoController(PedidoService(pedido_model, produto_model, NotificationService())),
        relatorios=RelatorioController(RelatorioService(pedido_model)),
        system=SystemController(
            SystemService(produto_model, usuario_model, pedido_model, settings),
            AdminService(get_db),
        ),
    )
    app.register_blueprint(blueprint)
    register_error_handlers(app)
    return app
