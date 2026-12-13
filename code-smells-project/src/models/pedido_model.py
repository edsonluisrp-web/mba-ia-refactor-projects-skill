"""Model de pedidos e itens: transações e consultas sem N+1."""
from src.utils.errors import BusinessRuleError


class PedidoModel:
    def __init__(self, get_connection):
        self._conn = get_connection

    # ---- escrita -------------------------------------------------------
    def criar(self, usuario_id, itens, total):
        """Cria pedido + itens e baixa estoque numa única transação.

        `itens`: lista de dicts com produto_id, quantidade, preco_unitario.
        """
        conn = self._conn()
        try:
            cursor = conn.execute(
                "INSERT INTO pedidos (usuario_id, status, total) VALUES (?, 'pendente', ?)",
                (usuario_id, total),
            )
            pedido_id = cursor.lastrowid
            for item in itens:
                conn.execute(
                    "INSERT INTO itens_pedido (pedido_id, produto_id, quantidade, preco_unitario) VALUES (?, ?, ?, ?)",
                    (pedido_id, item["produto_id"], item["quantidade"], item["preco_unitario"]),
                )
                baixa = conn.execute(
                    "UPDATE produtos SET estoque = estoque - ? WHERE id = ? AND estoque >= ?",
                    (item["quantidade"], item["produto_id"], item["quantidade"]),
                )
                if baixa.rowcount == 0:
                    raise BusinessRuleError(f"Estoque insuficiente para o produto {item['produto_id']}")
            conn.commit()
            return pedido_id
        except Exception:
            conn.rollback()
            raise

    def buscar_status(self, pedido_id):
        row = self._conn().execute("SELECT status FROM pedidos WHERE id = ?", (pedido_id,)).fetchone()
        return row["status"] if row else None

    def atualizar_status(self, pedido_id, novo_status, devolver_estoque=False):
        conn = self._conn()
        try:
            conn.execute("UPDATE pedidos SET status = ? WHERE id = ?", (novo_status, pedido_id))
            if devolver_estoque:
                conn.execute(
                    """
                    UPDATE produtos
                    SET estoque = estoque + (
                        SELECT SUM(ip.quantidade) FROM itens_pedido ip
                        WHERE ip.pedido_id = ? AND ip.produto_id = produtos.id
                    )
                    WHERE id IN (SELECT produto_id FROM itens_pedido WHERE pedido_id = ?)
                    """,
                    (pedido_id, pedido_id),
                )
            conn.commit()
        except Exception:
            conn.rollback()
            raise

    # ---- leitura -------------------------------------------------------
    def listar_por_usuario(self, usuario_id):
        return self._listar("WHERE usuario_id = ?", (usuario_id,))

    def listar_todos(self):
        return self._listar("", ())

    def _listar(self, where, params):
        conn = self._conn()
        pedidos = conn.execute(f"SELECT * FROM pedidos {where} ORDER BY id", params).fetchall()
        if not pedidos:
            return []
        resultado = {
            p["id"]: {
                "id": p["id"],
                "usuario_id": p["usuario_id"],
                "status": p["status"],
                "total": p["total"],
                "criado_em": p["criado_em"],
                "itens": [],
            }
            for p in pedidos
        }
        placeholders = ",".join("?" for _ in resultado)
        itens = conn.execute(
            f"""
            SELECT ip.pedido_id, ip.produto_id, ip.quantidade, ip.preco_unitario,
                   COALESCE(pr.nome, 'Desconhecido') AS produto_nome
            FROM itens_pedido ip
            LEFT JOIN produtos pr ON pr.id = ip.produto_id
            WHERE ip.pedido_id IN ({placeholders})
            ORDER BY ip.id
            """,
            tuple(resultado.keys()),
        ).fetchall()
        for item in itens:
            resultado[item["pedido_id"]]["itens"].append({
                "produto_id": item["produto_id"],
                "produto_nome": item["produto_nome"],
                "quantidade": item["quantidade"],
                "preco_unitario": item["preco_unitario"],
            })
        return list(resultado.values())

    def estatisticas(self):
        row = self._conn().execute(
            """
            SELECT COUNT(*) AS total_pedidos,
                   COALESCE(SUM(total), 0) AS faturamento,
                   SUM(CASE WHEN status = 'pendente' THEN 1 ELSE 0 END) AS pendentes,
                   SUM(CASE WHEN status = 'aprovado' THEN 1 ELSE 0 END) AS aprovados,
                   SUM(CASE WHEN status = 'cancelado' THEN 1 ELSE 0 END) AS cancelados
            FROM pedidos
            """
        ).fetchone()
        return {
            "total_pedidos": row["total_pedidos"],
            "faturamento": row["faturamento"],
            "pendentes": row["pendentes"] or 0,
            "aprovados": row["aprovados"] or 0,
            "cancelados": row["cancelados"] or 0,
        }

    def contar(self):
        return self._conn().execute("SELECT COUNT(*) FROM pedidos").fetchone()[0]
