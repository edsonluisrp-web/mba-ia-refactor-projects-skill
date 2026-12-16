import logging

from sqlalchemy.orm import joinedload

from database import db
from models.category import Category
from models.task import Task
from models.user import User
from utils.errors import NotFoundError

logger = logging.getLogger(__name__)


class TaskService:
    def __init__(self, notifier):
        self.notifier = notifier

    # ---- leitura ---------------------------------------------------------
    def list_with_relations(self):
        stmt = db.select(Task).options(joinedload(Task.user), joinedload(Task.category))
        return db.session.execute(stmt).unique().scalars().all()

    def get(self, task_id):
        task = db.session.get(Task, task_id)
        if task is None:
            raise NotFoundError('Task não encontrada')
        return task

    def search(self, query=None, status=None, priority=None, user_id=None):
        stmt = db.select(Task)
        if query:
            stmt = stmt.where(db.or_(Task.title.like(f'%{query}%'), Task.description.like(f'%{query}%')))
        if status:
            stmt = stmt.where(Task.status == status)
        if priority is not None:
            stmt = stmt.where(Task.priority == priority)
        if user_id is not None:
            stmt = stmt.where(Task.user_id == user_id)
        return db.session.execute(stmt).scalars().all()

    # ---- escrita ---------------------------------------------------------
    def create(self, fields):
        assignee = self._ensure_references(fields)
        task = Task(**fields)
        db.session.add(task)
        db.session.commit()
        logger.info("Task criada: %s", task.id)
        if assignee is not None:
            self.notifier.notify_task_assigned(assignee, task)
        return task

    def update(self, task_id, fields):
        task = self.get(task_id)
        assignee = self._ensure_references(fields)
        for key, value in fields.items():
            setattr(task, key, value)
        db.session.commit()
        logger.info("Task atualizada: %s", task.id)
        if assignee is not None and 'user_id' in fields:
            self.notifier.notify_task_assigned(assignee, task)
        return task

    def delete(self, task_id):
        task = self.get(task_id)
        db.session.delete(task)
        db.session.commit()
        logger.info("Task deletada: %s", task_id)

    def _ensure_references(self, fields):
        assignee = None
        if fields.get('user_id') is not None:
            assignee = db.session.get(User, fields['user_id'])
            if assignee is None:
                raise NotFoundError('Usuário não encontrado')
        if fields.get('category_id') is not None and db.session.get(Category, fields['category_id']) is None:
            raise NotFoundError('Categoria não encontrada')
        return assignee
