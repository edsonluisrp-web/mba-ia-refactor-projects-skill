import logging

from sqlalchemy import func

from database import db
from models.task import Task
from models.user import User
from services.access_policy import ensure_admin, ensure_self_or_admin
from utils.constants import PRIVILEGED_USER_FIELDS, ROLE_USER
from utils.errors import ConflictError, NotFoundError

logger = logging.getLogger(__name__)


class UserService:
    def list_with_task_count(self):
        users = db.session.execute(db.select(User)).scalars().all()
        counts = dict(db.session.execute(
            db.select(Task.user_id, func.count(Task.id)).group_by(Task.user_id)
        ).all())
        return [(user, counts.get(user.id, 0)) for user in users]

    def get(self, user_id):
        user = db.session.get(User, user_id)
        if user is None:
            raise NotFoundError('Usuário não encontrado')
        return user

    def get_for(self, actor, user_id):
        ensure_self_or_admin(actor, user_id)
        return self.get(user_id)

    def tasks_of(self, user_id):
        self.get(user_id)
        return db.session.execute(db.select(Task).where(Task.user_id == user_id)).scalars().all()

    def create(self, fields, actor=None):
        # Cadastro anônimo só cria usuário comum; outro papel exige um admin autenticado.
        if fields['role'] != ROLE_USER:
            ensure_admin(actor, 'Apenas administradores podem definir o papel do usuário')
        self._ensure_email_available(fields['email'])
        user = User(name=fields['name'], email=fields['email'], role=fields['role'])
        user.set_password(fields['password'])
        db.session.add(user)
        db.session.commit()
        logger.info("Usuário criado: %s", user.id)
        return user

    def update(self, user_id, fields, actor):
        ensure_self_or_admin(actor, user_id)
        if any(field in fields for field in PRIVILEGED_USER_FIELDS):
            ensure_admin(actor, 'Apenas administradores podem alterar papel ou status do usuário')
        user = self.get(user_id)
        if 'email' in fields:
            self._ensure_email_available(fields['email'], ignore_id=user_id)
        password = fields.pop('password', None)
        for key, value in fields.items():  # fields já é uma allowlist (validate_user_update)
            setattr(user, key, value)
        if password is not None:
            user.set_password(password)
        db.session.commit()
        return user

    def delete(self, user_id):
        user = self.get(user_id)
        db.session.delete(user)  # cascade remove as tasks do usuário na mesma transação
        db.session.commit()
        logger.info("Usuário deletado: %s", user_id)

    def _ensure_email_available(self, email, ignore_id=None):
        existing = db.session.execute(db.select(User).where(User.email == email)).scalar_one_or_none()
        if existing is not None and existing.id != ignore_id:
            raise ConflictError('Email já cadastrado')
