"""Regras de negócio nomeadas (antes eram magic numbers espalhados)."""

CATEGORIAS_VALIDAS = ("informatica", "moveis", "vestuario", "geral", "eletronicos", "livros")
CATEGORIA_PADRAO = "geral"

NOME_PRODUTO_MIN = 2
NOME_PRODUTO_MAX = 200

STATUS_PEDIDO = ("pendente", "aprovado", "enviado", "entregue", "cancelado")
STATUS_CANCELADO = "cancelado"
STATUS_APROVADO = "aprovado"

TIPO_USUARIO_PADRAO = "cliente"

# (faturamento mínimo exclusivo, taxa de desconto) — avaliadas da maior para a menor
DISCOUNT_TIERS = (
    (10_000, 0.10),
    (5_000, 0.05),
    (1_000, 0.02),
)
