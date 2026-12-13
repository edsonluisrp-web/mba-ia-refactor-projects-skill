"""Model de produtos: acesso a dados com SQL parametrizado."""


def row_to_produto(row):
    return {
        "id": row["id"],
        "nome": row["nome"],
        "descricao": row["descricao"],
        "preco": row["preco"],
        "estoque": row["estoque"],
        "categoria": row["categoria"],
        "ativo": row["ativo"],
        "criado_em": row["criado_em"],
    }


class ProdutoModel:
    def __init__(self, get_connection):
        self._conn = get_connection

    def listar(self):
        rows = self._conn().execute("SELECT * FROM produtos").fetchall()
        return [row_to_produto(r) for r in rows]

    def buscar_por_id(self, produto_id):
        row = self._conn().execute("SELECT * FROM produtos WHERE id = ?", (produto_id,)).fetchone()
        return row_to_produto(row) if row else None

    def buscar_por_ids(self, produto_ids):
        if not produto_ids:
            return {}
        placeholders = ",".join("?" for _ in produto_ids)
        rows = self._conn().execute(
            f"SELECT * FROM produtos WHERE id IN ({placeholders})", tuple(produto_ids)
        ).fetchall()
        return {r["id"]: row_to_produto(r) for r in rows}

    def buscar(self, termo=None, categoria=None, preco_min=None, preco_max=None):
        clauses, params = ["1=1"], []
        if termo:
            clauses.append("(nome LIKE ? OR descricao LIKE ?)")
            params += [f"%{termo}%", f"%{termo}%"]
        if categoria:
            clauses.append("categoria = ?")
            params.append(categoria)
        if preco_min is not None:
            clauses.append("preco >= ?")
            params.append(preco_min)
        if preco_max is not None:
            clauses.append("preco <= ?")
            params.append(preco_max)
        # Apenas placeholders são interpolados; os valores seguem em `params`.
        sql = "SELECT * FROM produtos WHERE " + " AND ".join(clauses)
        return [row_to_produto(r) for r in self._conn().execute(sql, params).fetchall()]

    def criar(self, nome, descricao, preco, estoque, categoria):
        conn = self._conn()
        cursor = conn.execute(
            "INSERT INTO produtos (nome, descricao, preco, estoque, categoria) VALUES (?, ?, ?, ?, ?)",
            (nome, descricao, preco, estoque, categoria),
        )
        conn.commit()
        return cursor.lastrowid

    def atualizar(self, produto_id, nome, descricao, preco, estoque, categoria):
        conn = self._conn()
        conn.execute(
            "UPDATE produtos SET nome = ?, descricao = ?, preco = ?, estoque = ?, categoria = ? WHERE id = ?",
            (nome, descricao, preco, estoque, categoria, produto_id),
        )
        conn.commit()

    def deletar(self, produto_id):
        conn = self._conn()
        conn.execute("DELETE FROM produtos WHERE id = ?", (produto_id,))
        conn.commit()

    def contar(self):
        return self._conn().execute("SELECT COUNT(*) FROM produtos").fetchone()[0]
