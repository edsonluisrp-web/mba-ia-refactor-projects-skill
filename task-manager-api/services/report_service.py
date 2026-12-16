from datetime import timedelta

from sqlalchemy import case, func

from database import db
from models.category import Category
from models.task import Task
from models.user import User
from utils.constants import (
    CLOSED_STATUSES,
    HIGH_PRIORITY_THRESHOLD,
    PRIORITY_LABELS,
    RECENT_ACTIVITY_DAYS,
    STATUS_DONE,
    VALID_STATUSES,
)
from services.access_policy import ensure_self_or_admin
from utils.errors import NotFoundError
from utils.time import utcnow


def completion_rate(done, total):
    return round((done / total) * 100, 2) if total > 0 else 0


def _overdue_filter(now):
    return db.and_(Task.due_date.is_not(None), Task.due_date < now, Task.status.not_in(CLOSED_STATUSES))


class ReportService:
    def _count(self, stmt):
        return db.session.execute(stmt).scalar_one()

    def status_counts(self, *filters):
        rows = db.session.execute(
            db.select(Task.status, func.count(Task.id)).where(*filters).group_by(Task.status)
        ).all()
        counts = dict(rows)
        return {status: counts.get(status, 0) for status in VALID_STATUSES}

    def overdue_tasks(self, now):
        return db.session.execute(db.select(Task).where(_overdue_filter(now))).scalars().all()

    def task_stats(self):
        now = utcnow()
        by_status = self.status_counts()
        total = self._count(db.select(func.count(Task.id)))
        overdue = self._count(db.select(func.count(Task.id)).where(_overdue_filter(now)))
        return {
            'total': total,
            **by_status,
            'overdue': overdue,
            'completion_rate': completion_rate(by_status[STATUS_DONE], total),
        }

    def summary(self):
        now = utcnow()
        since = now - timedelta(days=RECENT_ACTIVITY_DAYS)

        by_priority = dict(db.session.execute(
            db.select(Task.priority, func.count(Task.id)).group_by(Task.priority)
        ).all())
        overdue = self.overdue_tasks(now)

        productivity = db.session.execute(
            db.select(
                User.id,
                User.name,
                func.count(Task.id),
                func.coalesce(func.sum(case((Task.status == STATUS_DONE, 1), else_=0)), 0),
            ).outerjoin(Task, Task.user_id == User.id).group_by(User.id, User.name).order_by(User.id)
        ).all()

        return {
            'generated_at': str(now),
            'overview': {
                'total_tasks': self._count(db.select(func.count(Task.id))),
                'total_users': self._count(db.select(func.count(User.id))),
                'total_categories': self._count(db.select(func.count(Category.id))),
            },
            'tasks_by_status': self.status_counts(),
            'tasks_by_priority': {label: by_priority.get(p, 0) for p, label in PRIORITY_LABELS.items()},
            'overdue': {
                'count': len(overdue),
                'tasks': [
                    {
                        'id': t.id,
                        'title': t.title,
                        'due_date': str(t.due_date),
                        'days_overdue': (now - t.due_date).days,
                    }
                    for t in overdue
                ],
            },
            'recent_activity': {
                'tasks_created_last_7_days': self._count(
                    db.select(func.count(Task.id)).where(Task.created_at >= since)
                ),
                'tasks_completed_last_7_days': self._count(
                    db.select(func.count(Task.id)).where(Task.status == STATUS_DONE, Task.updated_at >= since)
                ),
            },
            'user_productivity': [
                {
                    'user_id': user_id,
                    'user_name': name,
                    'total_tasks': total,
                    'completed_tasks': done,
                    'completion_rate': completion_rate(done, total),
                }
                for user_id, name, total, done in productivity
            ],
        }

    def user_report(self, user_id, actor):
        ensure_self_or_admin(actor, user_id)
        user = db.session.get(User, user_id)
        if user is None:
            raise NotFoundError('Usuário não encontrado')
        of_user = Task.user_id == user_id
        count_tasks = db.select(func.count(Task.id)).where(of_user)
        counts = self.status_counts(of_user)
        total = self._count(count_tasks)
        return {
            'user': {'id': user.id, 'name': user.name, 'email': user.email},
            'statistics': {
                'total_tasks': total,
                **counts,
                'overdue': self._count(count_tasks.where(_overdue_filter(utcnow()))),
                'high_priority': self._count(count_tasks.where(Task.priority <= HIGH_PRIORITY_THRESHOLD)),
                'completion_rate': completion_rate(counts[STATUS_DONE], total),
            },
        }
