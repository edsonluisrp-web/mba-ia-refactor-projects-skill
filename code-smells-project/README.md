# code-smells-project

API de E-commerce em Python/Flask — **refatorada para MVC** pela skill `refactor-arch` (relatório em `../reports/audit-project-1.md`).

## Como rodar

```bash
pip install -r requirements.txt
python app.py
```

A aplicação sobe em `http://127.0.0.1:5000`. O banco SQLite (`loja.db`) é criado automaticamente no primeiro boot com produtos e usuários de exemplo (senhas gravadas com hash).

### Variáveis de ambiente

Veja `.env.example`. As principais:

| Variável | Default | Uso |
|---|---|---|
| `SECRET_KEY` | chave efêmera | Chave da aplicação — defina em produção |
| `FLASK_DEBUG` | `false` | Debug do Flask |
| `HOST` / `PORT` | `127.0.0.1` / `5000` | Bind do servidor |
| `DATABASE_PATH` | `loja.db` | Arquivo SQLite |
| `ADMIN_TOKEN` | vazio | Exigido no header `X-Admin-Token` para `/admin/*` (vazio = desabilitado) |

## Estrutura

```
app.py                         # entry point
src/
├── app.py                     # composition root (create_app)
├── config/settings.py
├── database/connection.py     # conexão por request, schema, seed
├── models/                    # produto, usuario, pedido (SQL parametrizado)
├── services/                  # regras de negócio
├── controllers/               # request → service → response
├── views/routes.py            # mapeamento de rotas (Blueprint)
├── middlewares/               # error_handler, auth (admin)
└── utils/                     # errors, validators, constants
```
