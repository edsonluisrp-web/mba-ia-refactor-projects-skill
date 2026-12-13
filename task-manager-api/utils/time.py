from datetime import datetime, timezone


def utcnow():
    """UTC atual sem tzinfo (substitui datetime.utcnow, deprecated no Python 3.12).

    Mantém datetimes "naive" porque as colunas DateTime do SQLite não guardam fuso,
    evitando comparações naive x aware com valores já persistidos.
    """
    return datetime.now(timezone.utc).replace(tzinfo=None)
