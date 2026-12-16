import hashlib
import hmac
import re

from werkzeug.security import check_password_hash, generate_password_hash

from database import db
from utils.constants import ROLE_ADMIN, ROLE_USER
from utils.time import utcnow

_LEGACY_MD5 = re.compile(r"^[0-9a-f]{32}$")


class User(db.Model):
    __tablename__ = 'users'

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(150), unique=True, nullable=False)
    password = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String(50), default=ROLE_USER)
    active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=utcnow)

    tasks = db.relationship('Task', back_populates='user', cascade='all, delete-orphan')

    def to_dict(self):
        # O hash da senha nunca é serializado.
        return {
            'id': self.id,
            'name': self.name,
            'email': self.email,
            'role': self.role,
            'active': self.active,
            'created_at': str(self.created_at),
        }

    def set_password(self, raw_password):
        self.password = generate_password_hash(raw_password)

    def check_password(self, raw_password):
        return check_password_hash(self.password, raw_password)

    def has_legacy_hash(self):
        return bool(_LEGACY_MD5.match(self.password or ""))

    def check_legacy_password(self, raw_password):
        """Compatibilidade com hashes MD5 antigos; usado apenas para migrar no login."""
        legacy = hashlib.md5(raw_password.encode()).hexdigest()  # noqa: S324 — só leitura de legado
        return hmac.compare_digest(legacy, self.password)

    def is_admin(self):
        return self.role == ROLE_ADMIN
