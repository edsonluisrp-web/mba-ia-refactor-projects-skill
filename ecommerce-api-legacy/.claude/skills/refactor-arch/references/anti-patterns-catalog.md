# Catálogo de Anti-Patterns (Fase 2)

Cada entrada tem: **ID**, **severidade padrão**, **o que é**, **sinais de detecção** (por stack, com padrões de busca acionáveis) e **padrão do playbook** que o corrige (`PB-xx` em `refactoring-playbook.md`).

## Escala de severidade

| Severidade | Critério |
|---|---|
| **CRITICAL** | Falha grave de arquitetura ou segurança: expõe dados sensíveis, permite injeção/execução arbitrária, ou viola completamente a separação de responsabilidades (God Class com banco + regra + roteamento). |
| **HIGH** | Forte violação de MVC/SOLID que dificulta muito manutenção e testes: regra de negócio pesada em controller/rota, acoplamento forte sem DI, estado global mutável, ausência de integridade transacional. |
| **MEDIUM** | Padronização, duplicação, performance moderada: N+1, tratamento de erro genérico, validação ausente/duplicada, APIs deprecated. |
| **LOW** | Legibilidade: nomes ruins, magic numbers, imports mortos, `print` como log, condicionais verbosas. |

> Como usar os sinais: rode as buscas sugeridas (`grep -nE`) e **leia o contexto** antes de registrar — um sinal é um indício, não uma prova. Registre a linha exata da ocorrência.

## Índice

| ID | Anti-pattern | Severidade | Playbook |
|---|---|---|---|
| AP-01 | Credenciais / segredos hardcoded | CRITICAL | PB-01 |
| AP-02 | SQL Injection (SQL montado por concatenação/interpolação) | CRITICAL | PB-02 |
| AP-03 | God Class / God File | CRITICAL | PB-03 |
| AP-04 | Endpoint de execução arbitrária ou destrutivo sem proteção | CRITICAL | PB-04 |
| AP-05 | Armazenamento inseguro de senha (texto puro, MD5/SHA1, "crypto caseira") | CRITICAL | PB-05 |
| AP-06 | Exposição de dados sensíveis em respostas ou logs | CRITICAL | PB-06 |
| AP-07 | Regra de negócio em controller/rota (Fat Controller) | HIGH | PB-07 |
| AP-08 | Estado global mutável | HIGH | PB-08 |
| AP-09 | Acoplamento forte sem injeção de dependência | HIGH | PB-08 |
| AP-10 | Autenticação ausente / falsa / não verificada e escalonamento de papel | HIGH | PB-04 |
| AP-11 | Callback Hell / Pyramid of Doom | HIGH | PB-09 |
| AP-12 | Escrita multi-etapa sem transação / integridade referencial quebrada | HIGH | PB-10 |
| AP-13 | Debug mode / configuração de produção insegura no código | HIGH | PB-01 |
| AP-14 | Queries N+1 | MEDIUM | PB-11 |
| AP-15 | Agregação ineficiente (N queries de contagem, contagem em memória) | MEDIUM | PB-11 |
| AP-16 | Tratamento de erro genérico / sem error handler central | MEDIUM | PB-12 |
| AP-17 | Validação de entrada ausente ou duplicada | MEDIUM | PB-13 |
| AP-18 | Duplicação de lógica / serialização (violação de DRY) | MEDIUM | PB-14 |
| AP-19 | Uso de APIs deprecated | MEDIUM | PB-15 |
| AP-20 | Magic numbers / magic strings | LOW | PB-16 |
| AP-21 | Nomenclatura ruim (abreviações crípticas) | LOW | PB-16 |
| AP-22 | Imports não usados / código morto | LOW | PB-17 |
| AP-23 | `print`/`console.log` como mecanismo de log | LOW | PB-12 |
| AP-24 | Condicionais verbosas / aninhamento desnecessário | LOW | PB-14 |

---

## CRITICAL

### AP-01 — Credenciais / segredos hardcoded
**O que é:** chaves, senhas, tokens, chaves de gateway de pagamento ou `SECRET_KEY` escritas em código-fonte versionado.
**Sinais de detecção:**
- Python: `grep -nE "(SECRET_KEY|PASSWORD|PASS|TOKEN|API_KEY|_key|password)\s*[\]=:]\s*['\"][^'\"]+['\"]" -r --include=*.py .`
- JS/TS: `grep -nE "(pass|secret|key|token|smtp|dbUser|dbPass)\w*\s*:\s*['\"][^'\"]+['\"]" -r src`
- Objetos `config = { ... }` com literais; `app.config['SECRET_KEY'] = '...'`; atributos `self.email_password = '...'`; prefixos `pk_live_`, `sk_live_`.
- Segredo repetido em respostas (ex.: health check retornando `secret_key`) → registre também AP-06.
**Por que importa:** qualquer pessoa com acesso ao repositório obtém o segredo; rotação exige deploy.
**Correção:** PB-01.

### AP-02 — SQL Injection
**O que é:** SQL construído concatenando ou interpolando entrada do usuário.
**Sinais de detecção:**
- Python: `grep -nE "execute\(\s*[\"'].*[\"']\s*\+|execute\(f[\"']|\" \+ str\(|' \+ \w+ \+ '|query \+= " -r --include=*.py .`
- JS: `` grep -nE "(run|get|all|query|exec)\(\s*[`\"'].*(\$\{|\" \+|' \+)" -r src ``
- `LIKE '%" + termo + "%'`, `WHERE id = " + str(id)`.
**Não é finding:** placeholders (`?`, `%s`, `:nome`, `$1`) ou ORM (`filter_by`, `.like(f'%{q}%')` do SQLAlchemy — o ORM parametriza o valor).
**Correção:** PB-02.

### AP-03 — God Class / God File
**O que é:** um único arquivo/classe concentra responsabilidades de várias camadas: roteamento + acesso a banco + regras de negócio + formatação de resposta + inicialização de schema, frequentemente para vários domínios.
**Sinais de detecção:**
- Classe com nome genérico (`AppManager`, `Manager`, `Helper`, `Main`) que cria conexão de banco, executa DDL e registra rotas (`setupRoutes(app)`).
- Arquivo com > ~300 linhas que contém funções para 3+ entidades diferentes e SQL inline.
- Arquivo de rotas/controller que importa o driver do banco **e** formata respostas HTTP **e** aplica regras de negócio.
- Contagem: `grep -c "def \|function \|=>" arquivo` alto + múltiplos domínios.
**Correção:** PB-03.

### AP-04 — Endpoint de execução arbitrária ou destrutivo sem proteção
**O que é:** rota que executa SQL/código enviado pelo cliente, ou que apaga/reseta dados, sem autenticação/autorização.
**Sinais de detecção:** rotas `/admin/*`, `/debug/*`, `/reset*`, `/query`, `/exec`; `cursor.execute(dados["sql"])`, `eval(`, `exec(`, `child_process.exec(req...)`; `DELETE FROM` sem `WHERE` disparado por rota sem checagem de credencial.
**Correção:** PB-04.

### AP-05 — Armazenamento inseguro de senha
**O que é:** senha salva em texto puro, com hash rápido sem salt (MD5, SHA1, SHA256 simples) ou "criptografia" caseira (base64, loops).
**Sinais de detecção:**
- `INSERT INTO usuarios (... senha ...)` recebendo o valor cru; `WHERE senha = '`
- `hashlib.md5(`, `hashlib.sha1(`, `createHash('md5')`, `createHash('sha1')`
- funções como `badCrypto`, `encrypt` usando `Buffer.from(pwd).toString('base64')`
- senha padrão quando o usuário não informa (`p || "123456"`)
**Correção:** PB-05.

### AP-06 — Exposição de dados sensíveis em respostas ou logs
**O que é:** senha/hash, segredos, dados de cartão ou detalhes internos devolvidos ao cliente ou impressos em log.
**Sinais de detecção:**
- Serializadores (`to_dict`, dicts montados à mão) incluindo `password`/`senha`/`pass`.
- `console.log(` / `print(` com número de cartão, senha, chave (`Processando cartão ${cc} na chave ${key}`).
- Health check / endpoints retornando `secret_key`, `db_path`, `debug`.
- Respostas de erro com `str(e)` / `err.message` / stack trace (vazam schema/SQL) — registre como AP-16 se for só esse caso.
**Correção:** PB-06.

---

## HIGH

### AP-07 — Regra de negócio em controller/rota (Fat Controller)
**O que é:** handlers HTTP que calculam totais, aplicam descontos, verificam estoque, processam pagamento, disparam notificações, montam relatórios — em vez de delegar a um service/model.
**Sinais de detecção:**
- Funções de rota com > ~40 linhas, laços de cálculo, faixas de desconto (`if faturamento > 10000`), regras de status.
- Rotas que chamam diretamente `db.session`, `cursor.execute`, `this.db.run`.
- "Notificações" (`print("ENVIANDO EMAIL")`) ou integrações externas chamadas dentro do handler.
- Em projetos com pasta `services/`: services existem mas as rotas não os usam.
**Correção:** PB-07.

### AP-08 — Estado global mutável
**O que é:** variáveis de módulo modificadas em runtime e compartilhadas entre requisições (conexão global, cache global, contadores).
**Sinais de detecção:** `global x` em Python; `let globalCache = {}` / `let totalRevenue = 0` no topo do módulo JS e exportados; conexão única `db_connection = None` reatribuída; listas de instância usadas como "banco" (`self.notifications = []`).
**Correção:** PB-08.

### AP-09 — Acoplamento forte sem injeção de dependência
**O que é:** camadas instanciam/importam diretamente suas dependências concretas (banco, serviços externos), impossibilitando teste isolado.
**Sinais de detecção:** controllers chamando `get_db()`/`sqlite3.connect`; classes criando `new sqlite3.Database(...)` no construtor; `import models` + `from database import get_db` em todas as camadas; serviço externo instanciado dentro da função de negócio.
**Correção:** PB-08.

### AP-10 — Autenticação ausente / falsa / não verificada e escalonamento de papel
**O que é:** o sistema não consegue dizer **quem** está chamando nem **o que** essa pessoa pode fazer. Aparece de quatro formas, e qualquer uma basta para registrar o finding:
1. **Autenticação ausente:** operações que alteram ou apagam dados, ou que expõem dados de todos os usuários, sem nenhuma checagem de credencial.
2. **Token falso:** "tokens" previsíveis ou forjáveis (`'fake-jwt-token-' + id`).
3. **Token emitido, mas nunca verificado:** existe uma função de verificação (`verify_token`, `jwt.decode`, `serializer.loads`, `jwt.verify`) que não tem nenhum chamador no fluxo de requisição. Assinar sem verificar não protege nada.
4. **Escalonamento de papel (mass assignment de privilégio):** o cliente envia `role`, `is_admin`, `active`, `tipo` etc. no payload de cadastro ou atualização, e o servidor grava o valor sem checar o papel de quem está chamando. Qualquer um se cadastra como `admin` ou se promove via `PUT`.

**Sinais de detecção:**
- Rotas de escrita (`POST`/`PUT`/`PATCH`/`DELETE`) e rotas `/admin/*`, `/users`, `/reports` sem decorator/middleware de auth (`@require_auth`, `login_required`, `requireAuth`, `passport.authenticate`).
- `token = '...' + str(user.id)` ou similar.
- **Função de verificação sem chamador:** `grep -rn "verify_token\|loads(\|jwt.decode\|jwt.verify" .` devolve só a definição.
- **Papel vindo do request:** `role = data.get('role'`, `user.role = data['role']`, `req.body.role`, `setattr(user, key, value)` em laço sobre o payload, validador que aceita `role` sem olhar o usuário autenticado.
- Leitura de `Authorization` inexistente: `grep -rn "Authorization\|Bearer" .` não acha nada num projeto que emite token.

**Correção:** PB-04 — completa, nas quatro frentes. A Regra 8 do SKILL.md proíbe marcar este finding como `DEFERRED` enquanto o impacto continuar explorável. Exigir token/papel é uma quebra de contrato **permitida** pela Regra 4.

### AP-11 — Callback Hell / Pyramid of Doom
**O que é:** callbacks aninhados 3+ níveis, com tratamento de erro repetido/omitido e contadores manuais para sincronizar (`pending--; if (pending === 0)`).
**Sinais de detecção (JS):** indentação crescente com `(err, row) => {` aninhados; `const self = this` para escapar de `function(){}`; erros ignorados (`(err) => {` sem checar `err`); variáveis `xxxPending`.
**Correção:** PB-09.

### AP-12 — Escrita multi-etapa sem transação / integridade referencial quebrada
**O que é:** operações que gravam em várias tabelas (pedido + itens + baixa de estoque; matrícula + pagamento) sem transação; exclusões que deixam registros órfãos.
**Sinais de detecção:** sequência de `INSERT`/`UPDATE` com um único `commit()` no fim sem `rollback` no erro; `DELETE FROM users` sem tratar tabelas filhas; respostas que admitem sujeira ("matrículas e pagamentos ficaram sujos"); ausência de `FOREIGN KEY`/`ON DELETE`.
**Correção:** PB-10.

### AP-13 — Debug mode / configuração insegura no código
**O que é:** `debug=True`, `DEBUG = True`, bind em `0.0.0.0` hardcoded, CORS liberado para tudo sem configuração.
**Sinais de detecção:** `app.run(debug=True`, `app.config["DEBUG"] = True`, `"ambiente": "producao"` junto com debug ligado; `CORS(app)` sem origins.
**Por que HIGH:** o debugger do Werkzeug permite execução de código remoto se exposto.
**Correção:** PB-01.

---

## MEDIUM

### AP-14 — Queries N+1
**O que é:** uma query para a lista + uma query por item (ou por item de item).
**Sinais de detecção:**
- Python cru: `cursor.execute` dentro de `for row in rows:`; `cursor2`, `cursor3`.
- ORM: `Model.query.get(x.fk_id)` / `filter_by(...)` dentro de laço; acesso a relationship lazy em laço (`len(u.tasks)` para cada usuário).
- JS: `db.get/all` dentro de `forEach`.
**Correção:** PB-11.

### AP-15 — Agregação ineficiente
**O que é:** várias queries `COUNT` quase idênticas (uma por status/prioridade) ou carregar todas as linhas para contar/filtrar em memória.
**Sinais de detecção:** 3+ linhas seguidas `Model.query.filter_by(status='x').count()`; `SELECT COUNT(*) ... WHERE status = 'a'`, `'b'`, `'c'`; `all_tasks = Task.query.all()` seguido de `for` com contador.
**Correção:** PB-11.

### AP-16 — Tratamento de erro genérico / sem error handler central
**O que é:** `try/except Exception` (ou `except:` nu) em cada handler devolvendo `str(e)`; erros engolidos; ausência de middleware/handler global.
**Sinais de detecção:** `except:` nu; `except Exception as e: return jsonify({"erro": str(e)}), 500` repetido; JS `if (err) return res.status(500).send(...)` repetido ou callbacks que ignoram `err`; nenhum `@app.errorhandler` / `app.use((err, req, res, next) => …)`.
**Correção:** PB-12.

### AP-17 — Validação de entrada ausente ou duplicada
**O que é:** payload usado sem checar tipo/formato (ex.: `dados.get` em `None`, comparação `priority < 1` com string), ou o mesmo bloco de validação copiado em criar/atualizar.
**Sinais de detecção:** `request.get_json()` seguido de `.get` sem checar `None`; blocos `if "x" not in dados` repetidos; listas de valores válidos repetidas; validadores existentes em `utils` não usados.
**Correção:** PB-13.

### AP-18 — Duplicação de lógica / serialização
**O que é:** o mesmo trecho (mapeamento linha → dict, cálculo de "atrasado", formatação) repetido em vários lugares.
**Sinais de detecção:** blocos idênticos `"id": row["id"], "nome": row["nome"], ...`; a mesma cadeia `if due_date < utcnow(): if status != 'done'...` em 3+ handlers; model já tem método (`is_overdue`, `to_dict`) que não é usado.
**Correção:** PB-14.

### AP-19 — Uso de APIs deprecated
**O que é:** chamadas a APIs marcadas como obsoletas na versão da linguagem/biblioteca usada, com substituto moderno.

| Stack | Deprecated / legado | Substituto moderno | Busca |
|---|---|---|---|
| Python ≥ 3.12 | `datetime.utcnow()`, `datetime.utcfromtimestamp()` | `datetime.now(timezone.utc)`, `datetime.fromtimestamp(ts, timezone.utc)` | `grep -n "utcnow\|utcfromtimestamp"` |
| SQLAlchemy 2.x / Flask-SQLAlchemy 3.x | `Model.query.get(id)` (legacy Query API) | `db.session.get(Model, id)` | `grep -n "query.get("` |
| SQLAlchemy 2.x | `session.query(Model)` / `Model.query` (legado) | `db.session.execute(db.select(Model))` / `db.paginate` | `grep -n "\.query\."` |
| Flask ≥ 2.3 | `@app.before_first_request`, `app.json_encoder`, `flask.__version__` | código no factory, `app.json` provider, `importlib.metadata.version` | `grep -n "before_first_request\|json_encoder"` |
| Python | `pkg_resources`, `distutils`, `imp` | `importlib.metadata`, `setuptools`, `importlib` | |
| Node.js | `new Buffer(x)` | `Buffer.from(x)` / `Buffer.alloc(n)` | `grep -n "new Buffer("` |
| Node.js | `url.parse()` | `new URL()` | |
| Node.js | `crypto.createCipher` | `crypto.createCipheriv` | |
| Node.js | `fs.exists` | `fs.existsSync` / `fs.promises.access` | |
| Express | `body-parser` separado | `express.json()` / `express.urlencoded()` | |
| Express 4→5 | `req.param()`, `res.send(status, body)`, `res.json(status, obj)`, `app.del()` | `req.params/query/body`, `res.status(s).send(b)`, `app.delete()` | |
| Node (estilo legado) | callbacks aninhados do driver `sqlite3` | wrapper com Promises + `async/await` (`util.promisify`) | ver AP-11 |

Registre a versão da lib detectada na Fase 1 para justificar. Se nenhuma API deprecated for encontrada, declare isso explicitamente no relatório (seção "Deprecated APIs").
**Correção:** PB-15.

---

## LOW

### AP-20 — Magic numbers / magic strings
**Sinais:** limites e faixas literais (`10000`, `0.1`, `5000`), listas de status/roles/categorias literais repetidas, prefixo de cartão `"4"` decidindo pagamento, portas e caminhos literais.
**Correção:** PB-16.

### AP-21 — Nomenclatura ruim
**Sinais:** variáveis de uma ou duas letras fora de laços curtos (`u`, `e`, `p`, `cc`, `cid`), campos de payload crípticos (`usr`, `eml`, `pwd`, `c_id`), nomes enganosos (`badCrypto`, `AppManager`, `utils` contendo config). Mantenha os nomes do **contrato** (campos do JSON) e renomeie só o interno.
**Correção:** PB-16.

### AP-22 — Imports não usados / código morto
**Sinais:** `import os, sys, json` sem uso; funções/constantes definidas e nunca referenciadas; exports nunca importados.
**Busca:** para cada nome importado, `grep -c "nome" arquivo` == 1.
**Correção:** PB-17.

### AP-23 — `print` / `console.log` como log
**Sinais:** `print(` / `console.log(` em código de aplicação para eventos e erros.
**Correção:** PB-12 (logger configurado).

### AP-24 — Condicionais verbosas
**Sinais:** `if cond: return True else: return False`; `if a: if b: if c:` aninhados que poderiam ser uma expressão.
**Correção:** PB-14.
