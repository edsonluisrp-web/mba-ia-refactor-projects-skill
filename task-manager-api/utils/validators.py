"""Validação única de payloads (substitui blocos duplicados nas rotas e o antigo helpers.py)."""
import re
from datetime import datetime

from utils.constants import (
    DATE_FORMAT,
    DEFAULT_COLOR,
    DEFAULT_PRIORITY,
    MAX_PRIORITY,
    MAX_TITLE_LENGTH,
    MIN_PASSWORD_LENGTH,
    MIN_PRIORITY,
    MIN_TITLE_LENGTH,
    ROLE_USER,
    STATUS_PENDING,
    VALID_ROLES,
    VALID_STATUSES,
)
from utils.errors import ValidationError

EMAIL_PATTERN = re.compile(r"^[a-zA-Z0-9+_.-]+@[a-zA-Z0-9.-]+$")
COLOR_PATTERN = re.compile(r"^#[0-9a-fA-F]{6}$")


def require_json_object(data):
    if not isinstance(data, dict) or not data:
        raise ValidationError("Dados inválidos")
    return data


# ---- tasks ---------------------------------------------------------------
def _title(value):
    if not value:
        raise ValidationError("Título é obrigatório")
    if not isinstance(value, str):
        raise ValidationError("Título deve ser texto")
    if len(value) < MIN_TITLE_LENGTH:
        raise ValidationError("Título muito curto")
    if len(value) > MAX_TITLE_LENGTH:
        raise ValidationError("Título muito longo")
    return value


def _status(value):
    if value not in VALID_STATUSES:
        raise ValidationError("Status inválido")
    return value


def _priority(value):
    try:
        priority = int(value)
    except (TypeError, ValueError):
        raise ValidationError("Prioridade deve ser entre 1 e 5")
    if isinstance(value, bool) or not MIN_PRIORITY <= priority <= MAX_PRIORITY:
        raise ValidationError("Prioridade deve ser entre 1 e 5")
    return priority


def parse_date(value):
    if not value:
        return None
    try:
        return datetime.strptime(value, DATE_FORMAT)
    except (TypeError, ValueError):
        raise ValidationError("Formato de data inválido. Use YYYY-MM-DD")


def _tags(value):
    if isinstance(value, list):
        return ",".join(str(tag) for tag in value)
    return value


def validate_task_create(data):
    data = require_json_object(data)
    return {
        "title": _title(data.get("title")),
        "description": data.get("description", ""),
        "status": _status(data.get("status", STATUS_PENDING)),
        "priority": _priority(data.get("priority", DEFAULT_PRIORITY)),
        "user_id": data.get("user_id"),
        "category_id": data.get("category_id"),
        "due_date": parse_date(data.get("due_date")),
        "tags": _tags(data.get("tags")) if data.get("tags") else None,
    }


def validate_task_update(data):
    data = require_json_object(data)
    fields = {}
    if "title" in data:
        fields["title"] = _title(data["title"])
    if "description" in data:
        fields["description"] = data["description"]
    if "status" in data:
        fields["status"] = _status(data["status"])
    if "priority" in data:
        fields["priority"] = _priority(data["priority"])
    for key in ("user_id", "category_id"):
        if key in data:
            fields[key] = data[key]
    if "due_date" in data:
        fields["due_date"] = parse_date(data["due_date"])
    if "tags" in data:
        fields["tags"] = _tags(data["tags"])
    return fields


def parse_int_arg(value, name):
    if value in (None, ""):
        return None
    try:
        return int(value)
    except ValueError:
        raise ValidationError(f"Parâmetro '{name}' deve ser inteiro")


# ---- users ---------------------------------------------------------------
def _email(value):
    if not isinstance(value, str) or not EMAIL_PATTERN.match(value):
        raise ValidationError("Email inválido")
    return value


def _password(value, message="Senha deve ter no mínimo 4 caracteres"):
    if not isinstance(value, str) or len(value) < MIN_PASSWORD_LENGTH:
        raise ValidationError(message)
    return value


def _role(value):
    if value not in VALID_ROLES:
        raise ValidationError("Role inválido")
    return value


def validate_user_create(data):
    data = require_json_object(data)
    for key, message in (("name", "Nome é obrigatório"), ("email", "Email é obrigatório"), ("password", "Senha é obrigatória")):
        if not data.get(key):
            raise ValidationError(message)
    return {
        "name": data["name"],
        "email": _email(data["email"]),
        "password": _password(data["password"]),
        "role": _role(data.get("role", ROLE_USER)),
    }


def validate_user_update(data):
    data = require_json_object(data)
    fields = {}
    if "name" in data:
        fields["name"] = data["name"]
    if "email" in data:
        fields["email"] = _email(data["email"])
    if "password" in data:
        fields["password"] = _password(data["password"], "Senha muito curta")
    if "role" in data:
        fields["role"] = _role(data["role"])
    if "active" in data:
        fields["active"] = bool(data["active"])
    return fields


def validate_login(data):
    data = require_json_object(data)
    email, password = data.get("email"), data.get("password")
    if not email or not password:
        raise ValidationError("Email e senha são obrigatórios")
    return email, password


# ---- categories ----------------------------------------------------------
def _color(value):
    if not isinstance(value, str) or not COLOR_PATTERN.match(value):
        raise ValidationError("Cor inválida. Use o formato #RRGGBB")
    return value


def validate_category_create(data):
    data = require_json_object(data)
    if not data.get("name"):
        raise ValidationError("Nome é obrigatório")
    return {
        "name": data["name"],
        "description": data.get("description", ""),
        "color": _color(data.get("color", DEFAULT_COLOR)),
    }


def validate_category_update(data):
    data = require_json_object(data)
    fields = {}
    if "name" in data:
        fields["name"] = data["name"]
    if "description" in data:
        fields["description"] = data["description"]
    if "color" in data:
        fields["color"] = _color(data["color"])
    return fields
