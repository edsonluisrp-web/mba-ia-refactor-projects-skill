from flask import jsonify, request

from src.utils.validators import parse_float_param, validate_produto


class ProdutoController:
    def __init__(self, produto_service):
        self.service = produto_service

    def listar(self):
        return jsonify({"dados": self.service.listar(), "sucesso": True}), 200

    def buscar_por_id(self, id):
        return jsonify({"dados": self.service.obter(id), "sucesso": True}), 200

    def buscar(self):
        resultados = self.service.buscar(
            termo=request.args.get("q", ""),
            categoria=request.args.get("categoria") or None,
            preco_min=parse_float_param(request.args.get("preco_min"), "preco_min"),
            preco_max=parse_float_param(request.args.get("preco_max"), "preco_max"),
        )
        return jsonify({"dados": resultados, "total": len(resultados), "sucesso": True}), 200

    def criar(self):
        dados = validate_produto(request.get_json(silent=True))
        produto_id = self.service.criar(dados)
        return jsonify({"dados": {"id": produto_id}, "sucesso": True, "mensagem": "Produto criado"}), 201

    def atualizar(self, id):
        self.service.obter(id)  # 404 antes de validar, como no contrato original
        dados = validate_produto(request.get_json(silent=True))
        self.service.atualizar(id, dados)
        return jsonify({"sucesso": True, "mensagem": "Produto atualizado"}), 200

    def deletar(self, id):
        self.service.deletar(id)
        return jsonify({"sucesso": True, "mensagem": "Produto deletado"}), 200
