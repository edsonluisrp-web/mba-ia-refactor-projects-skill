# Playbook de Refatoração (Fase 3)

Cada padrão (`PB-xx`) resolve um ou mais anti-patterns do catálogo (`AP-xx`). Os exemplos mostram **antes → depois** em Python/Flask e Node/Express; para outras stacks, aplique a mesma ideia com os idioms equivalentes.

| PB | Transformação | Resolve |
|---|---|---|
| PB-01 | Extrair configuração para módulo + variáveis de ambiente | AP-01, AP-13 |
| PB-02 | Parametrizar queries | AP-02 |
| PB-03 | Decompor God Class em camadas MVC por domínio | AP-03 |
| PB-04 | Proteger endpoints administrativos / token assinado | AP-04, AP-10 |
| PB-05 | Hash de senha com algoritmo adequado | AP-05 |
| PB-06 | Serialização segura e logs sem dados sensíveis | AP-06 |
| PB-07 | Mover regra de negócio do controller para service | AP-07 |
| PB-08 | Injeção de dependência e fim do estado global | AP-08, AP-09 |
| PB-09 | Callbacks → async/await | AP-11 |
| PB-10 | Transação e integridade referencial | AP-12 |
| PB-11 | Eliminar N+1 / agregar no banco | AP-14, AP-15 |
| PB-12 | Error handler centralizado + logger | AP-16, AP-23 |
| PB-13 | Validação centralizada | AP-17 |
| PB-14 | DRY: métodos de domínio e serializadores únicos | AP-18, AP-24 |
| PB-15 | Substituir APIs deprecated | AP-19 |
| PB-16 | Constantes nomeadas e nomes expressivos | AP-20, AP-21 |
| PB-17 | Remover código morto | AP-22 |

---

## PB-01 — Extrair configuração para módulo + variáveis de ambiente

**Antes (Flask)**
```python
app = Flask(__name__)
app.config["SECRET_KEY"] = "minha-chave-super-secreta-123"
app.config["DEBUG"] = True
...
app.run(host="0.0.0.0", port=5000, debug=True)
```
**Depois**
```python
# src/config/settings.py
import os, secrets

def _bool(v, default=False):
    return default if v is None else v.strip().lower() in ("1", "true", "yes", "on")

class Settings:
    SECRET_KEY = os.environ.get("SECRET_KEY") or secrets.token_hex(32)  # efêmera em dev se ausente
    DEBUG = _bool(os.environ.get("FLASK_DEBUG"), False)
    HOST = os.environ.get("HOST", "127.0.0.1")
    PORT = int(os.environ.get("PORT", "5000"))
    DATABASE_PATH = os.environ.get("DATABASE_PATH", "loja.db")

settings = Settings()

# src/app.py
app.config.from_object(settings)
# app.py (raiz)
app.run(host=settings.HOST, port=settings.PORT, debug=settings.DEBUG)
```
**Antes (Node)**
```js
const config = { dbPass: "senha_super_secreta_prod_123", paymentGatewayKey: "pk_live_123", port: 3000 };
```
**Depois**
```js
// src/config/index.js
const config = Object.freeze({
  port: Number(process.env.PORT) || 3000,
  paymentGatewayKey: process.env.PAYMENT_GATEWAY_KEY || '',
  smtpUser: process.env.SMTP_USER || '',
});
module.exports = config;
```
Sempre crie `.env.example` listando as variáveis **sem valores reais**.

## PB-02 — Parametrizar queries

**Antes**
```python
cursor.execute("SELECT * FROM usuarios WHERE email = '" + email + "' AND senha = '" + senha + "'")
query += " AND (nome LIKE '%" + termo + "%')"
```
**Depois**
```python
cursor.execute("SELECT * FROM usuarios WHERE email = ?", (email,))
clauses, params = ["1=1"], []
if termo:
    clauses.append("(nome LIKE ? OR descricao LIKE ?)")
    params += [f"%{termo}%", f"%{termo}%"]
cursor.execute(f"SELECT * FROM produtos WHERE {' AND '.join(clauses)}", params)  # só placeholders são interpolados
```
**Node**
```js
// antes: db.get(`SELECT * FROM users WHERE email = '${email}'`)
const user = await db.get('SELECT id FROM users WHERE email = ?', [email]);
```

## PB-03 — Decompor God Class em camadas MVC por domínio

**Antes** (`AppManager.js`: conexão + DDL + rotas + regras + SQL)
```js
class AppManager {
  constructor() { this.db = new sqlite3.Database(':memory:'); }
  initDb() { this.db.run("CREATE TABLE users ..."); }
  setupRoutes(app) {
    app.post('/api/checkout', (req, res) => { /* 50 linhas de SQL + pagamento */ });
  }
}
```
**Depois**
```js
// src/database/connection.js   → abre banco, schema, seed, wrapper Promise
// src/models/userModel.js       → findByEmail, create, deleteById
// src/services/checkoutService.js → regras do checkout
// src/controllers/checkoutController.js
async checkout(req, res) {
  const result = await this.checkoutService.checkout(mapCheckoutRequest(req.body));
  res.status(200).json({ msg: 'Sucesso', enrollment_id: result.enrollmentId });
}
// src/routes/checkoutRoutes.js
router.post('/checkout', asyncHandler(controller.checkout));
// src/app.js → createApp({ db }) monta tudo
```
Para Python, o mesmo: `models.py` gigante → `src/models/produto_model.py`, `usuario_model.py`, `pedido_model.py`; regras → `src/services/*`; `controllers.py` → `src/controllers/*`; `app.add_url_rule` → `src/views/*_routes.py` (Blueprints).

## PB-04 — Proteger endpoints administrativos / token assinado

**Antes**
```python
@app.route("/admin/query", methods=["POST"])
def executar_query():
    cursor.execute(request.get_json()["sql"])
```
**Depois**
```python
# src/middlewares/auth.py
import hmac
from functools import wraps
from flask import request
from src.config.settings import settings
from src.utils.errors import ForbiddenError

def require_admin(fn):
    @wraps(fn)
    def wrapper(*args, **kwargs):
        token = request.headers.get("X-Admin-Token", "")
        if not settings.ADMIN_TOKEN or not hmac.compare_digest(token, settings.ADMIN_TOKEN):
            raise ForbiddenError("Acesso administrativo negado")
        return fn(*args, **kwargs)
    return wrapper
```
Endpoint de SQL arbitrário: além do guard, restrinja a **somente leitura** (aceitar apenas `SELECT`, uma única instrução) ou remova-o.

Token falso → token assinado (sem dependência nova no Flask):
```python
# antes: 'token': 'fake-jwt-token-' + str(user.id)
from itsdangerous import URLSafeTimedSerializer
serializer = URLSafeTimedSerializer(settings.SECRET_KEY, salt="auth")
token = serializer.dumps({"user_id": user.id})
```

## PB-05 — Hash de senha com algoritmo adequado

**Antes**
```python
self.password = hashlib.md5(pwd.encode()).hexdigest()
```
```js
function badCrypto(pwd) { let h=""; for (let i=0;i<10000;i++) h += Buffer.from(pwd).toString('base64').substring(0,2); return h.substring(0,10); }
```
**Depois (Python — werkzeug já vem com Flask)**
```python
from werkzeug.security import generate_password_hash, check_password_hash
self.password = generate_password_hash(pwd)
def check_password(self, pwd):
    return check_password_hash(self.password, pwd)
```
Se já houver hashes legados (ex.: MD5 de 32 hex) no banco, aceite-os uma vez e regrave com o novo algoritmo no login (rehash transparente).

**Depois (Node — `crypto` nativo)**
```js
const crypto = require('crypto');
function hashPassword(pwd) {
  const salt = crypto.randomBytes(16).toString('hex');
  return `${salt}:${crypto.scryptSync(pwd, salt, 64).toString('hex')}`;
}
function verifyPassword(pwd, stored) {
  const [salt, hash] = stored.split(':');
  return crypto.timingSafeEqual(Buffer.from(hash, 'hex'), crypto.scryptSync(pwd, salt, 64));
}
```
Nunca crie senha padrão (`p || "123456"`): exija o campo.

## PB-06 — Serialização segura e logs sem dados sensíveis

**Antes**
```python
def to_dict(self):
    return {'id': self.id, 'email': self.email, 'password': self.password}
```
```js
console.log(`Processando cartão ${cc} na chave ${config.paymentGatewayKey}`);
```
**Depois**
```python
def to_dict(self):
    return {'id': self.id, 'email': self.email, 'role': self.role}   # sem password
```
```js
logger.info(`Processando pagamento com cartão final ${card.slice(-4)}`);
```
Health checks retornam só status e contagens — nada de `secret_key`, `db_path`, `debug`.

## PB-07 — Mover regra de negócio do controller para service

**Antes (controller com regra, notificação e SQL)**
```python
def criar_pedido():
    dados = request.get_json()
    resultado = models.criar_pedido(dados["usuario_id"], dados["itens"])
    print("ENVIANDO EMAIL: Pedido ...")
    print("ENVIANDO SMS: ...")
    return jsonify({...}), 201
```
**Depois**
```python
# src/services/pedido_service.py
class PedidoService:
    def __init__(self, pedido_model, produto_model, notifier):
        self.pedidos, self.produtos, self.notifier = pedido_model, produto_model, notifier

    def criar_pedido(self, usuario_id, itens):
        total = 0
        for item in itens:
            produto = self.produtos.buscar_por_id(item["produto_id"])
            if produto is None:
                raise BusinessRuleError(f"Produto {item['produto_id']} não encontrado")
            if produto["estoque"] < item["quantidade"]:
                raise BusinessRuleError(f"Estoque insuficiente para {produto['nome']}")
            total += produto["preco"] * item["quantidade"]
        pedido_id = self.pedidos.criar(usuario_id, itens, total)   # transação no model (PB-10)
        self.notifier.pedido_criado(pedido_id, usuario_id)
        return {"pedido_id": pedido_id, "total": total}

# src/controllers/pedido_controller.py
def criar_pedido(self):
    dados = validate_pedido(request.get_json(silent=True))
    resultado = self.service.criar_pedido(dados["usuario_id"], dados["itens"])
    return jsonify({"dados": resultado, "sucesso": True, "mensagem": "Pedido criado com sucesso"}), 201
```
Regras de faixa (desconto, relatórios) idem: `RelatorioService.calcular_desconto(faturamento)` com constantes nomeadas.

## PB-08 — Injeção de dependência e fim do estado global

**Antes**
```python
db_connection = None
def get_db():
    global db_connection
    if db_connection is None:
        db_connection = sqlite3.connect("loja.db", check_same_thread=False)
    return db_connection
```
```js
let globalCache = {};
function logAndCache(key, data) { globalCache[key] = data; }
```
**Depois (Flask — conexão por request)**
```python
# src/database/connection.py
import sqlite3
from flask import current_app, g

def get_db():
    if "db" not in g:
        g.db = sqlite3.connect(current_app.config["DATABASE_PATH"])
        g.db.row_factory = sqlite3.Row
    return g.db

def close_db(_exc=None):
    db = g.pop("db", None)
    if db is not None:
        db.close()

def init_app(app):
    app.teardown_appcontext(close_db)
```
Models recebem a conexão por parâmetro/construtor; o composition root monta `Service(Model(get_db), ...)`.

**Depois (Node)**
```js
// src/app.js
function createApp({ db }) {
  const userModel = new UserModel(db);
  const cache = new Map();                       // instância, não global de módulo
  const checkoutService = new CheckoutService({ db, userModel, courseModel, cache });
  app.use('/api', checkoutRoutes(new CheckoutController(checkoutService)));
}
```

## PB-09 — Callbacks → async/await

**Antes**
```js
this.db.get("SELECT * FROM courses WHERE id = ?", [cid], (err, course) => {
  this.db.get("SELECT id FROM users WHERE email = ?", [e], (err, user) => {
    this.db.run("INSERT INTO enrollments ...", [userId, cid], function (err) {
      self.db.run("INSERT INTO payments ...", [...], function (err) { /* ... */ });
    });
  });
});
```
**Depois**
```js
// src/database/connection.js
const run = (sql, params = []) => new Promise((resolve, reject) =>
  raw.run(sql, params, function (err) { err ? reject(err) : resolve({ lastID: this.lastID, changes: this.changes }); }));
const get = (sql, params = []) => new Promise((res, rej) => raw.get(sql, params, (e, row) => e ? rej(e) : res(row)));
const all = (sql, params = []) => new Promise((res, rej) => raw.all(sql, params, (e, rows) => e ? rej(e) : res(rows)));

// src/services/checkoutService.js
async checkout({ name, email, password, courseId, card }) {
  const course = await this.courses.findActiveById(courseId);
  if (!course) throw new NotFoundError('Curso não encontrado');
  const user = (await this.users.findByEmail(email)) ?? (await this.users.create({ name, email, password }));
  ...
}
// src/middlewares/asyncHandler.js
module.exports = (fn) => (req, res, next) => Promise.resolve(fn(req, res, next)).catch(next);
```

## PB-10 — Transação e integridade referencial

**Antes**
```python
cursor.execute("INSERT INTO pedidos ...")
for item in itens:
    cursor.execute("INSERT INTO itens_pedido ...")
    cursor.execute("UPDATE produtos SET estoque = ...")
db.commit()           # falha no meio = pedido sem itens / estoque inconsistente
```
```js
this.db.run("DELETE FROM users WHERE id = ?", [id]);   // matrículas e pagamentos órfãos
```
**Depois**
```python
try:
    cursor.execute("INSERT INTO pedidos (usuario_id, status, total) VALUES (?, 'pendente', ?)", (usuario_id, total))
    pedido_id = cursor.lastrowid
    for item in itens:
        cursor.execute("INSERT INTO itens_pedido (...) VALUES (?, ?, ?, ?)", (...))
        cursor.execute("UPDATE produtos SET estoque = estoque - ? WHERE id = ? AND estoque >= ?", (...))
    db.commit()
except Exception:
    db.rollback()
    raise
```
```js
async deleteUser(id) {
  await this.db.transaction(async (tx) => {
    await tx.run('DELETE FROM payments WHERE enrollment_id IN (SELECT id FROM enrollments WHERE user_id = ?)', [id]);
    await tx.run('DELETE FROM enrollments WHERE user_id = ?', [id]);
    await tx.run('DELETE FROM users WHERE id = ?', [id]);
  });
}
```
No ORM: `cascade='all, delete-orphan'` no relationship ou deleção explícita dentro da mesma sessão.

## PB-11 — Eliminar N+1 / agregar no banco

**Antes**
```python
for row in pedidos:
    cursor2.execute("SELECT * FROM itens_pedido WHERE pedido_id = " + str(row["id"]))
    for item in cursor2.fetchall():
        cursor3.execute("SELECT nome FROM produtos WHERE id = " + str(item["produto_id"]))
```
**Depois**
```python
cursor.execute("""
    SELECT ip.pedido_id, ip.produto_id, ip.quantidade, ip.preco_unitario,
           COALESCE(p.nome, 'Desconhecido') AS produto_nome
    FROM itens_pedido ip LEFT JOIN produtos p ON p.id = ip.produto_id
    WHERE ip.pedido_id IN (SELECT id FROM pedidos WHERE usuario_id = ?)
""", (usuario_id,))
# agrupa em memória por pedido_id → 2 queries no total
```
**ORM (SQLAlchemy)**
```python
# antes: for t in Task.query.all(): User.query.get(t.user_id)
tasks = db.session.execute(
    db.select(Task).options(joinedload(Task.user), joinedload(Task.category))
).scalars().all()
```
**Agregação**
```python
# antes: 5 queries filter_by(status=...).count()
rows = db.session.execute(db.select(Task.status, func.count()).group_by(Task.status)).all()
counts = {status: n for status, n in rows}
```
```js
// antes: forEach(course) → all(enrollments) → get(user) → get(payment)
const rows = await db.all(`
  SELECT c.id AS course_id, c.title, u.name AS student, p.amount, p.status
  FROM courses c
  LEFT JOIN enrollments e ON e.course_id = c.id
  LEFT JOIN users u ON u.id = e.user_id
  LEFT JOIN payments p ON p.enrollment_id = e.id
  ORDER BY c.id, e.id`);
```

## PB-12 — Error handler centralizado + logger

**Antes**
```python
def listar_produtos():
    try:
        ...
    except Exception as e:
        print("ERRO: " + str(e))
        return jsonify({"erro": str(e)}), 500
```
**Depois**
```python
# src/utils/errors.py
class AppError(Exception):
    status_code = 400
    def __init__(self, message, status_code=None):
        super().__init__(message); self.message = message
        if status_code: self.status_code = status_code
class ValidationError(AppError): status_code = 400
class NotFoundError(AppError): status_code = 404
class ConflictError(AppError): status_code = 409

# src/middlewares/error_handler.py
import logging
from werkzeug.exceptions import HTTPException
logger = logging.getLogger(__name__)

def register_error_handlers(app, error_key="erro"):
    @app.errorhandler(AppError)
    def handle_app_error(err):
        return jsonify({error_key: err.message, "sucesso": False}), err.status_code
    @app.errorhandler(HTTPException)
    def handle_http(err):
        return jsonify({error_key: err.description}), err.code
    @app.errorhandler(Exception)
    def handle_unexpected(err):
        logger.exception("Erro não tratado")
        return jsonify({error_key: "Erro interno do servidor"}), 500   # sem str(e)

# controller fica sem try/except
def listar_produtos(self):
    return jsonify({"dados": self.service.listar(), "sucesso": True}), 200
```
**Node**
```js
// src/middlewares/errorHandler.js
module.exports = (logger) => (err, req, res, next) => {
  if (err instanceof AppError) return res.status(err.statusCode).send(err.message);
  logger.error(err);
  res.status(500).send('Erro interno');
};
// app.js — registrado por último
app.use(errorHandler(logger));
```
Troque `print`/`console.log` por `logging.getLogger(__name__)` / um logger simples injetado.

## PB-13 — Validação centralizada

**Antes** (copiado em criar e atualizar)
```python
if "nome" not in dados: return jsonify({"erro": "Nome é obrigatório"}), 400
if "preco" not in dados: return jsonify({"erro": "Preço é obrigatório"}), 400
if preco < 0: ...
```
**Depois**
```python
# src/utils/validators.py
def validate_produto(dados):
    if not isinstance(dados, dict) or not dados:
        raise ValidationError("Dados inválidos")
    for campo, msg in (("nome", "Nome é obrigatório"), ("preco", "Preço é obrigatório"), ("estoque", "Estoque é obrigatório")):
        if campo not in dados:
            raise ValidationError(msg)
    if not isinstance(dados["preco"], (int, float)) or dados["preco"] < 0:
        raise ValidationError("Preço não pode ser negativo")
    ...
    return {...}  # dados normalizados
```
Controllers chamam o validador uma vez; mantenha as mensagens originais para preservar o contrato.

## PB-14 — DRY: métodos de domínio e serializadores únicos

**Antes** (repetido em 4 rotas)
```python
if t.due_date:
    if t.due_date < datetime.utcnow():
        if t.status != 'done' and t.status != 'cancelled':
            task_data['overdue'] = True
        else:
            task_data['overdue'] = False
    else:
        task_data['overdue'] = False
else:
    task_data['overdue'] = False
```
**Depois**
```python
# models/task.py
def is_overdue(self, now=None):
    now = now or utcnow()
    return bool(self.due_date and self.due_date < now and self.status not in CLOSED_STATUSES)

def to_dict(self, include_overdue=False):
    data = {...}
    if include_overdue:
        data["overdue"] = self.is_overdue()
    return data
```
Mapeamento de linha → dict repetido: uma função `_row_to_produto(row)` no model.
Condicional verbosa: `return self.role == 'admin'` em vez de `if ...: return True else: return False`.

## PB-15 — Substituir APIs deprecated

```python
# antes
from datetime import datetime
created_at = datetime.utcnow()
task = Task.query.get(task_id)

# depois
from datetime import datetime, timezone
def utcnow():                      # naive UTC para manter compatibilidade com colunas DateTime sem tz do SQLite
    return datetime.now(timezone.utc).replace(tzinfo=None)
created_at = utcnow()
task = db.session.get(Task, task_id)
```
```js
// antes
const b = new Buffer(pwd);
app.use(bodyParser.json());
// depois
const b = Buffer.from(pwd);
app.use(express.json());
```
Em colunas `default=datetime.utcnow`, troque por `default=utcnow` (função, sem chamar).

## PB-16 — Constantes nomeadas e nomes expressivos

**Antes**
```python
if faturamento > 10000: desconto = faturamento * 0.1
elif faturamento > 5000: desconto = faturamento * 0.05
```
```js
let u = req.body.usr; let e = req.body.eml; let cc = req.body.card;
let status = cc.startsWith("4") ? "PAID" : "DENIED";
```
**Depois**
```python
DISCOUNT_TIERS = ((10_000, 0.10), (5_000, 0.05), (1_000, 0.02))   # (faturamento mínimo, taxa)
def calcular_desconto(faturamento):
    for minimo, taxa in DISCOUNT_TIERS:
        if faturamento > minimo:
            return faturamento * taxa
    return 0
```
```js
const APPROVED_CARD_PREFIX = '4'; // regra do gateway simulado
const { usr: name, eml: email, pwd: password, c_id: courseId, card } = req.body; // contrato preservado, nomes internos claros
```

## PB-17 — Remover código morto

**Antes**
```python
import os, sys, json, datetime   # só datetime é usado
from utils.helpers import format_date, calculate_percentage   # nunca usados
```
```js
module.exports = { config, logAndCache, badCrypto, globalCache, totalRevenue }; // totalRevenue nunca usado
```
**Depois**
```python
from datetime import datetime
```
Remova também arquivos antigos substituídos pela nova estrutura (ex.: `controllers.py`, `models.py`, `AppManager.js`, `utils.js`) depois que o boot e o smoke test passarem.
