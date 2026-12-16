# task-manager-api

API de Task Manager em Python/Flask, refatorada para MVC pela skill `refactor-arch` (relatório em `../reports/audit-project-3.md`). O projeto já separava as pastas por camada, então o layout foi mantido e só foram adicionadas as camadas que faltavam. A camada de autenticação e autorização entrou na segunda rodada.

## Como rodar

```bash
pip install -r requirements.txt
cp .env.example .env        # defina SECRET_KEY e, se quiser, as senhas do seed
python seed.py
python app.py
```

A aplicação sobe em `http://127.0.0.1:5000`. O `seed.py` popula o banco SQLite (`instance/tasks.db`) com usuários, categorias e tasks de exemplo. **Rode-o antes do primeiro boot.**

### Variáveis de ambiente (`.env.example`)

| Variável | Uso |
|---|---|
| `SECRET_KEY` | Assina os tokens de login. **Obrigatória fora de dev**: sem ela é gerada uma chave efêmera e os tokens deixam de valer a cada restart. |
| `DATABASE_URL`, `HOST`, `PORT`, `FLASK_DEBUG`, `CORS_ORIGINS` | Banco e servidor. Os padrões são seguros para dev. |
| `AUTH_TOKEN_MAX_AGE` | Validade do token em segundos. O padrão é 86400. |
| `NOTIFICATIONS_ENABLED`, `SMTP_*` | Envio de e-mail ao atribuir uma task. Desligado por padrão: as notificações só vão para o log. |
| `SEED_ADMIN_PASSWORD`, `SEED_USER_PASSWORD`, `SEED_MANAGER_PASSWORD` | Senhas dos usuários do seed (`joao@`, `maria@`, `pedro@email.com`). Se ficarem vazias, o seed gera as senhas e as mostra uma vez. |

## Autenticação

1. `POST /login` com `{"email", "password"}` devolve `token`.
2. Envie o token nas rotas protegidas com o header `Authorization: Bearer <token>`.

As respostas de erro são:
- **401:** token ausente, inválido, expirado, ou usuário inativo/removido.
- **403:** o usuário autenticado não tem permissão para a operação.

### Matriz de acesso

| Rota | Acesso |
|---|---|
| `GET /`, `GET /health`, `POST /login`, `GET /categories` | anônimo |
| `POST /users` | anônimo, com papel `user`. Outro papel exige admin (403). |
| `/tasks`, `/tasks/<id>`, `/tasks/search`, `/tasks/stats` (todos os métodos) | autenticado |
| `POST /categories`, `PUT/DELETE /categories/<id>` | autenticado |
| `GET /users/<id>/tasks`, `GET /reports/summary` | autenticado |
| `GET /users/<id>`, `PUT /users/<id>`, `GET /reports/user/<id>` | o próprio usuário ou admin |
| `role` e `active` no `PUT /users/<id>` | só admin |
| `GET /users`, `DELETE /users/<id>` | só admin |

## Estrutura

```
app.py                  # composition root (create_app) + entry point
config/settings.py      # único leitor de variáveis de ambiente
database.py             # instância SQLAlchemy
models/                 # Task, User, Category (sem senha no to_dict, hash werkzeug)
services/               # task, user, auth, category, report, notification
  access_policy.py      # regras "próprio usuário ou admin" / "só admin"
controllers/            # request → service → response (repassam g.current_user)
routes/                 # views: Blueprints com URL → guard → controller
middlewares/
  error_handler.py      # exceções de domínio → HTTP
  auth.py               # require_auth / require_admin / optional_auth (Bearer → g.current_user)
utils/                  # constants, errors, validators (tipos estritos), time
seed.py
```
