"""Composition root (create_app) e entry point: python app.py"""
import logging

from flask import Flask
from flask_cors import CORS

from config.settings import settings as default_settings
from controllers.category_controller import CategoryController
from controllers.report_controller import ReportController
from controllers.task_controller import TaskController
from controllers.user_controller import UserController
from database import db
from middlewares.error_handler import register_error_handlers
from routes.category_routes import create_category_blueprint
from routes.report_routes import create_report_blueprint
from routes.task_routes import create_task_blueprint
from routes.user_routes import create_user_blueprint
from services.auth_service import AuthService
from services.category_service import CategoryService
from services.notification_service import NotificationService
from services.report_service import ReportService
from services.task_service import TaskService
from services.user_service import UserService

import models  # noqa: F401  (registra os models no metadata antes do create_all)


def create_app(settings=default_settings):
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s [%(name)s] %(message)s")

    app = Flask(__name__)
    app.config.update(
        SQLALCHEMY_DATABASE_URI=settings.SQLALCHEMY_DATABASE_URI,
        SQLALCHEMY_TRACK_MODIFICATIONS=settings.SQLALCHEMY_TRACK_MODIFICATIONS,
        SECRET_KEY=settings.SECRET_KEY,
        DEBUG=settings.DEBUG,
    )
    CORS(app, origins=settings.CORS_ORIGINS)
    db.init_app(app)

    report_service = ReportService()
    task_service = TaskService(notifier=NotificationService(settings))
    auth_service = AuthService(settings.SECRET_KEY, settings.AUTH_TOKEN_MAX_AGE)
    app.extensions['auth_service'] = auth_service  # usado pelos guards de middlewares/auth.py

    app.register_blueprint(create_task_blueprint(TaskController(task_service, report_service)))
    app.register_blueprint(create_user_blueprint(UserController(UserService(), auth_service)))
    app.register_blueprint(create_category_blueprint(CategoryController(CategoryService())))
    app.register_blueprint(create_report_blueprint(ReportController(report_service, settings)))
    register_error_handlers(app)

    with app.app_context():
        db.create_all()
    return app


if __name__ == '__main__':
    create_app().run(host=default_settings.HOST, port=default_settings.PORT, debug=default_settings.DEBUG)
