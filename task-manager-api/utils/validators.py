"""Validação única de payloads: formato e tipos (regras de permissão ficam nos services)."""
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


# ---- tipos genéricos -----------------------------------------------------
def _required_text(value, message):
    if not value:
        raise ValidationError(message)
    if not isinstance(value, str):
        raise ValidationError(f"{message.split(' ')[0]} deve ser texto")
    return value


def _optional_text(value, field):
    if value is not None and not isinstance(value, str):
        raise ValidationError(f"Campo '{field}' deve ser texto")
    return value


def _optional_id(value, field):
    """Aceita inteiro positivo (ou string numérica, por compatibilidade) ou null."""
    if value is None:
        return None
    if isinstance(value, str) and value.isdigit():
        value = int(value)
    if isinstance(value, bool) or not isinstance(value, int) or value < 1:
        raise ValidationError(f"Campo '{field}' deve ser um id inteiro positivo")
    return value


def _bool(value, field):
    if not isinstance(value, bool):
        raise ValidationError(f"Campo '{field}' deve ser true ou false")
    return value


# ---- tasks ---------------------------------------------------------------
def _title(value):
    value = _required_text(value, "Título é obrigatório")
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
    message = f"Prioridade deve ser entre {MIN_PRIORITY} e {MAX_PRIORITY}"
    if isinstance(value, bool):
        raise ValidationError(message)
    try:
        priority = int(value)
    except (TypeError, ValueError):
        raise ValidationError(message)
    if not MIN_PRIORITY <= priority <= MAX_PRIORITY:
        raise ValidationError(message)
    return priority


def parse_date(value):
    if not value:
        return None
    try:
        return datetime.strptime(value, DATE_FORMAT)
    except (TypeError, ValueError):
        raise ValidationError("Formato de data inválido. Use YYYY-MM-DD")


def _tags(value):
    if value is None or isinstance(value, str):
        return value
    if isinstance(value, list) and all(isinstance(tag, (str, int, float)) and not isinstance(tag, bool) for tag in value):
        return ",".join(str(tag) for tag in value)
    raise ValidationError("Tags devem ser uma lista de textos ou um texto separado por vírgulas")


def validate_task_create(data):
    data = require_json_object(data)
    return {
        "title": _title(data.get("title")),
        "description": _optional_text(data.get("description", ""), "description"),
        "status": _status(data.get("status", STATUS_PENDING)),
        "priority": _priority(data.get("priority", DEFAULT_PRIORITY)),
        "user_id": _optional_id(data.get("user_id"), "user_id"),
        "category_id": _optional_id(data.get("category_id"), "category_id"),
        "due_date": parse_date(data.get("due_date")),
        "tags": _tags(data.get("tags")) if data.get("tags") else None,
    }


def validate_task_update(data):
    data = require_json_object(data)
    fields = {}
    if "title" in data:
        fields["title"] = _title(data["title"])
    if "description" in data:
        fields["description"] = _optional_text(data["description"], "description")
    if "status" in data:
        fields["status"] = _status(data["status"])
    if "priority" in data:
        fields["priority"] = _priority(data["priority"])
    for key in ("user_id", "category_id"):
        if key in data:
            fields[key] = _optional_id(data[key], key)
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


def _password(value, message=f"Senha deve ter no mínimo {MIN_PASSWORD_LENGTH} caracteres"):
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
        "name": _required_text(data["name"], "Nome é obrigatório"),
        "email": _email(data["email"]),
        "password": _password(data["password"]),
        "role": _role(data.get("role", ROLE_USER)),
    }


def validate_user_update(data):
    data = require_json_object(data)
    fields = {}
    if "name" in data:
        fields["name"] = _required_text(data["name"], "Nome é obrigatório")
    if "email" in data:
        fields["email"] = _email(data["email"])
    if "password" in data:
        fields["password"] = _password(data["password"], "Senha muito curta")
    if "role" in data:
        fields["role"] = _role(data["role"])
    if "active" in data:
        fields["active"] = _bool(data["active"], "active")
    return fields


def validate_login(data):
    data = require_json_object(data)
    email, password = data.get("email"), data.get("password")
    if not email or not password or not isinstance(email, str) or not isinstance(password, str):
        raise ValidationError("Email e senha são obrigatórios")
    return email, password


# ---- categories ----------------------------------------------------------
def _color(value):
    if not isinstance(value, str) or not COLOR_PATTERN.match(value):
        raise ValidationError("Cor inválida. Use o formato #RRGGBB")
    return value


def validate_category_create(data):
    data = require_json_object(data)
    return {
        "name": _required_text(data.get("name"), "Nome é obrigatório"),
        "description": _optional_text(data.get("description", ""), "description"),
        "color": _color(data.get("color", DEFAULT_COLOR)),
    }


def validate_category_update(data):
    data = require_json_object(data)
    fields = {}
    if "name" in data:
        fields["name"] = _required_text(data["name"], "Nome é obrigatório")
    if "description" in data:
        fields["description"] = _optional_text(data["description"], "description")
    if "color" in data:
        fields["color"] = _color(data["color"])
    return fields
