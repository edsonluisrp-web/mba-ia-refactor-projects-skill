"""Operações administrativas — só acessíveis via middleware require_admin."""
import logging

from src.utils.errors import ValidationError

logger = logging.getLogger(__name__)

_TABELAS_RESET = ("itens_pedido", "pedidos", "produtos", "usuarios")


class AdminService:
    def __init__(self, get_connection):
        self._conn = get_connection

    def resetar_banco(self):
        conn = self._conn()
        try:
            for tabela in _TABELAS_RESET:
                conn.execute(f"DELETE FROM {tabela}")  # nomes fixos, não vêm do usuário
            conn.commit()
        except Exception:
            conn.rollback()
            raise
        logger.warning("Banco de dados resetado via endpoint administrativo")

    def consultar(self, sql):
        """Executa uma única instrução SELECT em modo somente leitura."""
        sql = (sql or "").strip().rstrip(";").strip()
        if not sql:
            raise ValidationError("Query não informada")
        if ";" in sql or not sql.upper().startswith("SELECT"):
            raise ValidationError("Apenas uma única instrução SELECT é permitida")
        conn = self._conn()
        conn.execute("PRAGMA query_only = ON")
        try:
            rows = conn.execute(sql).fetchall()
        except Exception as exc:
            raise ValidationError("Query inválida") from exc
        finally:
            conn.execute("PRAGMA query_only = OFF")
        return [dict(r) for r in rows]
