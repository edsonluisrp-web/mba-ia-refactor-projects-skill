# Audit Report — Projeto 2: ecommerce-api-legacy

Saída da skill `/refactor-arch` (Fases 1 e 2) executada em `ecommerce-api-legacy/`.

```
================================
PHASE 1: PROJECT ANALYSIS
================================
Language:      JavaScript (Node.js, CommonJS)
Framework:     Express ^4.18.2
Dependencies:  sqlite3 ^5.1.6
Database:      SQLite em memória (':memory:') — driver cru sqlite3 com callbacks
Domain:        LMS (cursos, matrículas, pagamentos) com fluxo de checkout e relatório financeiro
Architecture:  Monolito — God Class AppManager concentra conexão, DDL/seed, rotas, regras de pagamento e SQL; utils.js mistura config com segredos, cache global e "criptografia"
Entry point:   src/app.js (npm start)
Source files:  3 files analyzed (~180 lines)
DB tables:     users, courses, enrollments, payments, audit_logs
Endpoints:     3 routes mapped
================================
```

| Método | Path | Handler | Local |
|---|---|---|---|
| POST | /api/checkout | arrow fn inline | src/AppManager.js:28 |
| GET | /api/admin/financial-report | arrow fn inline | src/AppManager.js:80 |
| DELETE | /api/users/:id | arrow fn inline | src/AppManager.js:131 |

```
================================
ARCHITECTURE AUDIT REPORT
================================
Project: ecommerce-api-legacy
Stack:   JavaScript (Node.js) + Express ^4.18.2
Files:   3 analyzed | ~180 lines of code
Date:    2026-12-13
```

## Summary
CRITICAL: 4 | HIGH: 6 | MEDIUM: 3 | LOW: 4

| # | Severity | ID | Finding | Location |
|---|---|---|---|---|
| 1 | CRITICAL | AP-01 | Hardcoded Credentials | src/utils.js:2-5 |
| 2 | CRITICAL | AP-03 | God Class AppManager | src/AppManager.js:4-139 |
| 3 | CRITICAL | AP-05 | "Criptografia" caseira de senha / senha padrão | src/utils.js:17-23, src/AppManager.js:68, src/AppManager.js:18 |
| 4 | CRITICAL | AP-06 | Cartão completo e chave do gateway em log | src/AppManager.js:45 |
| 5 | HIGH | AP-07 | Regras de negócio dentro das rotas | src/AppManager.js:28-78, src/AppManager.js:80-129 |
| 6 | HIGH | AP-08 | Estado global mutável | src/utils.js:9-15, src/AppManager.js:59 |
| 7 | HIGH | AP-09 | Acoplamento forte sem DI | src/AppManager.js:7, src/app.js:8-10 |
| 8 | HIGH | AP-10 | Endpoints admin/destrutivos sem autenticação | src/AppManager.js:80, src/AppManager.js:131 |
| 9 | HIGH | AP-11 | Callback Hell | src/AppManager.js:37-77, src/AppManager.js:83-128 |
| 10 | HIGH | AP-12 | Sem transação / registros órfãos | src/AppManager.js:50-61, src/AppManager.js:131-136 |
| 11 | MEDIUM | AP-14 | Queries N+1 no relatório financeiro | src/AppManager.js:89-125 |
| 12 | MEDIUM | AP-16 | Erros ignorados / sem error handler | src/AppManager.js:57, src/AppManager.js:92-93, src/AppManager.js:104-106, src/AppManager.js:133-135 |
| 13 | MEDIUM | AP-17 | Validação de entrada insuficiente | src/AppManager.js:29-35 |
| 14 | LOW | AP-20 | Magic numbers/strings | src/AppManager.js:46, src/AppManager.js:108, src/utils.js:6, src/utils.js:19 |
| 15 | LOW | AP-21 | Nomenclatura ruim | src/AppManager.js:26, src/AppManager.js:29-33, src/utils.js:17 |
| 16 | LOW | AP-22 | Código morto | src/AppManager.js:2, src/utils.js:10, src/utils.js:25 |
| 17 | LOW | AP-23 | `console.log` como log | src/AppManager.js:45, src/utils.js:13, src/app.js:13 |

## Findings

### #1 [CRITICAL] Hardcoded Credentials (AP-01)
File(s): src/utils.js:2-5
Description: `dbUser: "admin_master"`, `dbPass: "senha_super_secreta_prod_123"`, `paymentGatewayKey: "pk_live_1234567890abcdef"` e `smtpUser` literais em um objeto `config` versionado.
Impact: Chave **live** do gateway de pagamento e senha de banco de produção expostas a quem lê o repositório.
Recommendation: `src/config/index.js` lendo `process.env`, `.env.example` sem valores — PB-01.

### #2 [CRITICAL] God Class — AppManager (AP-03)
File(s): src/AppManager.js:4-139
Description: A classe abre a conexão (linha 7), cria o schema e faz seed (10-23), registra todas as rotas (25-138) e implementa checkout, pagamento, auditoria, relatório e exclusão com SQL inline.
Impact: Nenhuma parte é testável isoladamente; qualquer alteração exige mexer na classe inteira.
Recommendation: Separar em `database/`, `models/`, `services/`, `controllers/`, `routes/` + composition root — PB-03.

### #3 [CRITICAL] Armazenamento inseguro de senha (AP-05)
File(s): src/utils.js:17-23, src/AppManager.js:68, src/AppManager.js:18
Description: `badCrypto` repete os 2 primeiros caracteres do base64 da senha 10.000 vezes e corta em 10 chars — o "hash" depende só do início da senha (colisões triviais, reversível). Usuário sem senha recebe `"123456"` (`badCrypto(p || "123456")`); o seed grava `'123'` em texto puro.
Impact: Senhas efetivamente desprotegidas; contas criadas no checkout têm senha conhecida.
Recommendation: `crypto.scryptSync` com salt aleatório + `timingSafeEqual`; senha obrigatória para novo usuário — PB-05.

### #4 [CRITICAL] Dados de cartão e chave do gateway em log (AP-06)
File(s): src/AppManager.js:45
Description: `console.log(\`Processando cartão ${cc} na chave ${config.paymentGatewayKey}\`)` imprime o PAN completo e a chave live.
Impact: Violação de PCI-DSS; qualquer acesso a logs vaza cartões e a credencial do gateway.
Recommendation: Logar apenas os 4 últimos dígitos e nunca a chave — PB-06.

### #5 [HIGH] Regras de negócio dentro das rotas (AP-07)
File(s): src/AppManager.js:28-78, src/AppManager.js:80-129
Description: O handler de checkout decide aprovação de pagamento (`cc.startsWith("4") ? "PAID" : "DENIED"`), cria usuário, matrícula, pagamento e log de auditoria; o handler do relatório calcula receita.
Impact: Regra de pagamento acoplada ao HTTP; impossível reutilizar ou testar o fluxo de checkout.
Recommendation: `CheckoutService`, `PaymentService` e `ReportService` — PB-07.

### #6 [HIGH] Estado global mutável (AP-08)
File(s): src/utils.js:9-15, src/AppManager.js:59
Description: `let globalCache = {}` e `let totalRevenue = 0` no escopo do módulo, exportados e mutados por `logAndCache` a cada checkout.
Impact: Vazamento de memória (cache cresce sem limite), estado compartilhado entre requisições e testes.
Recommendation: Cache como instância criada no composition root e injetada — PB-08.

### #7 [HIGH] Acoplamento forte sem injeção de dependência (AP-09)
File(s): src/AppManager.js:7, src/app.js:8-10
Description: `this.db = new sqlite3.Database(':memory:')` no construtor; `app.js` só consegue usar a implementação concreta.
Impact: Impossível trocar o banco (ex.: arquivo/teste) ou mockar dependências.
Recommendation: `createApp({ db })` recebendo a conexão criada em `database/connection.js` — PB-08.

### #8 [HIGH] Endpoints administrativos e destrutivos sem autenticação (AP-10)
File(s): src/AppManager.js:80, src/AppManager.js:131
Description: `GET /api/admin/financial-report` (nomes e valores pagos de todos os alunos) e `DELETE /api/users/:id` são públicos.
Impact: Exposição de dados financeiros/pessoais e exclusão de contas por qualquer cliente.
Recommendation: Middleware `requireAdmin` (header `X-Admin-Token` vs `ADMIN_TOKEN` do ambiente) — PB-04.

### #9 [HIGH] Callback Hell (AP-11)
File(s): src/AppManager.js:37-77, src/AppManager.js:83-128
Description: Checkout com 5 níveis de callbacks aninhados e `const self = this` (linha 26) para escapar de `function(){}`; o relatório sincroniza com contadores manuais `coursesPending--` / `enrPending--`.
Impact: Fluxo ilegível, erros perdidos, requisições que nunca respondem quando um callback falha.
Recommendation: Wrapper Promise do driver + `async/await` + `asyncHandler` — PB-09.

### #10 [HIGH] Escritas sem transação e integridade referencial quebrada (AP-12)
File(s): src/AppManager.js:50-61, src/AppManager.js:131-136
Description: Matrícula, pagamento e auditoria são inseridos em sequência sem transação; `DELETE FROM users` não remove matrículas/pagamentos — a própria resposta admite: "as matrículas e pagamentos ficaram sujos no banco".
Impact: Matrícula sem pagamento se a segunda escrita falhar; dados órfãos no relatório ("Unknown").
Recommendation: `db.transaction(...)` no checkout e exclusão em cascata dentro de transação — PB-10.

### #11 [MEDIUM] Queries N+1 no relatório financeiro (AP-14)
File(s): src/AppManager.js:89-125
Description: Para cada curso, `SELECT * FROM enrollments`; para cada matrícula, `SELECT ... FROM users` e `SELECT ... FROM payments` — 1 + C + 2E queries.
Impact: Latência cresce linearmente com matrículas.
Recommendation: Uma query com `LEFT JOIN` courses → enrollments → users → payments — PB-11.

### #12 [MEDIUM] Erros ignorados e ausência de error handler (AP-16)
File(s): src/AppManager.js:57, src/AppManager.js:92-93, src/AppManager.js:104-106, src/AppManager.js:133-135
Description: Callbacks recebem `err` e não o checam: no relatório, `enrollments.length` com `enrollments` indefinido derruba o processo; o DELETE responde 200 mesmo com erro; não existe middleware `(err, req, res, next)`.
Impact: Crash do servidor e respostas de sucesso falsas.
Recommendation: Exceções propagadas para `errorHandler` central — PB-12.

### #13 [MEDIUM] Validação de entrada insuficiente (AP-17)
File(s): src/AppManager.js:29-35
Description: Só checa presença de `usr`, `eml`, `c_id`, `card`; não valida formato de e-mail, tipo de `c_id`, formato do cartão, nem exige senha para usuário novo.
Impact: Dados inválidos persistidos; conta criada com senha padrão.
Recommendation: `validateCheckout` em `utils/validators.js` — PB-13.

### #14 [LOW] Magic numbers e strings (AP-20)
File(s): src/AppManager.js:46, src/AppManager.js:108, src/utils.js:6, src/utils.js:19
Description: Prefixo `"4"` decide aprovação, status `"PAID"`/`"DENIED"` literais, porta `3000`, `10000` iterações.
Impact: Regras implícitas e duplicáveis.
Recommendation: Constantes `PAYMENT_STATUS`, `APPROVED_CARD_PREFIX` — PB-16.

### #15 [LOW] Nomenclatura ruim (AP-21)
File(s): src/AppManager.js:26, src/AppManager.js:29-33, src/utils.js:17
Description: Variáveis `u`, `e`, `p`, `cid`, `cc`, `self`; função `badCrypto`; classe `AppManager`.
Impact: Leitura difícil. (Os campos do payload `usr/eml/pwd/c_id` fazem parte do contrato e serão mantidos.)
Recommendation: Desestruturar o payload para nomes internos claros — PB-16.

### #16 [LOW] Código morto (AP-22)
File(s): src/AppManager.js:2, src/utils.js:10, src/utils.js:25
Description: `totalRevenue` é importado e exportado mas nunca usado; `globalCache` só é escrito, nunca lido.
Impact: Ruído e falsa impressão de funcionalidade.
Recommendation: Remover — PB-17.

### #17 [LOW] `console.log` como log (AP-23)
File(s): src/AppManager.js:45, src/utils.js:13, src/app.js:13
Description: Logs sem nível nem padrão.
Impact: Difícil filtrar/observar em produção.
Recommendation: Logger simples injetado (`utils/logger.js`) — PB-12.

## Deprecated APIs
| API | Location | Modern replacement |
|---|---|---|
| Estilo de callbacks do driver `sqlite3` (legado, não formalmente deprecated) | src/AppManager.js:37-136 | Wrapper com Promises + `async/await` (coberto em #9) |

Nenhuma API formalmente deprecated de Node.js/Express 4 foi encontrada (`express.json()` já é usado no lugar de `body-parser`; não há `new Buffer`, `req.param()` ou `res.send(status, body)`).

## Architecture Notes
- Camadas atuais: `app.js` = bootstrap; `AppManager.js` = tudo; `utils.js` = config com segredos + cache global + hash caseiro.
- Banco em memória (`:memory:`) é mantido como default para preservar o comportamento, mas passa a ser configurável (`DB_PATH`).
- Estrutura MVC proposta:
```
src/server.js            (entry point)
src/app.js               (createApp — composition root)
src/config/index.js
src/database/connection.js
src/models/{user,course,enrollment,payment,auditLog}Model.js
src/services/{checkout,report,user}Service.js, paymentGateway.js
src/controllers/{checkout,report,user}Controller.js
src/routes/index.js
src/middlewares/{errorHandler,asyncHandler,requireAdmin}.js
src/utils/{errors,password,validators,logger}.js
```

```
================================
Total: 17 findings
================================

Phase 2 complete. Proceed with refactoring (Phase 3)? [y/n]
```
