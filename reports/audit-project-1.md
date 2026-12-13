# Audit Report — Projeto 1: code-smells-project

Saída da skill `/refactor-arch` (Fases 1 e 2) executada em `code-smells-project/`.

```
================================
PHASE 1: PROJECT ANALYSIS
================================
Language:      Python 3
Framework:     Flask 3.1.1
Dependencies:  flask-cors 5.0.1, sqlite3 (stdlib)
Database:      SQLite (loja.db) — driver cru sqlite3, SQL manual
Domain:        E-commerce API (produtos, usuários, pedidos, relatórios de vendas)
Architecture:  Monolito com camadas nominais — 4 arquivos; models.py concentra SQL + regras + formatação de 4 domínios, controllers.py mistura HTTP + regras + notificações, app.py tem rotas admin com SQL inline
Entry point:   app.py
Source files:  4 files analyzed (~780 lines)
DB tables:     produtos, usuarios, pedidos, itens_pedido
Endpoints:     20 routes mapped
================================
```

| Método | Path | Handler | Local |
|---|---|---|---|
| GET | /produtos | controllers.listar_produtos | app.py:11 |
| GET | /produtos/busca | controllers.buscar_produtos | app.py:12 |
| GET | /produtos/<id> | controllers.buscar_produto | app.py:13 |
| POST | /produtos | controllers.criar_produto | app.py:14 |
| PUT | /produtos/<id> | controllers.atualizar_produto | app.py:15 |
| DELETE | /produtos/<id> | controllers.deletar_produto | app.py:16 |
| GET | /usuarios | controllers.listar_usuarios | app.py:18 |
| GET | /usuarios/<id> | controllers.buscar_usuario | app.py:19 |
| POST | /usuarios | controllers.criar_usuario | app.py:20 |
| POST | /login | controllers.login | app.py:21 |
| POST | /pedidos | controllers.criar_pedido | app.py:23 |
| GET | /pedidos | controllers.listar_todos_pedidos | app.py:24 |
| GET | /pedidos/usuario/<usuario_id> | controllers.listar_pedidos_usuario | app.py:25 |
| PUT | /pedidos/<pedido_id>/status | controllers.atualizar_status_pedido | app.py:26 |
| GET | /relatorios/vendas | controllers.relatorio_vendas | app.py:28 |
| GET | /health | controllers.health_check | app.py:30 |
| GET | / | index | app.py:32 |
| POST | /admin/reset-db | reset_database | app.py:47 |
| POST | /admin/query | executar_query | app.py:59 |

```
================================
ARCHITECTURE AUDIT REPORT
================================
Project: code-smells-project
Stack:   Python + Flask 3.1.1
Files:   4 analyzed | ~780 lines of code
Date:    2026-12-13
```

## Summary
CRITICAL: 6 | HIGH: 5 | MEDIUM: 5 | LOW: 4

| # | Severity | ID | Finding | Location |
|---|---|---|---|---|
| 1 | CRITICAL | AP-01 | Hardcoded Credentials | app.py:7, controllers.py:289 |
| 2 | CRITICAL | AP-02 | SQL Injection | models.py:28 … models.py:289-297 (19 ocorrências) |
| 3 | CRITICAL | AP-03 | God File (models.py) | models.py:1-314 |
| 4 | CRITICAL | AP-04 | Endpoints admin de SQL arbitrário/reset sem proteção | app.py:47-57, app.py:59-78 |
| 5 | CRITICAL | AP-05 | Senhas em texto puro | models.py:105-131, database.py:75-83 |
| 6 | CRITICAL | AP-06 | Exposição de senhas e segredos em respostas | models.py:79-86, models.py:95-102, controllers.py:285-289 |
| 7 | HIGH | AP-07 | Regras de negócio espalhadas em model/controller | models.py:133-169, models.py:256-262, controllers.py:208-210, controllers.py:247-250 |
| 8 | HIGH | AP-08 | Estado global mutável (conexão única) | database.py:4-11 |
| 9 | HIGH | AP-09 | Acoplamento forte sem DI | controllers.py:2-3, controllers.py:266, app.py:4, app.py:49, app.py:66 |
| 10 | HIGH | AP-12 | Pedido sem transação / estoque inconsistente | models.py:133-169 |
| 11 | HIGH | AP-13 | Debug mode e bind 0.0.0.0 hardcoded | app.py:8, app.py:88, controllers.py:286-288 |
| 12 | MEDIUM | AP-14 | Queries N+1 | models.py:171-201, models.py:203-233 |
| 13 | MEDIUM | AP-15 | Agregação ineficiente no relatório | models.py:239-254 |
| 14 | MEDIUM | AP-16 | Tratamento de erro genérico com `str(e)` | controllers.py (16 handlers), app.py:77-78 |
| 15 | MEDIUM | AP-17 | Validação ausente/duplicada | controllers.py:28-54, controllers.py:72-90, controllers.py:169-171, controllers.py:195-201, controllers.py:239-240 |
| 16 | MEDIUM | AP-18 | Serialização duplicada | models.py:12-21, models.py:31-40, models.py:304-313, models.py:178-199, models.py:211-231 |
| 17 | LOW | AP-20 | Magic numbers/strings | models.py:257-262, controllers.py:47-52, controllers.py:242 |
| 18 | LOW | AP-21 | Nomenclatura ruim | controllers.py:56, controllers.py:160, models.py:187-191 |
| 19 | LOW | AP-22 | Imports não usados | models.py:2, database.py:2 |
| 20 | LOW | AP-23 | `print` como log | controllers.py:8-219, app.py:56, app.py:83-86 |

## Findings

### #1 [CRITICAL] Hardcoded Credentials (AP-01)
File(s): app.py:7, controllers.py:289
Description: `app.config["SECRET_KEY"] = "minha-chave-super-secreta-123"` versionado no código e repetido literalmente no health check (`"secret_key": "minha-chave-super-secreta-123"`).
Impact: Qualquer pessoa com acesso ao repositório (ou ao `/health`) pode forjar sessões/assinaturas; rotação exige deploy.
Recommendation: Mover para `src/config/settings.py` lendo `SECRET_KEY` do ambiente, com `.env.example` — PB-01.

### #2 [CRITICAL] SQL Injection (AP-02)
File(s): models.py:28, models.py:47-50, models.py:57-61, models.py:68, models.py:92, models.py:109-111, models.py:126-129, models.py:140, models.py:148-151, models.py:155, models.py:157-161, models.py:163-166, models.py:174, models.py:188, models.py:192, models.py:220, models.py:224, models.py:279-281, models.py:289-297
Description: Praticamente todas as queries são montadas por concatenação, ex.: `"SELECT * FROM usuarios WHERE email = '" + email + "' AND senha = '" + senha + "'"` (login) e `" AND (nome LIKE '%" + termo + "%' ..."` (busca pública).
Impact: Bypass de login com `' OR '1'='1' --`, leitura/alteração/remoção de qualquer tabela via `/produtos/busca?q=`.
Recommendation: Placeholders `?` em todas as queries; montagem dinâmica só de cláusulas com placeholders — PB-02.

### #3 [CRITICAL] God File — models.py (AP-03)
File(s): models.py:1-314
Description: Um único módulo contém acesso a dados, regras de negócio (checagem de estoque e cálculo de total em `criar_pedido`, faixas de desconto em `relatorio_vendas`) e formatação de resposta para 4 domínios (produtos, usuários, pedidos, relatórios).
Impact: Impossível testar regras em isolamento; qualquer mudança em um domínio afeta os outros; arquivo é o ponto de maior churn.
Recommendation: Decompor em `src/models/{produto,usuario,pedido}_model.py`, `src/services/*` e `src/controllers/*` por domínio — PB-03.

### #4 [CRITICAL] Endpoints administrativos de SQL arbitrário e reset sem proteção (AP-04)
File(s): app.py:47-57, app.py:59-78
Description: `POST /admin/query` executa `cursor.execute(query)` com SQL vindo do corpo da requisição (inclusive `DROP`/`DELETE` com `commit`); `POST /admin/reset-db` apaga todas as tabelas. Nenhum dos dois exige autenticação.
Impact: Qualquer cliente anônimo pode ler a tabela de usuários (senhas), destruir ou adulterar o banco.
Recommendation: Guard `require_admin` (header `X-Admin-Token` comparado a `ADMIN_TOKEN` do ambiente, desabilitado se ausente) e restringir `/admin/query` a um único `SELECT` — PB-04.

### #5 [CRITICAL] Senhas armazenadas em texto puro (AP-05)
File(s): models.py:122-131, models.py:105-111, database.py:75-83
Description: `criar_usuario` grava a senha recebida sem hash; `login_usuario` compara `senha = '<valor>'` direto no SQL; o seed insere `"admin123"`, `"123456"`, `"senha123"`.
Impact: Vazamento do banco (trivial via #2/#4) expõe todas as senhas reais dos clientes.
Recommendation: `werkzeug.security.generate_password_hash` / `check_password_hash` no service de usuários; seed com hash — PB-05.

### #6 [CRITICAL] Exposição de senhas e configuração sensível nas respostas (AP-06)
File(s): models.py:79-86, models.py:95-102, controllers.py:285-289
Description: `GET /usuarios` e `GET /usuarios/<id>` devolvem o campo `"senha"`; `GET /health` devolve `db_path`, `debug` e `secret_key`.
Impact: Qualquer cliente obtém as senhas de todos os usuários e a chave da aplicação sem nenhum ataque.
Recommendation: Serializador de usuário sem `senha`; health check só com status e contagens — PB-06.

### #7 [HIGH] Regras de negócio espalhadas entre model e controller (AP-07)
File(s): models.py:133-169, models.py:256-262, controllers.py:208-210, controllers.py:247-250
Description: Validação de estoque e cálculo de total vivem na camada de dados (`criar_pedido`); faixas de desconto (`if faturamento > 10000`) no model; "notificações" (`print("ENVIANDO EMAIL: ...")`, `print("NOTIFICAÇÃO: Pedido ... cancelado. Devolver estoque.")`) no controller — e o estoque nunca é devolvido no cancelamento.
Impact: Não há camada de serviço testável; regras ficam duplicáveis e fáceis de quebrar.
Recommendation: `PedidoService`, `RelatorioService` e um `Notifier` injetado; controllers apenas orquestram — PB-07.

### #8 [HIGH] Estado global mutável — conexão única compartilhada (AP-08)
File(s): database.py:4-11
Description: `db_connection = None` global reatribuído via `global db_connection`, aberto com `check_same_thread=False` e compartilhado entre todas as threads/requisições.
Impact: Condições de corrida em escrita concorrente, transações de requisições diferentes se misturam, impossível isolar em testes.
Recommendation: Conexão por requisição em `flask.g` com `teardown_appcontext` — PB-08.

### #9 [HIGH] Acoplamento forte sem injeção de dependência (AP-09)
File(s): controllers.py:2-3, controllers.py:266, app.py:4, app.py:49, app.py:66
Description: Controllers importam o módulo `models` e a função `get_db` concretos; o health check e as rotas admin executam SQL direto via `get_db()`.
Impact: Nenhuma camada pode ser testada ou substituída isoladamente; a camada HTTP conhece o driver do banco.
Recommendation: Composition root (`create_app`) monta models → services → controllers e injeta dependências — PB-08.

### #10 [HIGH] Criação de pedido sem transação e com baixa de estoque inconsistente (AP-12)
File(s): models.py:133-169
Description: Insere `pedidos`, `itens_pedido` e faz `UPDATE produtos SET estoque = estoque - X` sem `rollback` em caso de erro; a checagem de estoque (linha 144) é separada da baixa (linhas 163-166) e o preço é relido do banco a cada item (linha 155).
Impact: Falha no meio deixa pedido sem itens ou estoque decrementado sem pedido; requisições concorrentes podem vender acima do estoque.
Recommendation: Transação única com `rollback` e `UPDATE ... WHERE estoque >= ?` — PB-10.

### #11 [HIGH] Debug mode e bind público hardcoded (AP-13)
File(s): app.py:8, app.py:88, controllers.py:286-288
Description: `app.config["DEBUG"] = True` e `app.run(host="0.0.0.0", port=5000, debug=True)`; o health check se declara `"ambiente": "producao"` com `"debug": True`.
Impact: Debugger do Werkzeug exposto na rede permite execução remota de código.
Recommendation: `DEBUG`, `HOST`, `PORT` vindos do ambiente com defaults seguros (`False`, `127.0.0.1`) — PB-01.

### #12 [MEDIUM] Queries N+1 na listagem de pedidos (AP-14)
File(s): models.py:171-201, models.py:203-233
Description: Para cada pedido, uma query de itens (`cursor2`), e para cada item, uma query do nome do produto (`cursor3`).
Impact: 1 + P + I queries por chamada; cresce linearmente com o volume.
Recommendation: Um `JOIN itens_pedido ⨝ produtos` e agrupamento em memória — PB-11.

### #13 [MEDIUM] Agregação ineficiente no relatório de vendas (AP-15)
File(s): models.py:239-254
Description: Cinco queries separadas (`COUNT(*)`, `SUM(total)` e um `COUNT` por status).
Impact: Round-trips desnecessários; os números podem ficar inconsistentes entre si sob escrita concorrente.
Recommendation: Uma query com `COUNT`, `SUM` e `SUM(CASE WHEN status = ? ...)` — PB-11.

### #14 [MEDIUM] Tratamento de erro genérico devolvendo `str(e)` (AP-16)
File(s): controllers.py:10-12, controllers.py:21-22, controllers.py:60-62, controllers.py:95-96, controllers.py:108-109, controllers.py:125-126, controllers.py:133-134, controllers.py:143-144, controllers.py:164-165, controllers.py:185-186, controllers.py:218-220, controllers.py:226-227, controllers.py:234-235, controllers.py:254-255, controllers.py:261-262, controllers.py:291-292, app.py:77-78
Description: Todo handler repete `except Exception as e: return jsonify({"erro": str(e)}), 500`; não há `errorhandler` central.
Impact: Mensagens internas (SQL, tracebacks parciais) vazam ao cliente; erros de validação viram 500.
Recommendation: Exceções de domínio + `register_error_handlers` em `src/middlewares/error_handler.py` — PB-12.

### #15 [MEDIUM] Validação de entrada ausente ou duplicada (AP-17)
File(s): controllers.py:28-54, controllers.py:72-90, controllers.py:169-171, controllers.py:195-201, controllers.py:239-240
Description: As validações de produto são copiadas entre criar e atualizar, mas a atualização não valida categoria nem tamanho do nome; tipos não são verificados (`preco: "abc"` → `TypeError` → 500); `login` e `atualizar_status_pedido` chamam `dados.get` sem checar `None`; itens do pedido não validam `produto_id`/`quantidade`.
Impact: Dados inválidos persistidos, 500 em vez de 400, regras divergentes entre endpoints.
Recommendation: `src/utils/validators.py` com `validate_produto`, `validate_usuario`, `validate_pedido` reutilizados — PB-13.

### #16 [MEDIUM] Serialização duplicada (AP-18)
File(s): models.py:12-21, models.py:31-40, models.py:304-313, models.py:79-86, models.py:95-102, models.py:178-199, models.py:211-231
Description: O mesmo dicionário de produto é montado três vezes, o de usuário duas e o bloco de montagem de pedido+itens é copiado integralmente entre `get_pedidos_usuario` e `get_todos_pedidos`.
Impact: Correções (ex.: remover `senha`) precisam ser feitas em vários lugares.
Recommendation: Funções `_row_to_*` únicas por model e um método compartilhado para pedidos — PB-14.

### #17 [LOW] Magic numbers e strings (AP-20)
File(s): models.py:257-262, controllers.py:47-52, controllers.py:242
Description: Faixas `10000/0.1`, `5000/0.05`, `1000/0.02`; limites de nome `2`/`200`; listas de categorias e status literais.
Impact: Regras de negócio escondidas e duplicáveis.
Recommendation: Constantes nomeadas (`DISCOUNT_TIERS`, `CATEGORIAS_VALIDAS`, `STATUS_PEDIDO`) — PB-16.

### #18 [LOW] Nomenclatura ruim (AP-21)
File(s): controllers.py:56, controllers.py:160, models.py:187-191
Description: `id` sombreando o builtin (`id = models.criar_produto(...)`); cursores `cursor2`/`cursor3`.
Impact: Legibilidade e risco de bugs sutis.
Recommendation: Nomes expressivos (`produto_id`, queries com JOIN dispensam cursores extras) — PB-16.

### #19 [LOW] Imports não usados (AP-22)
File(s): models.py:2, database.py:2
Description: `import sqlite3` em models.py e `import os` em database.py nunca são usados.
Impact: Ruído e dependências falsas entre módulos.
Recommendation: Remover — PB-17.

### #20 [LOW] `print` como mecanismo de log (AP-23)
File(s): controllers.py:8, controllers.py:11, controllers.py:57, controllers.py:61, controllers.py:106, controllers.py:161, controllers.py:179, controllers.py:182, controllers.py:208-210, controllers.py:219, controllers.py:248, controllers.py:250, app.py:56, app.py:83-86
Description: Eventos, erros e até e-mails de login (`print("Login falhou: " + email)`) vão para stdout com `print`.
Impact: Sem níveis, sem formatação, PII em log.
Recommendation: `logging.getLogger(__name__)` configurado no composition root — PB-12.

## Deprecated APIs
None detected for Python 3 / Flask 3.1.1 / sqlite3 (stdlib). O código usa apenas APIs estáveis.

## Architecture Notes
- Camadas atuais: `app.py` = config + rotas + 2 handlers com SQL; `controllers.py` = HTTP + validação + notificações; `models.py` = SQL + regras + formatação; `database.py` = conexão global + DDL + seed.
- Estrutura MVC proposta:
```
app.py                      (entry point fino)
src/app.py                  (create_app — composition root)
src/config/settings.py
src/database/connection.py  (conexão por request, schema, seed)
src/models/{produto,usuario,pedido}_model.py
src/services/{produto,usuario,pedido,relatorio}_service.py, notification_service.py
src/controllers/{produto,usuario,pedido,relatorio,system}_controller.py
src/views/routes.py         (Blueprints)
src/middlewares/{error_handler,auth}.py
src/utils/{errors,validators}.py
```

```
================================
Total: 20 findings
================================

Phase 2 complete. Proceed with refactoring (Phase 3)? [y/n]
```
