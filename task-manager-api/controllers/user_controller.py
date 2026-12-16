from flask import g, jsonify, request

from utils.validators import validate_login, validate_user_create, validate_user_update


class UserController:
    def __init__(self, user_service, auth_service):
        self.users = user_service
        self.auth = auth_service

    def list(self):
        result = []
        for user, task_count in self.users.list_with_task_count():
            data = user.to_dict()
            data['task_count'] = task_count
            result.append(data)
        return jsonify(result), 200

    def get(self, user_id):
        user = self.users.get_for(g.current_user, user_id)
        data = user.to_dict()
        data['tasks'] = [t.to_dict() for t in self.users.tasks_of(user_id)]
        return jsonify(data), 200

    def create(self):
        user = self.users.create(validate_user_create(request.get_json(silent=True)), actor=g.current_user)
        return jsonify(user.to_dict()), 201

    def update(self, user_id):
        fields = validate_user_update(request.get_json(silent=True))
        user = self.users.update(user_id, fields, actor=g.current_user)
        return jsonify(user.to_dict()), 200

    def delete(self, user_id):
        self.users.delete(user_id)
        return jsonify({'message': 'Usuário deletado com sucesso'}), 200

    def tasks(self, user_id):
        result = []
        for task in self.users.tasks_of(user_id):
            full = task.to_dict(include_overdue=True)
            result.append({key: full[key] for key in (
                'id', 'title', 'description', 'status', 'priority', 'created_at', 'due_date', 'overdue',
            )})
        return jsonify(result), 200

    def login(self):
        email, password = validate_login(request.get_json(silent=True))
        user, token = self.auth.login(email, password)
        return jsonify({'message': 'Login realizado com sucesso', 'user': user.to_dict(), 'token': token}), 200
