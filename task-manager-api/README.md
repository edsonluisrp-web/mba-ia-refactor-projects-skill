# task-manager-api

API de Task Manager em Python/Flask — **refatorada para MVC** pela skill `refactor-arch` (relatório em `../reports/audit-project-3.md`). Como o projeto já separava pastas por camada, o layout foi mantido e as camadas que faltavam foram adicionadas.

## Como rodar

```bash
pip install -r requirements.txt
python seed.py
python app.py
```

A aplicação sobe em `http://127.0.0.1:5000`. O `seed.py` popula o banco SQLite (`instance/tasks.db`) com usuários, categorias e tasks de exemplo — **rode-o antes do primeiro boot**.

Configuração via variáveis de ambiente ou `.env` (veja `.env.example`): `SECRET_KEY`, `DATABASE_URL`, `FLASK_DEBUG`, `HOST`, `PORT`, `CORS_ORIGINS`, `AUTH_TOKEN_MAX_AGE`, `NOTIFICATIONS_ENABLED`, `SMTP_*`.

## Estrutura

```
app.py                  # composition root (create_app) + entry point
config/settings.py      # configuração via ambiente
database.py             # instância SQLAlchemy
models/                 # Task, User, Category (sem senha no to_dict, hash forte)
services/               # task, user, auth, category, report, notification
controllers/            # request → service → response
routes/                 # views: Blueprints só com mapeamento de URL
middlewares/            # error_handler central
utils/                  # constants, errors, validators, time
seed.py
```
