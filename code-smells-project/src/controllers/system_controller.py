from flask import jsonify, request


class SystemController:
    def __init__(self, system_service, admin_service):
        self.system = system_service
        self.admin = admin_service

    def index(self):
        return jsonify(self.system.info()), 200

    def health(self):
        return jsonify(self.system.health()), 200

    def reset_db(self):
        self.admin.resetar_banco()
        return jsonify({"mensagem": "Banco de dados resetado", "sucesso": True}), 200

    def query(self):
        dados = request.get_json(silent=True) or {}
        resultado = self.admin.consultar(dados.get("sql", ""))
        return jsonify({"dados": resultado, "sucesso": True}), 200
