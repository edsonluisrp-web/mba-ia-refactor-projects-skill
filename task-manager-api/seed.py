"""Script para popular o banco com dados iniciais: python seed.py

As senhas dos usuários de exemplo vêm de SEED_ADMIN_PASSWORD / SEED_USER_PASSWORD /
SEED_MANAGER_PASSWORD (ver .env.example). Se não estiverem definidas, são geradas
aleatoriamente e exibidas uma única vez ao final do seed.
"""
import secrets
from datetime import timedelta

from app import create_app
from config.settings import settings
from database import db
from models.category import Category
from models.task import Task
from models.user import User
from utils.constants import ROLE_ADMIN, ROLE_MANAGER, ROLE_USER
from utils.time import utcnow

USERS = (
    ('João Silva', 'joao@email.com', ROLE_ADMIN, settings.SEED_ADMIN_PASSWORD),
    ('Maria Santos', 'maria@email.com', ROLE_USER, settings.SEED_USER_PASSWORD),
    ('Pedro Oliveira', 'pedro@email.com', ROLE_MANAGER, settings.SEED_MANAGER_PASSWORD),
)

CATEGORIES = (
    ('Backend', 'Tarefas de backend', '#3498db'),
    ('Frontend', 'Tarefas de frontend', '#2ecc71'),
    ('DevOps', 'Tarefas de infraestrutura', '#e74c3c'),
    ('Bug', 'Correção de bugs', '#e67e22'),
)


def seed_data():
    app = create_app()
    with app.app_context():
        db.session.execute(db.delete(Task))
        db.session.execute(db.delete(User))
        db.session.execute(db.delete(Category))
        db.session.commit()

        users, generated = [], []
        for name, email, role, password in USERS:
            if not password:
                password = secrets.token_urlsafe(12)
                generated.append((email, password))
            user = User(name=name, email=email, role=role)
            user.set_password(password)
            users.append(user)
        categories = [Category(name=n, description=d, color=c) for n, d, c in CATEGORIES]
        db.session.add_all(users + categories)
        db.session.commit()

        admin, member, manager = users
        backend, frontend, devops, bug = categories
        now = utcnow()
        tasks_data = [
            {'title': 'Implementar autenticação JWT', 'description': 'Adicionar autenticação real com JWT', 'status': 'pending', 'priority': 1, 'user_id': admin.id, 'category_id': backend.id, 'due_date': now - timedelta(days=3)},
            {'title': 'Criar tela de login', 'description': 'Tela de login responsiva', 'status': 'in_progress', 'priority': 2, 'user_id': member.id, 'category_id': frontend.id, 'due_date': now + timedelta(days=5)},
            {'title': 'Configurar CI/CD', 'description': 'Pipeline com GitHub Actions', 'status': 'done', 'priority': 2, 'user_id': manager.id, 'category_id': devops.id, 'tags': 'devops,ci,github'},
            {'title': 'Corrigir bug no filtro de busca', 'description': 'Filtro não funciona com caracteres especiais', 'status': 'pending', 'priority': 1, 'user_id': admin.id, 'category_id': bug.id, 'due_date': now - timedelta(days=1)},
            {'title': 'Adicionar paginação na API', 'description': 'Endpoints retornam todos os registros', 'status': 'pending', 'priority': 3, 'user_id': admin.id, 'category_id': backend.id, 'due_date': now + timedelta(days=10)},
            {'title': 'Escrever testes unitários', 'description': 'Cobertura mínima de 80%', 'status': 'pending', 'priority': 2, 'user_id': member.id, 'category_id': backend.id},
            {'title': 'Documentar API com Swagger', 'description': 'Gerar documentação automática', 'status': 'cancelled', 'priority': 4, 'user_id': manager.id, 'category_id': backend.id},
            {'title': 'Refatorar models', 'description': 'Melhorar organização dos models', 'status': 'in_progress', 'priority': 3, 'user_id': member.id, 'category_id': backend.id, 'tags': 'refactor,tech-debt'},
            {'title': 'Configurar monitoramento', 'description': 'Prometheus + Grafana', 'status': 'pending', 'priority': 4, 'user_id': manager.id, 'category_id': devops.id, 'due_date': now + timedelta(days=20)},
            {'title': 'Melhorar validações de input', 'description': 'Usar marshmallow ou pydantic', 'status': 'pending', 'priority': 3, 'user_id': admin.id, 'category_id': backend.id, 'tags': 'improvement,validation'},
        ]
        db.session.add_all(Task(**data) for data in tasks_data)
        db.session.commit()

        count = lambda model: db.session.execute(db.select(db.func.count()).select_from(model)).scalar_one()  # noqa: E731
        # Saída de um script de linha de comando (não é log da aplicação).
        print("Seed concluído com sucesso!")
        print(f"  {count(User)} usuários")
        print(f"  {count(Category)} categorias")
        print(f"  {count(Task)} tasks")
        if generated:
            print("Senhas geradas (defina SEED_*_PASSWORD para fixá-las; não serão exibidas novamente):")
            for email, password in generated:
                print(f"  {email}: {password}")


if __name__ == '__main__':
    seed_data()
