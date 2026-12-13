from src.utils.constants import DISCOUNT_TIERS


def calcular_desconto(faturamento):
    for minimo, taxa in DISCOUNT_TIERS:
        if faturamento > minimo:
            return faturamento * taxa
    return 0


class RelatorioService:
    def __init__(self, pedido_model):
        self.pedidos = pedido_model

    def vendas(self):
        stats = self.pedidos.estatisticas()
        faturamento = stats["faturamento"]
        total_pedidos = stats["total_pedidos"]
        desconto = calcular_desconto(faturamento)
        return {
            "total_pedidos": total_pedidos,
            "faturamento_bruto": round(faturamento, 2),
            "desconto_aplicavel": round(desconto, 2),
            "faturamento_liquido": round(faturamento - desconto, 2),
            "pedidos_pendentes": stats["pendentes"],
            "pedidos_aprovados": stats["aprovados"],
            "pedidos_cancelados": stats["cancelados"],
            "ticket_medio": round(faturamento / total_pedidos, 2) if total_pedidos > 0 else 0,
        }
