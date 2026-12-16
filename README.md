# Desafio — Skill `refactor-arch`: Refatoração Arquitetural Automatizada

Skill para Claude Code que **analisa**, **audita** e **refatora para MVC** projetos backend legados, de forma agnóstica de tecnologia. Ela foi aplicada aos 3 projetos do repositório base (2× Python/Flask, 1× Node.js/Express).

| Entregável | Onde |
|---|---|
| Skill (fonte única) | [`skill-src/refactor-arch/`](skill-src/refactor-arch/) → instalada em `<projeto>/.claude/skills/refactor-arch/` pelo script `scripts/install-skill.*` |
| Relatórios da Fase 2 | [`reports/audit-project-1.md`](reports/audit-project-1.md), [`-2`](reports/audit-project-2.md), [`-3`](reports/audit-project-3.md) |
| Logs de validação (antes/depois) | [`reports/logs/`](reports/logs/) |
| Código refatorado | `code-smells-project/`, `ecommerce-api-legacy/`, `task-manager-api/` (um commit por projeto) |

---

## A) Análise Manual

Feita antes de escrever a skill, lendo os três projetos linha a linha. Os achados abaixo serviram de base para o catálogo de anti-patterns (os IDs `AP-xx` são do catálogo).

### Projeto 1 — `code-smells-project` (Python/Flask, e-commerce)

| # | Severidade | Problema | Local | Por que importa |
|---|---|---|---|---|
| 1 | CRITICAL | SQL Injection por concatenação em quase todas as queries (inclusive login e busca) | `models.py:28`, `models.py:109-111`, `models.py:289-297` | Bypass de login com `' OR '1'='1' --` e leitura/escrita arbitrária no banco |
| 2 | CRITICAL | `POST /admin/query` executa SQL vindo do request, sem autenticação; `/admin/reset-db` apaga tudo | `app.py:47-78` | Qualquer cliente anônimo destrói ou lê o banco inteiro |
| 3 | CRITICAL | `SECRET_KEY` hardcoded e devolvida no `/health`, junto com `db_path` e `debug` | `app.py:7`, `controllers.py:285-289` | Segredo exposto no repositório e na própria API |
| 4 | CRITICAL | Senhas em texto puro, e devolvidas em `GET /usuarios` | `models.py:122-131`, `models.py:79-86` | Vazamento direto das credenciais de todos os clientes |
| 5 | CRITICAL | God File: `models.py` mistura SQL, regras (estoque, desconto) e formatação de 4 domínios | `models.py:1-314` | Nada é testável isoladamente |
| 6 | HIGH | Conexão SQLite global compartilhada entre threads (`check_same_thread=False`) | `database.py:4-11` | Condições de corrida e transações misturadas |
| 7 | HIGH | Pedido grava pedido, itens e estoque sem transação | `models.py:133-169` | Falha no meio deixa estoque/pedido inconsistentes |
| 8 | MEDIUM | N+1: `cursor2`/`cursor3` dentro de laços na listagem de pedidos | `models.py:171-233` | 1 + P + I queries por chamada |
| 9 | MEDIUM | `except Exception: return {"erro": str(e)}, 500` em todos os handlers | `controllers.py` (16×) | Vaza detalhes internos; erro de validação vira 500 |
| 10 | LOW | Magic numbers nas faixas de desconto (`10000`, `0.1`…) | `models.py:257-262` | Regra de negócio escondida |
| 11 | LOW | `print` como log, inclusive com e-mail do usuário | `controllers.py:179-182` | Sem níveis e com PII em stdout |

### Projeto 2 — `ecommerce-api-legacy` (Node.js/Express, LMS com checkout)

| # | Severidade | Problema | Local | Por que importa |
|---|---|---|---|---|
| 1 | CRITICAL | Senha de banco e chave **live** do gateway de pagamento hardcoded | `src/utils.js:2-5` | Credenciais de produção no repositório |
| 2 | CRITICAL | Número completo do cartão e chave do gateway em `console.log` | `src/AppManager.js:45` | Violação de PCI-DSS |
| 3 | CRITICAL | God Class `AppManager`: conexão, DDL, seed, rotas, pagamento e relatório | `src/AppManager.js:4-139` | Monolito intestável |
| 4 | CRITICAL | "Hash" de senha caseiro (`badCrypto`) e senha padrão `123456` | `src/utils.js:17-23`, `src/AppManager.js:68` | Senhas efetivamente desprotegidas |
| 5 | HIGH | Callback hell com 5 níveis e contadores manuais `pending--` | `src/AppManager.js:37-77`, `83-128` | Erros perdidos, requisições que travam |
| 6 | HIGH | `DELETE /users/:id` deixa matrículas e pagamentos órfãos (a própria resposta admite) | `src/AppManager.js:131-136` | Integridade referencial quebrada |
| 7 | HIGH | Estado global mutável (`globalCache`, `totalRevenue`) | `src/utils.js:9-15` | Vazamento de memória e estado compartilhado |
| 8 | MEDIUM | N+1 no relatório financeiro (curso → matrículas → usuário + pagamento) | `src/AppManager.js:89-125` | 1 + C + 2E queries |
| 9 | MEDIUM | `err` ignorado nos callbacks (o relatório derruba o processo se der erro) | `src/AppManager.js:92-93`, `133-135` | Crash e sucesso falso |
| 10 | LOW | Nomes crípticos `u`, `e`, `p`, `cid`, `cc` | `src/AppManager.js:29-33` | Legibilidade |
| 11 | LOW | Código morto (`totalRevenue` nunca usado, cache nunca lido) | `src/utils.js:10`, `src/AppManager.js:2` | Ruído |

### Projeto 3 — `task-manager-api` (Python/Flask, Task Manager parcialmente organizado)

| # | Severidade | Problema | Local | Por que importa |
|---|---|---|---|---|
| 1 | CRITICAL | `SECRET_KEY` e senha SMTP hardcoded | `app.py:13`, `services/notification_service.py:7-10` | Segredos no repositório |
| 2 | CRITICAL | Senhas com MD5 sem salt | `models/user.py:27-32` | Quebradas por rainbow table em segundos |
| 3 | CRITICAL | `User.to_dict()` inclui o hash da senha (sai em `GET /users/<id>`, `POST /users` e no login) | `models/user.py:16-25` | Combinado ao MD5, expõe todas as senhas |
| 4 | HIGH | Rotas gordas (validação + regra + query + serialização); `services/` e `utils/` existem mas não são usados | `routes/*.py` | Camadas só no nome |
| 5 | HIGH | Token de login falso: `'fake-jwt-token-' + id` | `routes/user_routes.py:210` | Token forjável |
| 6 | MEDIUM | N+1 em `GET /tasks` (`User.query.get` e `Category.query.get` por task) | `routes/task_routes.py:41-57` | 1 + 2N queries |
| 7 | MEDIUM | APIs deprecated: `datetime.utcnow()` (22×) e `Query.get()` (16×) | vários | Warnings hoje, quebra amanhã |
| 8 | MEDIUM | Lógica de "atrasada" copiada 6× apesar de `Task.is_overdue()` existir | `routes/task_routes.py:30-39` etc. | Mudança de regra exige 6 edições |
| 9 | MEDIUM | `except:` nu em 12 lugares | `routes/*.py`, `utils/helpers.py` | Esconde a causa dos erros |
| 10 | LOW | Imports não usados (`os, sys, json, time`…) | `app.py:7`, `routes/task_routes.py:7` | Ruído |
| 11 | LOW | `p1`…`p5` e CRUD de categorias dentro do blueprint de relatórios | `routes/report_routes.py:24-28`, `157-223` | Navegação confusa |

---

## B) Construção da Skill

### Decisões de design

```
skill-src/refactor-arch/
├── SKILL.md                         # o "prompt": papel, regras invioláveis e as 3 fases
└── references/
    ├── project-analysis.md          # Fase 1 — heurísticas de stack, banco, domínio e arquitetura
    ├── anti-patterns-catalog.md     # Fase 2 — 24 anti-patterns (AP-01…AP-24) com sinais de detecção
    ├── report-template.md           # Fase 2 — formato obrigatório do relatório + exemplo bom/ruim
    ├── mvc-guidelines.md            # Fase 3 — camadas, proibições, regras de dependência, estrutura alvo
    ├── refactoring-playbook.md      # Fase 3 — 17 transformações (PB-01…PB-17) com antes/depois
    └── validation.md                # Fase 3 — linha de base, smoke test, busca de regressão
```

- **SKILL.md enxuto e procedural:** diz *o que* fazer em cada fase, em que ordem, com qual formato de saída. O *conhecimento* (o que é um anti-pattern, como transformá-lo) fica nas referências, lidas **só na fase em que são necessárias** (progressive disclosure), o que economiza contexto.
- **IDs cruzados:** cada anti-pattern `AP-xx` aponta para um padrão de correção `PB-xx`. O relatório da Fase 2 cita o `PB` recomendado, e a Fase 3 resolve finding a finding, marcando cada um como `RESOLVED` ou `DEFERRED`.
- **Regras invioláveis** no SKILL.md: Fases 1–2 somente leitura; parada obrigatória com `[y/n]`; toda evidência com `arquivo:linha` conferida; contrato da API preservado (só se aceitam quebras que fecham brechas de segurança, e todas são listadas); nenhuma dependência nova sem necessidade.
- **Validação baseada em linha de base:** antes de editar, a skill sobe a aplicação original e registra o status de cada rota. Depois compara: sucesso não é "não deu 500", é "manteve o status original". O script de smoke test usa só a stdlib do Python, então funciona para qualquer stack HTTP.

### Anti-patterns do catálogo e por quê

24 entradas, com severidades distribuídas: **6 CRITICAL** (segredos, SQL injection, God Class, endpoint de execução arbitrária, hash de senha fraco, exposição de dados), **7 HIGH** (fat controller, estado global, acoplamento sem DI, auth ausente/falsa, callback hell, falta de transação, debug em produção), **6 MEDIUM** (N+1, agregação ineficiente, erro genérico, validação, duplicação, **APIs deprecated**) e **5 LOW** (magic numbers, nomes, código morto, `print`, condicionais verbosas).

Os critérios para entrar no catálogo foram: (1) apareceu em pelo menos um projeto na análise manual, ou é a contrapartida direta em outra stack (ex.: callback hell é o "N+1 de legibilidade" do Node); e (2) dá para escrever um **sinal de detecção acionável**. Por exemplo, "query SQL dentro de `for`", "`cursor.execute(` + concatenação", "`def to_dict` contendo `password`", e não "código ruim". A seção de APIs deprecated traz uma tabela por stack (Python 3.12, SQLAlchemy 2, Flask 2.3+, Node, Express 4→5) com o substituto moderno.

### Como a skill ficou agnóstica de tecnologia

- O SKILL.md não menciona Flask, Express, nomes de arquivos nem domínios. Tudo o que é específico de stack está em tabelas nas referências, indexadas pela stack detectada na Fase 1.
- Os sinais de detecção vêm em pares Python/JS, e os exemplos do playbook mostram as duas linguagens.
- As guidelines definem a estrutura MVC alvo **por stack** e trazem uma seção própria para **projetos parcialmente organizados** (manter o layout, acrescentar só as camadas que faltam). Foi isso que fez o projeto 3 ganhar `config/`, `controllers/` e `middlewares/` sem ser movido inteiro para `src/`.
- A validação é por HTTP (smoke test genérico), não por ferramentas de teste da stack.

### Desafios encontrados e como resolvi

| Desafio | Solução |
|---|---|
| Preservar o contrato enquanto se corrigem falhas de segurança que *exigem* mudar a resposta (ex.: senha no JSON, `/admin/query`) | Regra 4 do SKILL.md: só são permitidas quebras que removem exposição de segredos ou fecham brecha CRITICAL/HIGH, e todas aparecem em "Contract Changes". Na primeira versão, a autenticação do projeto 3 ficou como `DEFERRED`; a revisão do professor mostrou que isso deixava um HIGH vivo. A skill ganhou a Regra 8 (ver "Correção após a revisão"). |
| Senhas já gravadas no formato antigo (texto puro / MD5) deixariam de funcionar após trocar o hash | Migração transparente: no primeiro login válido, o hash legado é verificado em tempo constante e regravado com scrypt. Testei contra o banco gerado pela versão original. |
| `datetime.now(timezone.utc)` (aware) comparado com valores *naive* já gravados no SQLite gera `TypeError` | Helper `utils/time.utcnow()` que devolve UTC *naive*, documentado no PB-15. |
| Transações em Node com uma única conexão SQLite compartilhada por requisições concorrentes | Wrapper com Promises e fila de transações em `database/connection.js`; testado com 30 checkouts paralelos (receitas batem exatamente). |
| Validação mais rígida mudaria status de casos da linha de base (ex.: cartão `"4111"` + curso inexistente deveria continuar 404) | A comparação com a linha de base acusou o problema; a regra do cartão foi ajustada para manter a ordem original das checagens. |
| As ferramentas remotas desta sessão não podem gravar em pastas `.claude/` | A fonte única da skill fica em `skill-src/refactor-arch/`, e `scripts/install-skill.ps1` / `.sh` copia para os 3 projetos (ver "Como Executar"). |

---

## C) Resultados

### Resumo das auditorias (Fase 2)

| Projeto | Stack detectada | Arquivos / linhas | CRITICAL | HIGH | MEDIUM | LOW | Total |
|---|---|---|---|---|---|---|---|
| 1 — code-smells-project | Python + Flask 3.1.1 | 4 / ~780 | 6 | 5 | 5 | 4 | **20** |
| 2 — ecommerce-api-legacy | Node.js + Express ^4.18.2 | 3 / ~180 | 4 | 6 | 3 | 4 | **17** |
| 3 — task-manager-api | Python + Flask 3.0.0 (SQLAlchemy) | 15 / ~1158 | 3 | 5 | 6 | 5 | **19** |

### Antes / depois

**Projeto 1** — monolito de 4 arquivos → `src/` em MVC
```
ANTES                         DEPOIS
app.py  (rotas + SQL admin)   app.py                       (entry point)
controllers.py                src/app.py                   (create_app — composition root)
models.py (God File)          src/config/settings.py
database.py (conexão global)  src/database/connection.py   (conexão por request)
                              src/models/{produto,usuario,pedido}_model.py
                              src/services/{produto,usuario,pedido,relatorio,admin,system,notification}_service.py
                              src/controllers/{produto,usuario,pedido,relatorio,system}_controller.py
                              src/views/routes.py          (Blueprint)
                              src/middlewares/{error_handler,auth}.py
                              src/utils/{errors,validators,constants}.py
```

**Projeto 2** — God Class → camadas
```
ANTES                         DEPOIS
src/app.js                    src/server.js                (entry point)
src/AppManager.js (tudo)      src/app.js                   (createApp — composition root)
src/utils.js (config+cache)   src/config/index.js
                              src/database/connection.js   (Promises + transações)
                              src/models/{user,course,enrollment,payment,auditLog}Model.js
                              src/services/{checkout,report,user}Service.js, paymentGateway.js
                              src/controllers/{checkout,report,user}Controller.js
                              src/routes/index.js
                              src/middlewares/{errorHandler,asyncHandler,requireAdmin}.js
                              src/utils/{errors,password,validators,logger,constants}.js
```

**Projeto 3** — layout mantido, camadas completadas
```
ANTES                                  DEPOIS
app.py (config literal, sem factory)   app.py (create_app + entry point)
—                                      config/settings.py
models/ (MD5, senha no to_dict)        models/ (scrypt, sem senha, is_overdue usado)
routes/ (tudo dentro das rotas)        routes/ (só mapeamento) + category_routes.py
services/ (não usado, com segredo)     services/{task,user,auth,category,report,notification}_service.py
—                                      controllers/{task,user,category,report}_controller.py
—                                      middlewares/error_handler.py
utils/helpers.py (não usado)           utils/{constants,errors,validators,time}.py
```

### Checklist de validação

| Item | P1 | P2 | P3 |
|---|---|---|---|
| **Fase 1** — Linguagem detectada corretamente | ✅ | ✅ | ✅ |
| Framework detectado corretamente | ✅ Flask 3.1.1 | ✅ Express ^4.18.2 | ✅ Flask 3.0.0 |
| Domínio descrito corretamente | ✅ E-commerce | ✅ LMS/checkout | ✅ Task Manager |
| Nº de arquivos condiz com a realidade | ✅ 4 | ✅ 3 | ✅ 15 |
| **Fase 2** — Relatório segue o template | ✅ | ✅ | ✅ |
| Cada finding tem arquivo e linhas exatos | ✅ | ✅ | ✅ |
| Ordenado CRITICAL → LOW | ✅ | ✅ | ✅ |
| Mínimo de 5 findings | ✅ 20 | ✅ 17 | ✅ 19 |
| APIs deprecated (se aplicável) | ✅ nenhuma | ✅ estilo legado | ✅ 38 ocorrências |
| Pausa e pede confirmação antes da Fase 3 | ✅ | ✅ | ✅ |
| **Fase 3** — Estrutura segue MVC | ✅ | ✅ | ✅ |
| Config extraída (sem hardcoded) | ✅ | ✅ | ✅ |
| Models abstraem dados | ✅ | ✅ | ✅ |
| Views/Routes separadas | ✅ | ✅ | ✅ |
| Controllers concentram o fluxo | ✅ | ✅ | ✅ |
| Error handling centralizado | ✅ | ✅ | ✅ |
| Entry point claro | ✅ `app.py` | ✅ `src/server.js` | ✅ `app.py` |
| Aplicação inicia sem erros | ✅ | ✅ | ✅ |
| Endpoints originais respondem | ✅ 29/29 | ✅ 12/12 | ✅ 26/26 (com token após a correção; 46/46 na validação de segurança) |

### Logs das aplicações rodando após a refatoração

Os logs completos (antes e depois) estão em [`reports/logs/`](reports/logs/). Trechos:

```
# Projeto 1 — python app.py
INFO [__main__] Servidor iniciado em http://127.0.0.1:5000
 * Debug mode: off
✓ GET    /produtos                 -> 200
✓ POST   /pedidos                  -> 201  {"dados":{"pedido_id":1,"total":6599.79},...}
✓ POST   /admin/query              -> 403  (sem X-Admin-Token)
✓ POST   /admin/query              -> 400  "Apenas uma única instrução SELECT é permitida" (DROP TABLE bloqueado)
✓ POST   /login  (' OR '1'='1' --) -> 401  (SQL injection fechada)
29 passed, 0 failed

# Projeto 2 — npm start
2026-12-13T21:03:45.466Z INFO LMS API rodando na porta 3000
INFO Processando pagamento de 497 com cartão final 4444
✓ POST   /api/checkout             -> 200  {"msg":"Sucesso","enrollment_id":2}
✓ GET    /api/admin/financial-report -> 200 (com X-Admin-Token)
✓ DELETE /api/users/1              -> 200  e o relatório seguinte não tem mais órfãos
12 passed, 0 failed
Concorrência: 30 checkouts paralelos → 20×200, 10×400; receitas 11×997 e 10×497 corretas

# Projeto 3 — python seed.py && python app.py  (PYTHONWARNINGS=error::DeprecationWarning) — antes da correção do AP-10
Seed concluído com sucesso!  3 usuários / 4 categorias / 10 tasks
✓ GET    /tasks/stats              -> 200  {"completion_rate":18.18,"overdue":2,...}  (idêntico à linha de base)
✓ POST   /login                    -> 200  {"token":"eyJ1c2VyX2lkIjoxfQ...."}  (token assinado)
26 passed, 0 failed
Banco legado (MD5): login 200 → hash migrado para scrypt:32768:8:1$...
```

### Execução real no Claude Code (`claude "/refactor-arch"`)

Skill invocada pelo Claude Code v2.1.346 nos projetos **originais** (cópia via `git worktree` do commit `a34c773`):

| Projeto | Fase 1 | Fase 2 (CRIT/HIGH/MED/LOW) | Pausou antes da Fase 3 | Prints |
|---|---|---|---|---|
| 1 — code-smells-project | ✅ Python / Flask 3.1.1 / e-commerce / 4 arquivos / 19 rotas | ✅ 22 achados (6/6/5/5) | ✅ nenhum arquivo alterado | [01](reports/screenshots/project-1-cli-01.png) · [02](reports/screenshots/project-1-cli-02.png) · [03](reports/screenshots/project-1-cli-03.png) · [04](reports/screenshots/project-1-cli-04.png) · [05](reports/screenshots/project-1-cli-05.png) · [06](reports/screenshots/project-1-cli-06.png) · [07](reports/screenshots/project-1-cli-07.png) · [08](reports/screenshots/project-1-cli-08.png) |
| 2 — ecommerce-api-legacy | ✅ Node.js / Express ^4.18.2 / LMS + checkout / 3 arquivos / 3 rotas | ✅ 20 achados (4/6/6/4), com a seção de APIs deprecated | ✅ nenhum arquivo alterado | [01](reports/screenshots/project-2-cli-01.png) · [02](reports/screenshots/project-2-cli-02.png) · [03](reports/screenshots/project-2-cli-03.png) · [04](reports/screenshots/project-2-cli-04.png) · [05](reports/screenshots/project-2-cli-05.png) · [06](reports/screenshots/project-2-cli-06.png) |
| 3 — task-manager-api | ✅ Python / Flask 3.0.0 / Task Manager / 15 arquivos / 22 rotas | ✅ 20 achados (3/6/6/5), com `utcnow` e `Query.get` deprecated | ✅ nenhum arquivo alterado | [01](reports/screenshots/project-3-cli-01.png) · [02](reports/screenshots/project-3-cli-02.png) · [03](reports/screenshots/project-3-cli-03.png) · [04](reports/screenshots/project-3-cli-04.png) · [05](reports/screenshots/project-3-cli-05.png) · [06](reports/screenshots/project-3-cli-06.png) · [07](reports/screenshots/project-3-cli-07.png) |

![Fase 1 no Claude Code](reports/screenshots/project-1-cli-01.png)
![Pausa da Fase 2](reports/screenshots/project-1-cli-07.png)

> Observação: a execução pelo CLI encontrou 22 achados contra 20 do relatório versionado (`reports/audit-project-1.md`). A diferença é esperada, porque o modelo não é determinístico; os 20 achados do relatório versionado estão todos entre os 22. Os extras foram AP-10 (autenticação ausente) e AP-24 (condicionais verbosas). No projeto 2 o CLI trouxe 20 achados contra 17 do relatório versionado; os 17 estão todos entre os 20, e os extras foram AP-15 (receita somada em memória), AP-18 (bloco de sincronização duplicado) e AP-19 (callbacks legados do `sqlite3` registrados como finding). No projeto 3 foram 20 contra 19; o extra foi AP-08 (lista `notifications` em memória e app criada no import).

### Correção após a revisão do professor (AP-10 no task-manager-api)

> **Retorno recebido:** "O relatório do task-manager-api marca como HIGH o escalonamento de papel (AP-10), mas POST /users e PUT /users/<id> ainda aceitam role: "admin" de qualquer cliente e o verify_token do auth_service.py nunca é chamado, com o README registrando o bloqueio como DEFERRED. Ajuste o PB-04 do playbook para incluir o bloqueio de papel e a verificação do token, faça a Fase 3 não adiar um HIGH cujo impacto continua vivo e rode a skill de novo."

**1. O que mudou na skill** (commit `fix(skill): ...`):

| Arquivo | Mudança |
|---|---|
| `SKILL.md` | **Regra 8:** nenhum CRITICAL/HIGH pode ficar `DEFERRED` enquanto o impacto continuar explorável; "quebraria o contrato" deixa de ser motivo. **Regra 4** passa a permitir exigir token/papel para fechar CRITICAL/HIGH. A Fase 3 ganhou matriz de acesso no plano, testes 401/403 e **checagem de ligação** (toda função de segurança precisa ter chamador). |
| `anti-patterns-catalog.md` | AP-10 cobre quatro formas: autenticação ausente, token falso, **token emitido e nunca verificado** e **escalonamento de papel**. Cada forma tem sinais de detecção (`grep` que só acha a definição de `verify_token`; `role` lido do payload). |
| `refactoring-playbook.md` | **PB-04 reescrito** em quatro partes obrigatórias: 4a token assinado, **4b verificação em toda rota protegida** (`require_auth`/`require_admin`/`optional_auth`), **4c bloqueio de `role`/`active` para não-admin** no service, 4d matriz de acesso. Inclui a checagem final. |
| `mvc-guidelines.md` / `validation.md` | Onde vive cada parte da autenticação (middleware x service) e smoke test autenticado: sem token → 401, sem papel → 403, token forjado → 401, tentativas de escalonamento → 403. |

**2. Skill executada de novo** no task-manager-api (`claude "/refactor-arch ..."`, Claude Code), sobre o código já refatorado:

- **Fase 2** ([relatório completo](reports/audit-project-3-rerun.md)): 10 achados (HIGH 2, MEDIUM 5, LOW 3). Os dois HIGH são exatamente os apontados na revisão: #1 AP-10 token nunca verificado, #2 AP-10 escalonamento de papel.
- **Fase 3**: os 10 achados `RESOLVED`, nenhum `DEFERRED`. Criou `middlewares/auth.py` e `services/access_policy.py`, ligou os guards em 18 rotas e passou `g.current_user` aos services. Também tirou as senhas fixas do `seed.py` (agora vêm de `SEED_*_PASSWORD`). Validação da própria skill: 68/68 casos, nenhum 5xx.
- Prints: [Fase 2 — 01](reports/screenshots/project-3-rerun-01.png) · [02](reports/screenshots/project-3-rerun-02.png) · [Fase 3 — estrutura](reports/screenshots/project-3-rerun-03.png) · [resolução](reports/screenshots/project-3-rerun-04.png) · [contrato e validação](reports/screenshots/project-3-rerun-05.png)

![Fase 3 — resolução dos achados](reports/screenshots/project-3-rerun-04.png)

**3. Validação independente** (fora da skill, ambiente limpo; [log completo](reports/logs/project-3-rerun-security_test.log)): **46/46 casos, nenhum 500 no log do servidor.**

| Cenário | Resultado |
|---|---|
| Cadastro anônimo com `role: "admin"` ou `"manager"` | 403 |
| Usuário comum: `PUT` em si mesmo com `role: "admin"`, alterando `active`, editando outro usuário ou trocando o e-mail do admin | 403 |
| Sem token, `fake-jwt-token-1`, token adulterado, header sem `Bearer` | 401 |
| Usuário comum listando/excluindo usuários ou vendo relatório de outro | 403 |
| Admin cria manager / promove usuário; usuário edita o próprio nome; cadastro anônimo sem `role` | 201 / 200 / 200 / 201 |
| Conta desativada pelo admin → token dela deixa de valer | 401 |
| Fluxo normal com token: as 23 rotas da linha de base | mesmos status de antes |
| Alguma resposta com `password` | nenhuma |

### Mudanças intencionais de contrato

| Projeto | Mudança | Motivo |
|---|---|---|
| 1 | `senha` removida de `/usuarios`; `secret_key`/`db_path`/`debug` removidos de `/health` | AP-06 |
| 1 | `/admin/*` exige `X-Admin-Token` (= `ADMIN_TOKEN`); `/admin/query` só aceita um `SELECT` | AP-04 |
| 1 | `PUT /pedidos/<id>/status` devolve 404 para pedido inexistente; cancelar devolve o estoque | Bug corrigido (a mensagem original prometia isso) |
| 2 | `/api/admin/financial-report` e `DELETE /api/users/:id` exigem `X-Admin-Token` | AP-10 |
| 2 | Novo usuário no checkout precisa de `pwd` (antes recebia `123456`); DELETE de usuário inexistente → 404 | AP-05 / AP-12 |
| 3 | `password` removido de todas as respostas; `token` agora é assinado (mesmo campo) | AP-06 / AP-10 |
| 3 | Entradas inválidas que antes davam 500 (ex.: `priority="x"`, `PUT /categories` sem corpo) agora dão 400 | AP-17 |
| 3 | Rotas de `/tasks`, escrita em `/categories`, `GET /users/<id>/tasks` e `GET /reports/summary` exigem `Authorization: Bearer <token>` (401 sem token) | AP-10 (correção após a revisão) |
| 3 | `GET/PUT /users/<id>` e `GET /reports/user/<id>`: só o próprio usuário ou admin (403 para outro usuário) | AP-10 |
| 3 | `GET /users` e `DELETE /users/<id>`: só admin | AP-10 |
| 3 | `POST /users` com `role` diferente de `user` e `PUT` com `role`/`active` exigem admin (antes 201/200, agora 403) | AP-10 — escalonamento de papel |

### Comportamento da skill em stacks diferentes

- **Monolito Python (P1):** a decomposição foi a maior (4 → 34 arquivos Python). O trabalho mais delicado foi manter as mensagens e status exatos dos validadores.
- **Node/Express (P2):** o anti-pattern dominante muda (callback hell e estado global no lugar de SQL injection, que já usava placeholders). O catálogo pegou isso porque os sinais de detecção são por stack. A seção de APIs deprecated reportou corretamente que **não há** API formalmente deprecated, só o estilo legado de callbacks, em vez de inventar um achado.
- **Flask parcialmente organizado (P3):** a regra "mantenha o layout se ele já separa por camada" evitou um diff gigante. A skill achou problemas que a organização aparente escondia: `services/` órfão, validadores não usados, N+1 via ORM e APIs deprecated em massa.

---

## D) Como Executar

### Pré-requisitos

- [Claude Code](https://docs.anthropic.com/en/docs/claude-code/overview) instalado e autenticado (`claude --version`)
- Python 3.10+ e pip (projetos 1 e 3); Node.js 20+ e npm (projeto 2)

### 1. Instalar a skill nos 3 projetos

A fonte única da skill está em `skill-src/refactor-arch/`. Copie-a para `.claude/skills/refactor-arch/` de cada projeto:

```powershell
# Windows (PowerShell), na raiz do repositório
powershell -ExecutionPolicy Bypass -File scripts\install-skill.ps1
```
```bash
# Linux/macOS
bash scripts/install-skill.sh
```

### 2. Executar a skill

```bash
cd code-smells-project   && claude "/refactor-arch"
cd ../ecommerce-api-legacy && claude "/refactor-arch"
cd ../task-manager-api   && claude "/refactor-arch"
```

A skill imprime a Fase 1, gera o relatório da Fase 2 e **para** em `Proceed with refactoring (Phase 3)? [y/n]`. Para salvar o relatório, peça na invocação, por exemplo: `claude "/refactor-arch e salve o relatório da fase 2 em ../reports/audit-project-1.md"`.

> Como o código deste repositório já está refatorado, para reproduzir do zero use uma cópia dos projetos originais: `git worktree add ../original a34c773` (commit com a skill e os projetos ainda sem refatoração), rode `scripts/install-skill.*` dentro dela e invoque a skill ali.

### 3. Validar que a refatoração funcionou

```bash
# Projeto 1
cd code-smells-project && pip install -r requirements.txt && python app.py
curl http://127.0.0.1:5000/health

# Projeto 2
cd ecommerce-api-legacy && npm install && npm start
curl -X POST http://localhost:3000/api/checkout -H "Content-Type: application/json" \
  -d '{"usr":"Ana","eml":"ana@x.com","pwd":"segredo","c_id":2,"card":"4111222233334444"}'

# Projeto 3
cd task-manager-api && pip install -r requirements.txt && python seed.py && python app.py
# rotas protegidas exigem token (senhas do seed: SEED_*_PASSWORD ou as geradas pelo seed.py)
curl -X POST http://127.0.0.1:5000/login -H "Content-Type: application/json" -d '{"email":"maria@email.com","password":"<senha>"}'
curl http://127.0.0.1:5000/tasks/stats -H "Authorization: Bearer <token>"
```

As rotas administrativas precisam de `ADMIN_TOKEN` definido no ambiente e do header `X-Admin-Token`. Cada projeto tem um `.env.example` com todas as variáveis.
