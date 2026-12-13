"""Model de usuários. A senha (hash) nunca sai deste módulo nos dicts públicos."""


def row_to_usuario(row):
    return {
        "id": row["id"],
        "nome": row["nome"],
        "email": row["email"],
        "tipo": row["tipo"],
        "criado_em": row["criado_em"],
    }


class UsuarioModel:
    def __init__(self, get_connection):
        self._conn = get_connection

    def listar(self):
        rows = self._conn().execute("SELECT * FROM usuarios").fetchall()
        return [row_to_usuario(r) for r in rows]

    def buscar_por_id(self, usuario_id):
        row = self._conn().execute("SELECT * FROM usuarios WHERE id = ?", (usuario_id,)).fetchone()
        return row_to_usuario(row) if row else None

    def buscar_credenciais_por_email(self, email):
        """Retorna o registro completo (inclui hash) — uso exclusivo do serviço de autenticação."""
        row = self._conn().execute("SELECT * FROM usuarios WHERE email = ?", (email,)).fetchone()
        return dict(row) if row else None

    def criar(self, nome, email, senha_hash, tipo="cliente"):
        conn = self._conn()
        cursor = conn.execute(
            "INSERT INTO usuarios (nome, email, senha, tipo) VALUES (?, ?, ?, ?)",
            (nome, email, senha_hash, tipo),
        )
        conn.commit()
        return cursor.lastrowid

    def atualizar_senha_hash(self, usuario_id, senha_hash):
        conn = self._conn()
        conn.execute("UPDATE usuarios SET senha = ? WHERE id = ?", (senha_hash, usuario_id))
        conn.commit()

    def contar(self):
        return self._conn().execute("SELECT COUNT(*) FROM usuarios").fetchone()[0]
