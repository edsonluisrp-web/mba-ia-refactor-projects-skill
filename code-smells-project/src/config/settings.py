"""Configuração centralizada — único módulo que lê variáveis de ambiente."""
import logging
import os
import secrets

logger = logging.getLogger(__name__)


def _env_bool(name, default=False):
    value = os.environ.get(name)
    if value is None:
        return default
    return value.strip().lower() in ("1", "true", "yes", "on")


class Settings:
    APP_VERSION = "1.0.0"
    ENV = os.environ.get("APP_ENV", "development")
    DEBUG = _env_bool("FLASK_DEBUG", False)
    HOST = os.environ.get("HOST", "127.0.0.1")
    PORT = int(os.environ.get("PORT", "5000"))
    DATABASE_PATH = os.environ.get("DATABASE_PATH", "loja.db")
    CORS_ORIGINS = os.environ.get("CORS_ORIGINS", "*")
    # Sem ADMIN_TOKEN definido, os endpoints /admin/* ficam desabilitados (403).
    ADMIN_TOKEN = os.environ.get("ADMIN_TOKEN", "")
    SECRET_KEY = os.environ.get("SECRET_KEY") or ""

    def __init__(self):
        if not self.SECRET_KEY:
            # Chave efêmera para desenvolvimento: nunca hardcoded no código.
            self.SECRET_KEY = secrets.token_hex(32)
            logger.warning("SECRET_KEY não definida; usando chave efêmera (apenas para desenvolvimento).")


settings = Settings()
