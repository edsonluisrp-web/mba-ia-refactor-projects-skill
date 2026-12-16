import logging

from itsdangerous import BadSignature, URLSafeTimedSerializer

from database import db
from models.user import User
from utils.errors import ForbiddenError, UnauthorizedError

logger = logging.getLogger(__name__)


class AuthService:
    def __init__(self, secret_key, token_max_age):
        self._serializer = URLSafeTimedSerializer(secret_key, salt='auth-token')
        self._max_age = token_max_age

    def login(self, email, password):
        user = db.session.execute(db.select(User).where(User.email == email)).scalar_one_or_none()
        if user is None or not self._password_matches(user, password):
            raise UnauthorizedError('Credenciais inválidas')
        if not user.active:
            raise ForbiddenError('Usuário inativo')
        return user, self._serializer.dumps({'user_id': user.id})

    def verify_token(self, token):
        """Valida assinatura e expiração; devolve o user_id contido no token."""
        try:
            payload = self._serializer.loads(token, max_age=self._max_age)  # SignatureExpired é subclasse
        except BadSignature:
            raise UnauthorizedError('Token inválido ou expirado')
        user_id = payload.get('user_id') if isinstance(payload, dict) else None
        if not isinstance(user_id, int):
            raise UnauthorizedError('Token inválido ou expirado')
        return user_id

    def user_from_token(self, token):
        """Usuário autenticado da requisição: token válido + usuário existente e ativo."""
        user = db.session.get(User, self.verify_token(token))
        if user is None or not user.active:
            raise UnauthorizedError('Token inválido ou expirado')
        return user

    def _password_matches(self, user, password):
        if user.has_legacy_hash():
            if not user.check_legacy_password(password):
                return False
            user.set_password(password)  # migra MD5 legado para hash forte
            db.session.commit()
            logger.info("Hash de senha migrado para o usuário %s", user.id)
            return True
        return user.check_password(password)
