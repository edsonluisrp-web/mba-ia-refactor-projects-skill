from src.utils.constants import STATUS_APROVADO, STATUS_CANCELADO
from src.utils.errors import BusinessRuleError, NotFoundError


class PedidoService:
    def __init__(self, pedido_model, produto_model, notifier):
        self.pedidos = pedido_model
        self.produtos = produto_model
        self.notifier = notifier

    def criar(self, usuario_id, itens):
        produtos = self.produtos.buscar_por_ids([i["produto_id"] for i in itens])
        total = 0
        itens_com_preco = []
        for item in itens:
            produto = produtos.get(item["produto_id"])
            if produto is None:
                raise BusinessRuleError(f"Produto {item['produto_id']} não encontrado")
            if produto["estoque"] < item["quantidade"]:
                raise BusinessRuleError(f"Estoque insuficiente para {produto['nome']}")
            total += produto["preco"] * item["quantidade"]
            itens_com_preco.append({**item, "preco_unitario": produto["preco"]})

        pedido_id = self.pedidos.criar(usuario_id, itens_com_preco, total)
        self.notifier.pedido_criado(pedido_id, usuario_id)
        return {"pedido_id": pedido_id, "total": total}

    def listar_por_usuario(self, usuario_id):
        return self.pedidos.listar_por_usuario(usuario_id)

    def listar_todos(self):
        return self.pedidos.listar_todos()

    def atualizar_status(self, pedido_id, novo_status):
        status_atual = self.pedidos.buscar_status(pedido_id)
        if status_atual is None:
            raise NotFoundError("Pedido não encontrado")
        cancelando = novo_status == STATUS_CANCELADO and status_atual != STATUS_CANCELADO
        self.pedidos.atualizar_status(pedido_id, novo_status, devolver_estoque=cancelando)
        if novo_status == STATUS_APROVADO:
            self.notifier.pedido_aprovado(pedido_id)
        if cancelando:
            self.notifier.pedido_cancelado(pedido_id)
