from flask import jsonify, request

from utils.validators import parse_int_arg, validate_task_create, validate_task_update


class TaskController:
    def __init__(self, task_service, report_service):
        self.tasks = task_service
        self.reports = report_service

    def list(self):
        result = []
        for task in self.tasks.list_with_relations():
            data = task.to_dict(include_overdue=True)
            data['user_name'] = task.user.name if task.user else None
            data['category_name'] = task.category.name if task.category else None
            result.append(data)
        return jsonify(result), 200

    def get(self, task_id):
        return jsonify(self.tasks.get(task_id).to_dict(include_overdue=True)), 200

    def create(self):
        task = self.tasks.create(validate_task_create(request.get_json(silent=True)))
        return jsonify(task.to_dict()), 201

    def update(self, task_id):
        self.tasks.get(task_id)  # 404 antes da validação, como no contrato original
        task = self.tasks.update(task_id, validate_task_update(request.get_json(silent=True)))
        return jsonify(task.to_dict()), 200

    def delete(self, task_id):
        self.tasks.delete(task_id)
        return jsonify({'message': 'Task deletada com sucesso'}), 200

    def search(self):
        tasks = self.tasks.search(
            query=request.args.get('q', ''),
            status=request.args.get('status', ''),
            priority=parse_int_arg(request.args.get('priority'), 'priority'),
            user_id=parse_int_arg(request.args.get('user_id'), 'user_id'),
        )
        return jsonify([t.to_dict() for t in tasks]), 200

    def stats(self):
        return jsonify(self.reports.task_stats()), 200
