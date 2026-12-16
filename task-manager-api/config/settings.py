"""Configuração centralizada — único módulo que lê variáveis de ambiente (.env suportado)."""
import logging
import os
import secrets

from dotenv import load_dotenv

load_dotenv()
logger = logging.getLogger(__name__)


def _env_bool(name, default=False):
    value = os.environ.get(name)
    if value is None:
        return default
    return value.strip().lower() in ("1", "true", "yes", "on")


class Settings:
    APP_VERSION = "1.0"
    SQLALCHEMY_DATABASE_URI = os.environ.get("DATABASE_URL", "sqlite:///tasks.db")
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SECRET_KEY = os.environ.get("SECRET_KEY", "")
    DEBUG = _env_bool("FLASK_DEBUG", False)
    HOST = os.environ.get("HOST", "127.0.0.1")
    PORT = int(os.environ.get("PORT", "5000"))
    CORS_ORIGINS = os.environ.get("CORS_ORIGINS", "*")
    AUTH_TOKEN_MAX_AGE = int(os.environ.get("AUTH_TOKEN_MAX_AGE", "86400"))

    NOTIFICATIONS_ENABLED = _env_bool("NOTIFICATIONS_ENABLED", False)
    SMTP_HOST = os.environ.get("SMTP_HOST", "smtp.gmail.com")
    SMTP_PORT = int(os.environ.get("SMTP_PORT", "587"))
    SMTP_USER = os.environ.get("SMTP_USER", "")
    SMTP_PASSWORD = os.environ.get("SMTP_PASSWORD", "")

    # Senhas dos usuários de exemplo criados por seed.py (vazias = geradas aleatoriamente)
    SEED_ADMIN_PASSWORD = os.environ.get("SEED_ADMIN_PASSWORD", "")
    SEED_USER_PASSWORD = os.environ.get("SEED_USER_PASSWORD", "")
    SEED_MANAGER_PASSWORD = os.environ.get("SEED_MANAGER_PASSWORD", "")

    def __init__(self):
        if not self.SECRET_KEY:
            self.SECRET_KEY = secrets.token_hex(32)
            logger.warning("SECRET_KEY não definida; usando chave efêmera (apenas para desenvolvimento).")


settings = Settings()
