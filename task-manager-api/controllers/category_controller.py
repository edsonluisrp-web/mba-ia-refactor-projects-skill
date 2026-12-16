from flask import jsonify, request

from utils.validators import validate_category_create, validate_category_update


class CategoryController:
    def __init__(self, category_service):
        self.categories = category_service

    def list(self):
        result = []
        for category, task_count in self.categories.list_with_task_count():
            data = category.to_dict()
            data['task_count'] = task_count
            result.append(data)
        return jsonify(result), 200

    def create(self):
        category = self.categories.create(validate_category_create(request.get_json(silent=True)))
        return jsonify(category.to_dict()), 201

    def update(self, category_id):
        self.categories.get(category_id)
        category = self.categories.update(category_id, validate_category_update(request.get_json(silent=True)))
        return jsonify(category.to_dict()), 200

    def delete(self, category_id):
        self.categories.delete(category_id)
        return jsonify({'message': 'Categoria deletada'}), 200
