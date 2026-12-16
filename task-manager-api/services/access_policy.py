"""Regras de autorização sobre recursos de usuário (quem pode o quê), compartilhadas pelos services."""
from utils.errors import ForbiddenError


def ensure_self_or_admin(actor, user_id):
    """O próprio usuário ou um admin. Responde 403 antes de 404 para não revelar se o id existe."""
    if actor.id != user_id and not actor.is_admin():
        raise ForbiddenError('Acesso permitido apenas ao próprio usuário ou a administradores')


def ensure_admin(actor, message='Apenas administradores podem executar esta operação'):
    if actor is None or not actor.is_admin():
        raise ForbiddenError(message)
