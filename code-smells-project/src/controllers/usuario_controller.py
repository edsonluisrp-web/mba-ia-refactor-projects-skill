from flask import jsonify, request

from src.utils.validators import validate_login, validate_usuario


class UsuarioController:
    def __init__(self, usuario_service):
        self.service = usuario_service

    def listar(self):
        return jsonify({"dados": self.service.listar(), "sucesso": True}), 200

    def buscar_por_id(self, id):
        return jsonify({"dados": self.service.obter(id), "sucesso": True}), 200

    def criar(self):
        dados = validate_usuario(request.get_json(silent=True))
        usuario_id = self.service.criar(dados["nome"], dados["email"], dados["senha"])
        return jsonify({"dados": {"id": usuario_id}, "sucesso": True}), 201

    def login(self):
        email, senha = validate_login(request.get_json(silent=True))
        usuario = self.service.autenticar(email, senha)
        return jsonify({"dados": usuario, "sucesso": True, "mensagem": "Login OK"}), 200
