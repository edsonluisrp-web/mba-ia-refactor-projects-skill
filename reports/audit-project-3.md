# Audit Report — Projeto 3: task-manager-api

> **Atualização após a revisão:** este é o relatório da primeira auditoria, feita no código original. A recomendação do achado #6 (AP-10) de marcar a autenticação como `DEFERRED` foi revogada: a skill ganhou a Regra 8 (nenhum CRITICAL/HIGH com impacto vivo pode ser adiado) e o PB-04 completo. A reauditoria e a correção estão em [`audit-project-3-rerun.md`](audit-project-3-rerun.md).

Saída da skill `/refactor-arch` (Fases 1 e 2) executada em `task-manager-api/`.

```
================================
PHASE 1: PROJECT ANALYSIS
================================
Language:      Python 3
Framework:     Flask 3.0.0
Dependencies:  flask-sqlalchemy 3.1.1 (SQLAlchemy 2.x), flask-cors 4.0.0, marshmallow 3.20.1 (não usado), requests 2.31.0 (não usado), python-dotenv 1.0.0 (não usado)
Database:      SQLite (tasks.db) via SQLAlchemy ORM
Domain:        Task Manager (tarefas, usuários, categorias, relatórios de produtividade)
Architecture:  Parcialmente organizado — pastas models/, routes/, services/, utils/ existem, mas rotas concentram validação, regras, queries e serialização; services/ e utils/ não são usados; não há controllers, config nem error handler; app criado no import (sem factory)
Entry point:   app.py (seed.py popula o banco)
Source files:  15 files analyzed (~1158 lines)
DB tables:     users, tasks, categories
Endpoints:     22 routes mapped
================================
```

| Método | Path | Handler | Local |
|---|---|---|---|
| GET | /tasks | get_tasks | routes/task_routes.py:11 |
| GET | /tasks/<id> | get_task | routes/task_routes.py:65 |
| POST | /tasks | create_task | routes/task_routes.py:85 |
| PUT | /tasks/<id> | update_task | routes/task_routes.py:156 |
| DELETE | /tasks/<id> | delete_task | routes/task_routes.py:225 |
| GET | /tasks/search | search_tasks | routes/task_routes.py:240 |
| GET | /tasks/stats | task_stats | routes/task_routes.py:273 |
| GET | /users | get_users | routes/user_routes.py:10 |
| GET | /users/<id> | get_user | routes/user_routes.py:27 |
| POST | /users | create_user | routes/user_routes.py:42 |
| PUT | /users/<id> | update_user | routes/user_routes.py:92 |
| DELETE | /users/<id> | delete_user | routes/user_routes.py:134 |
| GET | /users/<id>/tasks | get_user_tasks | routes/user_routes.py:153 |
| POST | /login | login | routes/user_routes.py:185 |
| GET | /reports/summary | summary_report | routes/report_routes.py:12 |
| GET | /reports/user/<id> | user_report | routes/report_routes.py:103 |
| GET | /categories | get_categories | routes/report_routes.py:157 |
| POST | /categories | create_category | routes/report_routes.py:167 |
| PUT | /categories/<id> | update_category | routes/report_routes.py:190 |
| DELETE | /categories/<id> | delete_category | routes/report_routes.py:211 |
| GET | /health | health | app.py:22 |
| GET | / | index | app.py:26 |

```
================================
ARCHITECTURE AUDIT REPORT
================================
Project: task-manager-api
Stack:   Python + Flask 3.0.0 (Flask-SQLAlchemy 3.1.1)
Files:   15 analyzed | ~1158 lines of code
Date:    2026-12-13
```

## Summary
CRITICAL: 3 | HIGH: 5 | MEDIUM: 6 | LOW: 5

| # | Severity | ID | Finding | Location |
|---|---|---|---|---|
| 1 | CRITICAL | AP-01 | Hardcoded Credentials | app.py:13, services/notification_service.py:7-10 |
| 2 | CRITICAL | AP-05 | Senhas com MD5 sem salt | models/user.py:27-32 |
| 3 | CRITICAL | AP-06 | Hash de senha exposto nas respostas | models/user.py:16-25 (usado em routes/user_routes.py:33, 85, 129, 209) |
| 4 | HIGH | AP-07 | Rotas gordas / services ignorados | routes/report_routes.py:12-101, routes/task_routes.py:85-223, routes/user_routes.py:42-132 |
| 5 | HIGH | AP-09 | Sem app factory / config acoplada ao import | app.py:9-31, seed.py:2 |
| 6 | HIGH | AP-10 | Token falso e escalonamento de papel | routes/user_routes.py:210, routes/user_routes.py:52, routes/user_routes.py:71 |
| 7 | HIGH | AP-12 | Exclusão de categoria deixa tasks órfãs | routes/report_routes.py:211-223, routes/user_routes.py:140-142 |
| 8 | HIGH | AP-13 | Debug mode e bind 0.0.0.0 hardcoded | app.py:34 |
| 9 | MEDIUM | AP-14 | Queries N+1 | routes/task_routes.py:41-57, routes/user_routes.py:22, routes/report_routes.py:55-56, routes/report_routes.py:161-163 |
| 10 | MEDIUM | AP-15 | Agregação ineficiente | routes/report_routes.py:15-43, routes/task_routes.py:275-287 |
| 11 | MEDIUM | AP-16 | `except:` nu / sem error handler | routes/task_routes.py:62, 137, 204, 236; routes/report_routes.py:186, 207, 221; routes/user_routes.py:130, 149; utils/helpers.py:46, 49, 88 |
| 12 | MEDIUM | AP-17 | Validação frágil e duplicada | routes/task_routes.py:92-144, 166-213; routes/report_routes.py:196-202; routes/user_routes.py:61, 106 |
| 13 | MEDIUM | AP-18 | Lógica de "atrasada" e serialização duplicadas | routes/task_routes.py:17-39, 71-80, 283-287; routes/user_routes.py:171-180; routes/report_routes.py:33-43, 132-135 |
| 14 | MEDIUM | AP-19 | APIs deprecated (`datetime.utcnow`, `Query.get`) | 22 + 16 ocorrências (ver seção Deprecated APIs) |
| 15 | LOW | AP-20 | Magic numbers / constantes não usadas | routes/task_routes.py:96, 99, 113; routes/user_routes.py:64; routes/report_routes.py:129; utils/helpers.py:110-116 |
| 16 | LOW | AP-21 | Nomenclatura / responsabilidade mal posicionada | routes/report_routes.py:24-28, routes/report_routes.py:157-223 |
| 17 | LOW | AP-22 | Imports não usados / código morto | app.py:7, routes/task_routes.py:7, routes/user_routes.py:6, routes/report_routes.py:7-8, models/task.py:3, utils/helpers.py:2-7 |
| 18 | LOW | AP-23 | `print` como log | routes/task_routes.py:149, 153, 219, 234; routes/user_routes.py:83, 89, 147; services/notification_service.py:21, 24 |
| 19 | LOW | AP-24 | Condicionais verbosas | models/task.py:38-60, models/user.py:34-38 |

## Findings

### #1 [CRITICAL] Hardcoded Credentials (AP-01)
File(s): app.py:13, services/notification_service.py:7-10
Description: `app.config['SECRET_KEY'] = 'super-secret-key-123'` e credenciais SMTP `self.email_user = 'taskmanager@gmail.com'`, `self.email_password = 'senha123'` no código.
Impact: Chave de assinatura e conta de e-mail comprometidas para qualquer leitor do repositório.
Recommendation: `config/settings.py` lendo do ambiente (`python-dotenv` já é dependência) + `.env.example` — PB-01.

### #2 [CRITICAL] Senhas com MD5 sem salt (AP-05)
File(s): models/user.py:27-32
Description: `hashlib.md5(pwd.encode()).hexdigest()` para gravar e comparar senhas; o mínimo exigido é 4 caracteres (routes/user_routes.py:64).
Impact: MD5 sem salt é quebrado por rainbow tables em segundos.
Recommendation: `werkzeug.security` (já instalado com Flask) com rehash transparente de hashes MD5 legados no login — PB-05.

### #3 [CRITICAL] Hash de senha exposto nas respostas (AP-06)
File(s): models/user.py:16-25, routes/user_routes.py:33, routes/user_routes.py:85, routes/user_routes.py:129, routes/user_routes.py:209
Description: `User.to_dict()` inclui `'password': self.password`; é devolvido em `GET /users/<id>`, `POST /users`, `PUT /users/<id>` e no corpo do `POST /login`.
Impact: Combinado com #2, qualquer cliente obtém e quebra as senhas de todos os usuários.
Recommendation: Remover `password` do serializador — PB-06.

### #4 [HIGH] Rotas gordas; camada de serviços ignorada (AP-07)
File(s): routes/report_routes.py:12-101, routes/task_routes.py:85-154, routes/task_routes.py:156-223, routes/user_routes.py:42-90, routes/user_routes.py:92-132
Description: Handlers de ~50-90 linhas fazem parsing, validação, regras (status/prioridade, unicidade de e-mail), persistência e montagem de relatório; `NotificationService` existe mas nunca é chamado; validadores de `utils/helpers.py` (`process_task_data`, `validate_email`) não são usados.
Impact: "Camadas" só no nome — regras duplicadas e não testáveis sem HTTP.
Recommendation: Criar `controllers/` e `services/{task,user,category,report}_service.py`; rotas viram mapeamento — PB-07.

### #5 [HIGH] Sem app factory; configuração e `create_all` acoplados ao import (AP-09)
File(s): app.py:9-31, seed.py:2
Description: `app = Flask(__name__)`, config literal e `db.create_all()` rodam no import do módulo; `seed.py` importa `app` diretamente.
Impact: Impossível criar a app com outra config (testes, outro banco); importar o módulo tem efeito colateral.
Recommendation: `create_app(config)` como composition root; `seed.py` usa a factory — PB-08.

### #6 [HIGH] Token falso e escalonamento de papel (AP-10)
File(s): routes/user_routes.py:210, routes/user_routes.py:52, routes/user_routes.py:71
Description: Login devolve `'fake-jwt-token-' + str(user.id)` (previsível/forjável); `POST /users` aceita `role: "admin"` de qualquer cliente; nenhum endpoint exige autenticação.
Impact: Qualquer um se torna admin ou forja token de outro usuário.
Recommendation: Token assinado com `itsdangerous` (dependência do Flask) no mesmo campo `token`. Exigir auth em toda a API quebraria o contrato → `DEFERRED` com recomendação — PB-04.

### #7 [HIGH] Integridade referencial: exclusões deixam registros órfãos (AP-12)
File(s): routes/report_routes.py:211-223, routes/user_routes.py:140-142
Description: `DELETE /categories/<id>` remove a categoria sem tratar tasks com `category_id` apontando para ela (SQLite não aplica FK por padrão); `DELETE /users/<id>` apaga tasks em laço manual, uma a uma.
Impact: Tasks com `category_id` inexistente; regra de cascata espalhada nas rotas.
Recommendation: Service desvincula tasks (`category_id = NULL`) na mesma transação; relacionamento `cascade` para tasks do usuário — PB-10.

### #8 [HIGH] Debug mode e bind público hardcoded (AP-13)
File(s): app.py:34
Description: `app.run(debug=True, host='0.0.0.0', port=5000)`.
Impact: Debugger do Werkzeug exposto na rede = execução remota de código.
Recommendation: `DEBUG/HOST/PORT` do ambiente com defaults seguros — PB-01.

### #9 [MEDIUM] Queries N+1 (AP-14)
File(s): routes/task_routes.py:41-57, routes/user_routes.py:22, routes/report_routes.py:55-56, routes/report_routes.py:161-163
Description: `GET /tasks` faz `User.query.get` e `Category.query.get` por task; `GET /users` acessa `len(u.tasks)` (lazy) por usuário; o resumo consulta tasks por usuário; `GET /categories` conta tasks por categoria.
Impact: 1 + 2N queries na listagem principal.
Recommendation: `joinedload` e contagens com `GROUP BY` — PB-11.

### #10 [MEDIUM] Agregação ineficiente (AP-15)
File(s): routes/report_routes.py:15-43, routes/task_routes.py:275-287
Description: Doze `count()` separados (um por status e por prioridade) e depois `Task.query.all()` para contar atrasadas em Python; `/tasks/stats` repete o padrão.
Impact: Muitos round-trips e carga de toda a tabela em memória.
Recommendation: `GROUP BY status` / `GROUP BY priority` e filtro de atrasadas no SQL — PB-11.

### #11 [MEDIUM] `except:` nu e ausência de error handler central (AP-16)
File(s): routes/task_routes.py:62, routes/task_routes.py:137, routes/task_routes.py:204, routes/task_routes.py:236, routes/report_routes.py:186, routes/report_routes.py:207, routes/report_routes.py:221, routes/user_routes.py:130, routes/user_routes.py:149, utils/helpers.py:46, utils/helpers.py:49, utils/helpers.py:88
Description: `except:` captura até `KeyboardInterrupt`/`SystemExit` e esconde a causa (`'Erro interno'`); não há `@app.errorhandler`.
Impact: Bugs silenciosos e respostas inconsistentes.
Recommendation: Exceções de domínio + `middlewares/error_handler.py` — PB-12.

### #12 [MEDIUM] Validação frágil e duplicada (AP-17)
File(s): routes/task_routes.py:92-144, routes/task_routes.py:166-213, routes/report_routes.py:196-202, routes/user_routes.py:61, routes/user_routes.py:106
Description: Criação e atualização de task repetem as mesmas regras; `priority` string (`"2"`) causa `TypeError` → 500 (linhas 113 e 182); `PUT /categories/<id>` sem corpo faz `'name' in None` → 500; cor de categoria não é validada (há `is_valid_color` sem uso); regex de e-mail duplicada.
Impact: Erros 500 para entradas inválidas; regras divergentes.
Recommendation: `utils/validators.py` único (reaproveitando `process_task_data`) — PB-13.

### #13 [MEDIUM] Lógica de "atrasada" e serialização duplicadas (AP-18)
File(s): routes/task_routes.py:17-39, routes/task_routes.py:71-80, routes/task_routes.py:283-287, routes/user_routes.py:171-180, routes/report_routes.py:33-43, routes/report_routes.py:132-135
Description: A cadeia `if t.due_date: if t.due_date < datetime.utcnow(): if t.status != 'done' and ...` aparece 6 vezes, embora `Task.is_overdue()` exista (models/task.py:50-60); `GET /tasks` remonta à mão o dict de `Task.to_dict()`.
Impact: Mudar a regra de atraso exige editar 6 lugares.
Recommendation: Usar `Task.is_overdue()` e `to_dict(include_overdue=True)` — PB-14.

### #14 [MEDIUM] APIs deprecated (AP-19)
File(s): ver tabela "Deprecated APIs"
Description: `datetime.utcnow()` (deprecated desde Python 3.12) em 22 pontos, inclusive como default de colunas; `Model.query.get()` (API legada no SQLAlchemy 2.x, emite `LegacyAPIWarning`) em 16 pontos.
Impact: Warnings hoje e quebra em versões futuras.
Recommendation: Helper `utcnow()` com `datetime.now(timezone.utc)` e `db.session.get(Model, id)` — PB-15.

### #15 [LOW] Magic numbers e constantes não usadas (AP-20)
File(s): routes/task_routes.py:96, routes/task_routes.py:99, routes/task_routes.py:113, routes/user_routes.py:64, routes/report_routes.py:129, utils/helpers.py:110-116
Description: Limites `3`, `200`, `1..5`, `4`, `priority <= 2` literais, enquanto `utils/helpers.py` define `MIN_TITLE_LENGTH`, `VALID_STATUSES` etc. sem uso.
Impact: Regras duplicadas e inconsistentes.
Recommendation: Centralizar em `utils/constants.py` e usar — PB-16.

### #16 [LOW] Nomenclatura e responsabilidade mal posicionada (AP-21)
File(s): routes/report_routes.py:24-28, routes/report_routes.py:157-223
Description: Variáveis `p1`..`p5`; o CRUD de categorias está dentro do blueprint de relatórios.
Impact: Dificulta navegação e manutenção.
Recommendation: `category_routes.py` próprio; nomes expressivos — PB-16.

### #17 [LOW] Imports não usados e código morto (AP-22)
File(s): app.py:7, routes/task_routes.py:7, routes/user_routes.py:6, routes/report_routes.py:7-8, models/task.py:3, utils/helpers.py:2-7
Description: `os, sys, json` (app), `json, os, sys, time` (tasks), `hashlib, json` (users), `format_date, calculate_percentage, json` (reports), `json` (task model); helpers com `os, json, sys, math, hashlib` e funções nunca chamadas.
Impact: Ruído e acoplamentos falsos.
Recommendation: Remover; manter só utilitários usados — PB-17.

### #18 [LOW] `print` como log (AP-23)
File(s): routes/task_routes.py:149, routes/task_routes.py:153, routes/task_routes.py:219, routes/task_routes.py:234, routes/user_routes.py:83, routes/user_routes.py:89, routes/user_routes.py:147, services/notification_service.py:21, services/notification_service.py:24
Description: Eventos e erros registrados com `print`.
Impact: Sem nível nem destino configurável.
Recommendation: `logging` — PB-12.

### #19 [LOW] Condicionais verbosas (AP-24)
File(s): models/task.py:38-60, models/user.py:34-38
Description: `if new_status in valid: return True else: return False` e três `if` aninhados em `is_overdue`.
Impact: Legibilidade.
Recommendation: Retornar a expressão booleana diretamente — PB-14.

## Deprecated APIs
| API | Location | Modern replacement |
|---|---|---|
| `datetime.utcnow()` (Python ≥ 3.12) | models/category.py:11, models/task.py:15, 16, 52, models/user.py:14, routes/report_routes.py:35, 42, 45, 71, 133, routes/task_routes.py:31, 72, 215, 285, routes/user_routes.py:172, seed.py:66, 67, 69, 70, 74, services/notification_service.py:35, utils/helpers.py:38 | `datetime.now(timezone.utc)` (helper `utcnow()` naive-UTC para colunas SQLite) |
| `Model.query.get(id)` (SQLAlchemy 2.x legacy) | routes/report_routes.py:105, 192, 213, routes/task_routes.py:42, 51, 67, 117, 122, 158, 188, 195, 227, routes/user_routes.py:29, 94, 136, 155 | `db.session.get(Model, id)` |

## Architecture Notes
- Camadas atuais: `models/` (ORM, ok, mas com MD5 e serialização insegura), `routes/` (tudo: validação + regra + query + serialização), `services/` (não usado, com segredo), `utils/` (não usado).
- Por já haver separação por pastas, a refatoração **mantém o layout na raiz** e adiciona as camadas que faltam:
```
app.py                (entry point fino)
app_factory.py        (create_app — composition root)
config/settings.py
database.py
models/{task,user,category}.py
services/{task,user,category,report,auth,notification}_service.py
controllers/{task,user,category,report}_controller.py
routes/{task,user,category,report}_routes.py   (views — só mapeamento)
middlewares/error_handler.py
utils/{errors,validators,constants,time}.py
```

```
================================
Total: 19 findings
================================

Phase 2 complete. Proceed with refactoring (Phase 3)? [y/n]
```
