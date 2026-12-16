# Audit Report — Projeto 3: task-manager-api (re-auditoria pós-refatoração)

Saída da skill `/refactor-arch` (Fases 1 e 2) executada em `task-manager-api/` sobre o código **já refatorado para MVC** (commit `0c709cf`), usando a versão atual da skill (Regra 8 e AP-10 ampliado: token não verificado e escalonamento de papel).

```
================================
PHASE 1: PROJECT ANALYSIS
================================
Language:      Python 3 (sem versão fixada; ambiente local 3.14)
Framework:     Flask 3.0.0
Dependencies:  flask-sqlalchemy 3.1.1 (SQLAlchemy 2.x), flask-cors 4.0.0, python-dotenv 1.0.0, itsdangerous e werkzeug (transitivas do Flask, usadas diretamente mas não declaradas)
Database:      SQLite (sqlite:///tasks.db via DATABASE_URL) com SQLAlchemy ORM (API 2.x: db.select / db.session.get)
Domain:        Task Manager (tarefas, categorias, usuários) com login e relatórios
Architecture:  Parcialmente organizado, próximo de MVC adequado — rotas finas → controllers → services → models, config e error handler centrais; falta a camada de autenticação/autorização
Entry point:   app.py (create_app + app.run)
Source files:  33 files analyzed (~1198 lines)
DB tables:     users, tasks, categories
Endpoints:     22 routes mapped
================================
```

| Método | Path | Handler | Arquivo:linha |
|---|---|---|---|
| GET | `/tasks` | `TaskController.list` | routes/task_routes.py:6 → controllers/task_controller.py:11 |
| GET | `/tasks/<int:task_id>` | `TaskController.get` | routes/task_routes.py:7 → controllers/task_controller.py:20 |
| POST | `/tasks` | `TaskController.create` | routes/task_routes.py:8 → controllers/task_controller.py:23 |
| PUT | `/tasks/<int:task_id>` | `TaskController.update` | routes/task_routes.py:9 → controllers/task_controller.py:27 |
| DELETE | `/tasks/<int:task_id>` | `TaskController.delete` | routes/task_routes.py:10 → controllers/task_controller.py:32 |
| GET | `/tasks/search` | `TaskController.search` | routes/task_routes.py:11 → controllers/task_controller.py:36 |
| GET | `/tasks/stats` | `TaskController.stats` | routes/task_routes.py:12 → controllers/task_controller.py:45 |
| GET | `/users` | `UserController.list` | routes/user_routes.py:6 → controllers/user_controller.py:11 |
| GET | `/users/<int:user_id>` | `UserController.get` | routes/user_routes.py:7 → controllers/user_controller.py:19 |
| POST | `/users` | `UserController.create` | routes/user_routes.py:8 → controllers/user_controller.py:25 |
| PUT | `/users/<int:user_id>` | `UserController.update` | routes/user_routes.py:9 → controllers/user_controller.py:29 |
| DELETE | `/users/<int:user_id>` | `UserController.delete` | routes/user_routes.py:10 → controllers/user_controller.py:34 |
| GET | `/users/<int:user_id>/tasks` | `UserController.tasks` | routes/user_routes.py:11 → controllers/user_controller.py:38 |
| POST | `/login` | `UserController.login` | routes/user_routes.py:12 → controllers/user_controller.py:47 |
| GET | `/categories` | `CategoryController.list` | routes/category_routes.py:6 → controllers/category_controller.py:10 |
| POST | `/categories` | `CategoryController.create` | routes/category_routes.py:7 → controllers/category_controller.py:18 |
| PUT | `/categories/<int:cat_id>` | `CategoryController.update` | routes/category_routes.py:8 → controllers/category_controller.py:22 |
| DELETE | `/categories/<int:cat_id>` | `CategoryController.delete` | routes/category_routes.py:9 → controllers/category_controller.py:27 |
| GET | `/` | `ReportController.index` | routes/report_routes.py:6 → controllers/report_controller.py:20 |
| GET | `/health` | `ReportController.health` | routes/report_routes.py:7 → controllers/report_controller.py:17 |
| GET | `/reports/summary` | `ReportController.summary` | routes/report_routes.py:8 → controllers/report_controller.py:11 |
| GET | `/reports/user/<int:user_id>` | `ReportController.user_report` | routes/report_routes.py:9 → controllers/report_controller.py:14 |

````markdown
================================
ARCHITECTURE AUDIT REPORT
================================
Project: task-manager-api
Stack:   Python 3 + Flask 3.0.0 (Flask-SQLAlchemy 3.1.1)
Files:   33 analyzed | ~1198 lines of code
Date:    2026-12-16

## Summary
CRITICAL: 0 | HIGH: 2 | MEDIUM: 5 | LOW: 3

| # | Severity | ID | Finding | Location |
|---|---|---|---|---|
| 1 | HIGH | AP-10 | Autenticação ausente; token emitido mas nunca verificado | services/auth_service.py:23-29, routes/task_routes.py:8-10, routes/user_routes.py:6-11, routes/category_routes.py:7-9, routes/report_routes.py:8-9 |
| 2 | HIGH | AP-10 | Escalonamento de papel (mass assignment de `role`/`active`) | utils/validators.py:132-135, utils/validators.py:147, utils/validators.py:160-163, services/user_service.py:33, services/user_service.py:45-46 |
| 3 | MEDIUM | AP-01 | Senhas de usuários (incl. admin) hardcoded no seed | seed.py:11-15 |
| 4 | MEDIUM | AP-08 | Lista de notificações em memória num singleton, nunca lida | services/notification_service.py:23, services/notification_service.py:48-50 |
| 5 | MEDIUM | AP-15 | Relatório por usuário conta tasks em memória | services/report_service.py:116-126 |
| 6 | MEDIUM | AP-16 | Falha de notificação fora do `try` gera 500 após o commit | services/notification_service.py:29-41, services/task_service.py:46-49 |
| 7 | MEDIUM | AP-17 | Validação de tipos incompleta (`bool("false")`, ids, textos, login) | utils/validators.py:81-83, utils/validators.py:100-102, utils/validators.py:144, utils/validators.py:163, utils/validators.py:169-172 |
| 8 | LOW | AP-20 | Magic strings/numbers fora de `utils/constants.py` | models/task.py:12-13, models/user.py:21, models/category.py:11, utils/constants.py:21, services/report_service.py:50 |
| 9 | LOW | AP-21 | Nomes abreviados (`cat_id`, `u1`…`c4`) | routes/category_routes.py:8-9, controllers/category_controller.py:22-28, seed.py:42-43 |
| 10 | LOW | AP-22 | Código morto (métodos sem chamador) | models/task.py:42-48, models/user.py:52-53, services/notification_service.py:52-58, services/auth_service.py:25-29 |

## Findings

### #1 [HIGH] Autenticação ausente / token emitido mas nunca verificado (AP-10)
File(s): services/auth_service.py:23, services/auth_service.py:25-29, controllers/user_controller.py:47-50, routes/task_routes.py:8-10, routes/user_routes.py:6, routes/user_routes.py:8-11, routes/category_routes.py:7-9, routes/report_routes.py:8-9, services/user_service.py:52-55, services/report_service.py:120
Description: `POST /login` emite um token assinado (`self._serializer.dumps({'user_id': user.id})`, auth_service.py:23), mas `verify_token` (auth_service.py:25-29) **não tem nenhum chamador** — `grep -rn verify_token` devolve só a definição, e `grep -rn "Authorization\|Bearer\|request.headers"` não encontra nada. Nenhuma rota tem guard de autenticação: todas as escritas (`POST/PUT/DELETE /tasks`, `/users`, `/categories`) e as leituras de dados de todos os usuários (`GET /users`, `GET /users/<id>`, `GET /reports/summary`, `GET /reports/user/<id>` que devolve `'email': user.email`, report_service.py:120) são anônimas. `DELETE /users/<id>` apaga o usuário e, via `cascade='all, delete-orphan'`, todas as suas tasks (user_service.py:52-55).
Impact: Qualquer cliente anônimo lista e-mails de todos os usuários, altera/apaga tasks e categorias e apaga usuários com suas tasks. O token assinado é decorativo — a correção anterior “assinou sem verificar”, o que a Regra 8 classifica como correção parcial que **não** resolve o finding. Não pode ser `DEFERRED` na Fase 3.
Recommendation: Criar um guard (`middlewares/auth.py` com `require_auth` que lê `Authorization: Bearer <token>`, chama `AuthService.verify_token`, carrega o usuário ativo e o expõe em `flask.g`), aplicá-lo nas rotas de escrita e nas que expõem dados de outros usuários, e retornar 401 sem token/token inválido. Definir a matriz de acesso (anônimo: `/`, `/health`, `/login`, `POST /users` como cadastro; autenticado: tasks/categorias; admin: `DELETE /users`, `GET /users`, relatórios globais). Quebra de contrato permitida pela Regra 4 — PB-04.

### #2 [HIGH] Escalonamento de papel via payload (AP-10)
File(s): utils/validators.py:132-135, utils/validators.py:147, utils/validators.py:160-163, services/user_service.py:33, services/user_service.py:44-46, utils/constants.py:21, models/user.py:52-53
Description: O cadastro aceita o papel enviado pelo cliente — `"role": _role(data.get("role", ROLE_USER))` (validators.py:147) — e o grava (`User(..., role=fields['role'])`, user_service.py:33). A atualização aceita `role` e `active` (validators.py:160-163) e aplica em laço `for key, value in fields.items(): setattr(user, key, value)` (user_service.py:45-46). `_role` (validators.py:132-135) só checa se o valor está em `VALID_ROLES`, nunca quem está pedindo. Ao mesmo tempo, `User.is_admin()` (models/user.py:52-53) não tem nenhum chamador: o papel é gravado mas nunca aplicado a nada.
Impact: `POST /users {"role":"admin", ...}` cria um admin anonimamente; `PUT /users/<id> {"role":"admin","active":true}` promove ou reativa qualquer conta (inclusive reativar um usuário bloqueado para burlar o `403 Usuário inativo` do login). Assim que existir RBAC (#1), isso vira bypass direto da autorização.
Recommendation: No cadastro, ignorar/rejeitar `role` (sempre `ROLE_USER`), exceto quando o chamador autenticado for admin; no update, permitir `role`/`active` só para admin (403 caso contrário) e restringir o próprio usuário aos campos `name`/`email`/`password` da própria conta; ligar `is_admin()` a um guard `require_role(ROLE_ADMIN)` — PB-04.

### #3 [MEDIUM] Senhas de usuários (incl. admin) hardcoded no seed (AP-01)
File(s): seed.py:11-15, utils/constants.py:22
Description: `USERS = (('João Silva', 'joao@email.com', '1234', 'admin'), ('Maria Santos', ..., 'abcd', 'user'), ('Pedro Oliveira', ..., 'pass', 'manager'))`. A política mínima `MIN_PASSWORD_LENGTH = 4` (constants.py:22) permite essas senhas. Severidade rebaixada de CRITICAL para MEDIUM: são fixtures de desenvolvimento, não segredos de infraestrutura (a `SECRET_KEY` e as credenciais SMTP já vêm do ambiente); porém o README manda rodar `python seed.py` e o resultado é um admin com senha pública no repositório.
Impact: Qualquer ambiente semeado (inclusive um deploy que rode o seed por engano) tem um admin `joao@email.com / 1234` conhecido por quem lê o repositório.
Recommendation: Ler as senhas do seed de variáveis de ambiente (ex.: `SEED_ADMIN_PASSWORD`) ou gerá-las com `secrets.token_urlsafe()` e imprimi-las uma vez; documentar no `.env.example`; elevar o mínimo de senha (ex.: 8) — PB-01.

### #4 [MEDIUM] Lista de notificações em memória num singleton (AP-08)
File(s): services/notification_service.py:23, services/notification_service.py:48-50, services/notification_service.py:57-58, app.py:42
Description: `self.notifications = []  # histórico em memória desta instância (não é global)` — mas a instância é criada uma única vez em `create_app` (app.py:42) e compartilhada por todas as requisições; cada atribuição faz `self.notifications.append({...})` (48-50). O único leitor, `get_notifications` (57-58), não tem chamador. Severidade rebaixada de HIGH para MEDIUM: como nada lê a lista, não há vazamento de dados entre requisições; o impacto é crescimento de memória sem limite e estado não thread-safe.
Impact: Memória cresce indefinidamente num processo de longa duração; o “histórico” se perde a cada restart e diverge entre workers, ou seja, não serve como fonte de verdade.
Recommendation: Remover o histórico em memória (e `get_notifications`) ou persisti-lo numa tabela própria via model/service — PB-08.

### #5 [MEDIUM] Relatório por usuário conta tasks em memória (AP-15)
File(s): services/report_service.py:116-126
Description: `tasks = db.session.execute(db.select(Task).where(Task.user_id == user_id)).scalars().all()` seguido de `counts = {status: sum(1 for t in tasks if t.status == status) for status in VALID_STATUSES}` e mais três varreduras (`overdue`, `high_priority`) em Python. O mesmo serviço já tem as versões em SQL (`status_counts`, report_service.py:33-36, e `_overdue_filter`, report_service.py:25-26), que não são reutilizadas com filtro por usuário.
Impact: Carrega todas as tasks do usuário para contar; custo cresce linearmente e a regra de “atrasada” passa a existir em duas implementações (SQL e `Task.is_overdue`).
Recommendation: Parametrizar `status_counts`/contagens com um filtro opcional `Task.user_id == user_id` e usar `func.count` + `case` como em `summary` — PB-11.

### #6 [MEDIUM] Falha de notificação fora do `try` gera 500 após o commit (AP-16)
File(s): services/notification_service.py:29-41, services/notification_service.py:44, services/task_service.py:46-49, services/task_service.py:57-60
Description: Em `send_email`, os headers são montados **antes** do `try` (`message['Subject'], message['From'], message['To'] = subject, self.user, to`, linha 30), e o `try` só captura `(smtplib.SMTPException, OSError)` (39). O assunto inclui o título da task sem sanitização (`f"Nova task atribuída: {task.title}"`, 44); um título com `\n` faz `EmailMessage` lançar `ValueError: Header values may not contain linefeed or carriage return characters` (comportamento conferido na stdlib). Isso ocorre depois de `db.session.commit()` (task_service.py:46 e 57). Além disso, o envio SMTP é síncrono dentro da requisição (`timeout=10`, linha 33).
Impact: Com `NOTIFICATIONS_ENABLED=true`, `POST /tasks` (ou `PUT` com `user_id`) devolve 500 mas a task já foi gravada — o cliente tende a repetir e duplicar. Requisições ficam até 10 s bloqueadas se o SMTP estiver lento.
Recommendation: Tratar a notificação como efeito colateral best-effort: montar a mensagem dentro do `try`, capturar `ValueError` e logar, sanitizar quebras de linha no assunto e, idealmente, rejeitar `\n` no título em `_title` — PB-12.

### #7 [MEDIUM] Validação de tipos incompleta (AP-17)
File(s): utils/validators.py:81-83, utils/validators.py:100-102, utils/validators.py:69-72, utils/validators.py:144, utils/validators.py:155, utils/validators.py:163, utils/validators.py:169-172, utils/validators.py:187-188, utils/validators.py:197-199, services/task_service.py:71-75, models/user.py:49
Description: Vários campos passam sem checagem de tipo:
- `fields["active"] = bool(data["active"])` (163): `bool("false")` é `True`, então `{"active": "false"}` **ativa** a conta;
- `"user_id": data.get("user_id")`, `"category_id": data.get("category_id")` (82-83, 100-102) aceitam lista/objeto/string, e `_ensure_references` usa `if fields.get('user_id')` (task_service.py:71), então `0` é tratado como “sem usuário”;
- `name`/`description` sem checagem de `str` (81, 144, 155, 187-188, 197-199) e `_tags` devolve qualquer valor não-lista sem validar (69-72);
- `validate_login` (169-172) não exige `str`: uma senha numérica chega a `raw_password.encode()` (models/user.py:49) / `check_password_hash`.
Impact: Valores de tipo errado chegam ao driver/ao hash e caem no handler genérico como 500 (“Erro interno”) em vez de 400; o caso `active: "false"` grava o oposto do que o cliente pediu.
Recommendation: Centralizar helpers `_int_or_none`, `_str`, `_bool` (aceitando só `true/false` JSON) em `utils/validators.py` e aplicá-los a todos os campos, inclusive no login — PB-13.

### #8 [LOW] Magic strings/numbers fora das constantes (AP-20)
File(s): models/task.py:12-13, models/user.py:21, models/category.py:11, utils/constants.py:21, services/report_service.py:50, services/report_service.py:126, utils/validators.py:54, utils/validators.py:56, utils/validators.py:126, seed.py:12-14
Description: Os defaults das colunas repetem literais que já existem em `utils/constants.py`: `default='pending'`, `default=3` (task.py:12-13), `default='user'` (user.py:21), `default='#000000'` (category.py:11). `VALID_ROLES = (ROLE_USER, ROLE_ADMIN, "manager")` (constants.py:21) não tem `ROLE_MANAGER`. Os relatórios indexam `by_status['done']`/`counts['done']` (report_service.py:50, 126) em vez de `STATUS_DONE`. As mensagens embutem os limites (`"Prioridade deve ser entre 1 e 5"`, validators.py:54/56; `"Senha deve ter no mínimo 4 caracteres"`, 126).
Impact: Mudar uma regra (ex.: prioridade 1–10, senha mínima 8) exige caçar literais; mensagens e defaults podem divergir das constantes.
Recommendation: Usar `STATUS_PENDING`, `DEFAULT_PRIORITY`, `ROLE_USER`, `DEFAULT_COLOR`, `STATUS_DONE`; criar `ROLE_MANAGER`; formatar mensagens a partir das constantes — PB-16.

### #9 [LOW] Nomes abreviados (AP-21)
File(s): routes/category_routes.py:8-9, controllers/category_controller.py:22-28, seed.py:42-43
Description: Parâmetro `cat_id` nas rotas/controller de categorias (os demais usam `task_id`, `user_id`) e variáveis `u1, u2, u3 = users` / `c1, c2, c3, c4 = categories` no seed.
Impact: Inconsistência de nomenclatura; no seed, os dados de exemplo ficam acoplados à posição na tupla.
Recommendation: Renomear para `category_id` (o nome da variável de path não altera a URL pública) e nomear as fixtures do seed por papel/nome — PB-16.

### #10 [LOW] Código morto (AP-22)
File(s): models/task.py:42-48, models/user.py:52-53, services/notification_service.py:52-55, services/notification_service.py:57-58, services/auth_service.py:25-29
Description: Sem nenhum chamador (`grep -rn` devolve só a definição): `Task.validate_status`/`Task.validate_priority` (duplicam `_status`/`_priority` de utils/validators.py:44-57), `User.is_admin`, `NotificationService.notify_task_overdue`, `NotificationService.get_notifications` e `AuthService.verify_token`.
Impact: Código que aparenta proteger ou validar algo mas não está no fluxo — em especial `verify_token` e `is_admin`, que dão falsa sensação de segurança (ver #1 e #2).
Recommendation: Ligar `verify_token` e `is_admin` aos guards de #1/#2; remover os validadores duplicados do model e os métodos de notificação sem uso — PB-17.

## Deprecated APIs
None detected for Python 3.12+ / Flask 3.0 / Flask-SQLAlchemy 3.1 (SQLAlchemy 2.x). O código já usa `datetime.now(timezone.utc)` (utils/time.py:10) no lugar de `datetime.utcnow()`, `db.session.get(Model, id)` no lugar de `Model.query.get(id)` e `db.select(...)` no lugar de `Model.query`; não há `before_first_request`, `json_encoder`, `pkg_resources` nem `distutils`.

## Architecture Notes
- Camadas atuais: `routes/` só mapeia URL → controller (ok); `controllers/` faz request → validator → service → `jsonify` (ok, sem regra de negócio); `services/` concentra regras e acesso ao ORM (ok); `models/` são ORM + `to_dict` sem senha + hash werkzeug (ok); `config/settings.py` é o único leitor de ambiente (ok); `middlewares/error_handler.py` é o handler central (ok). **Falta a camada de autenticação/autorização** (nenhum middleware de auth), causa raiz de #1, #2 e de parte de #10.
- Verificado e **não** registrado como finding: AP-02 (só ORM; `Task.title.like(f'%{query}%')` em task_service.py:32 é parametrizado); AP-05 (werkzeug `generate_password_hash`; o MD5 em models/user.py:44-50 só valida hash legado e o migra no login em auth_service.py:31-38); AP-06 (`User.to_dict` sem `password`, `/health` sem segredos); AP-12 (delete de usuário/categoria numa única transação); AP-13 (`DEBUG` false e `HOST` 127.0.0.1 por padrão); AP-14 (`joinedload` em task_service.py:20); AP-23 (`print` só no CLI `seed.py:61-64`, saída intencional).
- Observações sem anti-pattern no catálogo: `CORS_ORIGINS` tem padrão `*` (config/settings.py:27) — restringir em produção; sem `SECRET_KEY` a app gera chave efêmera (config/settings.py:36-39), o que invalida tokens a cada restart e diverge entre workers — em produção, preferir falhar no boot; `itsdangerous`/`werkzeug` são importados diretamente mas não estão em `requirements.txt` (vêm como dependências do Flask).
- Estrutura MVC proposta (resumo) — manter o layout atual e acrescentar apenas a camada de auth:
  ```
  app.py                    # composition root: registra guards
  config/settings.py
  database.py
  models/                   # task, user, category
  services/                 # + auth_service com verify_token em uso
  controllers/
  routes/                   # aplica require_auth / require_role por rota
  middlewares/
    error_handler.py
    auth.py                 # NOVO: require_auth (Bearer → g.current_user), require_role
  utils/                    # constants, errors, validators (tipos estritos), time
  seed.py                   # senhas via env
  ```

================================
Total: 10 findings
================================

Phase 2 complete. Proceed with refactoring (Phase 3)? [y/n]
````
