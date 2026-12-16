"""Guards de autenticação/autorização: Authorization: Bearer <token> → g.current_user.

A verificação do token é delegada ao AuthService (registrado em app.extensions pelo
composition root); regras de "quem pode o quê sobre qual recurso" ficam nos services.
"""
from functools import wraps

from flask import current_app, g, request

from services.access_policy import ensure_admin
from utils.errors import UnauthorizedError


def _authenticate():
    scheme, _, token = request.headers.get('Authorization', '').partition(' ')
    if scheme.lower() != 'bearer' or not token.strip():
        raise UnauthorizedError('Token de autenticação ausente')
    g.current_user = current_app.extensions['auth_service'].user_from_token(token.strip())


def require_auth(view):
    @wraps(view)
    def wrapper(*args, **kwargs):
        _authenticate()
        return view(*args, **kwargs)
    return wrapper


def require_admin(view):
    @wraps(view)
    def wrapper(*args, **kwargs):
        _authenticate()
        ensure_admin(g.current_user)
        return view(*args, **kwargs)
    return wrapper


def optional_auth(view):
    """Rota pública cujo comportamento muda se houver login (ex.: admin cadastrando outro admin)."""
    @wraps(view)
    def wrapper(*args, **kwargs):
        g.current_user = None
        if request.headers.get('Authorization'):
            _authenticate()
        return view(*args, **kwargs)
    return wrapper
