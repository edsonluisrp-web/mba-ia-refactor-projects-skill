# Análise de Projeto — Heurísticas (Fase 1)

Objetivo: identificar a stack e a arquitetura atual **a partir de evidências no repositório**, sem executar nada que altere o projeto.

## 1. Inventário de arquivos

Ignore sempre: `.git/`, `.claude/`, `node_modules/`, `venv/`, `.venv/`, `__pycache__/`, `dist/`, `build/`, `*.db`, `*.sqlite`, lockfiles (`package-lock.json`, `yarn.lock`, `poetry.lock`), `instance/`.

Comandos úteis:

```bash
find . -type f -not -path './.git/*' -not -path './.claude/*' -not -path './node_modules/*' \
  -not -path './venv/*' -not -path '*/__pycache__/*' | sort
wc -l $(git ls-files '*.py' '*.js' '*.ts' 2>/dev/null)   # linhas por arquivo-fonte
```

"Source files" = arquivos de código da aplicação (`.py`, `.js`, `.ts`, `.go`, `.rb`, `.java`, `.php`…), incluindo scripts como `seed.py`. Não conte README, `.http`, manifestos e lockfiles.

## 2. Detecção de linguagem

| Evidência | Linguagem |
|---|---|
| `requirements.txt`, `pyproject.toml`, `Pipfile`, `setup.py`, maioria `.py` | Python |
| `package.json` + `.js`/`.mjs`/`.cjs` | JavaScript (Node.js) |
| `package.json` + `tsconfig.json` / `.ts` | TypeScript (Node.js) |
| `go.mod` | Go |
| `Gemfile` | Ruby |
| `pom.xml` / `build.gradle` | Java/Kotlin |
| `composer.json` | PHP |

Se houver mistura, a linguagem é a do entry point do servidor.

## 3. Detecção de framework (e versão)

Leia a versão no manifesto (`flask==3.1.1`, `"express": "^4.18.2"`).

| Sinal no código | Framework |
|---|---|
| `from flask import Flask`, `Flask(__name__)`, `@app.route`, `Blueprint(` | Flask |
| `from fastapi import FastAPI`, `@app.get(` | FastAPI |
| `django` em deps, `urls.py`, `settings.py` | Django |
| `require('express')` / `import express`, `app.get(`, `express.Router()` | Express |
| `@nestjs/*` | NestJS |
| `fastify` | Fastify |
| `koa` | Koa |

Dependências relevantes a listar: CORS, ORM/driver de banco, validação (marshmallow, pydantic, joi, zod), auth (jwt), HTTP clients, dotenv.

## 4. Banco de dados e modo de acesso

| Sinal | Banco / acesso |
|---|---|
| `import sqlite3`, `sqlite3.connect(` | SQLite, driver cru (SQL manual) |
| `require('sqlite3')`, `new sqlite3.Database(` | SQLite, driver cru (callbacks) |
| `':memory:'` | Banco em memória (perde dados a cada boot) |
| `flask_sqlalchemy`, `db.Model`, `db.Column` | SQLAlchemy ORM |
| `sqlite:///arquivo.db` em `SQLALCHEMY_DATABASE_URI` | SQLite via ORM |
| `psycopg2`, `pg`, `mysql`, `mongoose`, `prisma`, `sequelize`, `typeorm` | Postgres / MySQL / Mongo / ORMs |

Tabelas: extraia de `CREATE TABLE <nome>`, de `__tablename__ = '<nome>'`, de schemas de ORM ou de migrations.

## 5. Domínio da aplicação

Deduza a partir de (em ordem de confiança): nomes de tabelas/models → paths das rotas → textos de README/mensagens. Descreva em poucas palavras com as entidades principais. Exemplos:
- tabelas `produtos`, `pedidos`, `itens_pedido`, `usuarios` → "E-commerce API (produtos, pedidos, usuários)";
- tabelas `courses`, `enrollments`, `payments` + rota `/checkout` → "LMS (cursos, matrículas) com fluxo de checkout/pagamento";
- tabelas `tasks`, `categories`, `users` → "Task Manager (tarefas, categorias, usuários)".

## 6. Mapeamento de rotas

| Stack | Como encontrar |
|---|---|
| Flask | `grep -n "@.*route\|add_url_rule\|register_blueprint" -r .` — considere `url_prefix` do blueprint |
| Express | `grep -n "app\.\(get\|post\|put\|patch\|delete\)\|router\.\(get\|post\|put\|patch\|delete\)\|app.use(" -r src` |
| FastAPI | `grep -n "@app\.\(get\|post\|put\|delete\)\|APIRouter" -r .` |

Registre método, path, handler e `arquivo:linha`.

## 7. Diagnóstico da arquitetura atual

Classifique o projeto em um destes níveis e justifique com evidências:

| Nível | Sinais |
|---|---|
| **Monolito sem camadas** | Poucos arquivos; um arquivo/classe concentra rotas + SQL + regras; nomes como `AppManager`, `utils` com config/segredos; handlers inline nas rotas |
| **Camadas nominais** | Existem arquivos chamados `models.py`/`controllers.py`, mas `models` mistura regra de negócio e formatação, e `controllers` fala HTTP + regra + infra |
| **Parcialmente organizado** | Pastas `models/`, `routes/`, `services/`, `utils/` existem, mas rotas contêm regra de negócio e queries, services não são usados, utils viram depósito |
| **MVC adequado** | Rotas finas → controllers → services/models; config isolada; error handler central |

Para cada camada que existir, anote o que ela **deveria** fazer vs o que **faz** de fato — isso alimenta a Fase 2.

## 8. Entry point e execução

| Stack | Entry point típico | Como rodar |
|---|---|---|
| Flask | arquivo com `app.run(` ou `create_app()` | `python app.py` (ver README) |
| Express | `main`/`scripts.start` do `package.json` | `npm start` |

Anote também scripts auxiliares (ex.: `seed.py`) e a porta usada — necessários para a validação.
