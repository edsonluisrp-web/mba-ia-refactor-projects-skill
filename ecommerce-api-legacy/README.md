# ecommerce-api-legacy

LMS API (com fluxo de checkout) em Node.js/Express — **refatorada para MVC** pela skill `refactor-arch` (relatório em `../reports/audit-project-2.md`).

## Como rodar

```bash
npm install
npm start                 # ou: npm run start:env (lê .env, Node >= 20.6)
```

A aplicação sobe em `http://localhost:3000`. Por padrão o banco SQLite é em memória (`DB_PATH=:memory:`) e carrega seeds no boot.

Exemplos de requisições estão em `api.http`. As rotas administrativas (`GET /api/admin/financial-report`, `DELETE /api/users/:id`) exigem o header `X-Admin-Token` igual à variável `ADMIN_TOKEN`; sem ela configurada, respondem 403.

### Variáveis de ambiente

Veja `.env.example`: `PORT`, `DB_PATH`, `PAYMENT_GATEWAY_KEY`, `SMTP_USER`, `ADMIN_TOKEN`, `LOG_LEVEL`.

## Estrutura

```
src/
├── server.js              # entry point (listen)
├── app.js                 # composition root (createApp)
├── config/index.js
├── database/connection.js # wrapper Promise do sqlite3, schema, seed, transações
├── models/                # user, course, enrollment, payment, auditLog
├── services/              # checkout, report, user, paymentGateway
├── controllers/           # checkout, report, user
├── routes/index.js        # views: mapeamento de rotas
├── middlewares/           # errorHandler, asyncHandler, requireAdmin
└── utils/                 # errors, password (scrypt), validators, logger, constants
```
