# Guidelines de Arquitetura MVC (Fase 3)

Em uma API HTTP não há templates HTML; o "V" do MVC é a **camada de apresentação**: o mapeamento de rotas (URL + método → controller) e a forma do JSON devolvido. Usamos MVC com uma camada de **services** para as regras de negócio (parte do "M" no MVC clássico), o que mantém models enxutos e controllers finos.

```
HTTP request
   │
   ▼
[Views/Routes] ── só mapeiam URL+método → função do controller
   │
   ▼
[Controllers] ── leem request, validam formato, chamam service, escolhem status, devolvem resposta
   │
   ▼
[Services] ──── regras de negócio, orquestração de vários models, transações, integrações (notificação, pagamento)
   │
   ▼
[Models] ────── entidades + acesso a dados (queries parametrizadas / ORM), serialização da entidade
   │
   ▼
[Database / Config] ── conexão, sessão, settings vindos do ambiente

[Middlewares] ── transversal: error handler central, logging, auth
[Composition root] ── cria a app, injeta dependências, registra rotas e middlewares
```

## Responsabilidades e proibições por camada

| Camada | Faz | NÃO faz |
|---|---|---|
| **Config** | Lê variáveis de ambiente, define defaults não sensíveis, expõe um objeto de settings | Ter segredos literais; ser alterada em runtime |
| **Database** | Cria conexão/engine/sessão, inicializa schema e seed de dev | Conter regras de negócio; ser variável global reatribuída |
| **Models** | Representar entidades; CRUD com SQL parametrizado ou ORM; `to_dict()` sem campos sensíveis; consultas agregadas eficientes (JOIN / GROUP BY) | Importar `request`/`req`/`res`; montar respostas HTTP; enviar e-mail; ler config de segredo |
| **Services** | Regras de negócio (cálculo de total, desconto, estoque, status, pagamento), transações multi-tabela, notificações, hashing de senha | Conhecer HTTP (status code, `jsonify`, `res`); concatenar SQL |
| **Controllers** | Extrair dados do request, validar formato (via validators), chamar o service, mapear resultado → status + JSON | Executar SQL; conter regras de negócio; capturar `Exception` genérica só para devolver `str(e)` |
| **Views / Routes** | Declarar rotas (Blueprint / `express.Router`) apontando para controllers | Ter lógica — cada rota é uma linha |
| **Middlewares** | Error handler central (exceções de domínio → status), logging, auth/admin guard | Regras de negócio |
| **Composition root** (`app.py` / `app.js`) | `create_app()`/`createApp()`: carrega config, inicia banco, instancia dependências, registra rotas e middlewares | Definir rotas inline; conter SQL |
| **Entry point** (`app.py` raiz / `server.js`) | Chamar o composition root e subir o servidor | Qualquer outra coisa |

### Regras de dependência
1. Dependências apontam **para baixo** (routes → controllers → services → models → database). Nunca o contrário.
2. Somente `config` lê o ambiente. Demais camadas recebem settings por parâmetro ou importam o objeto de settings.
3. Erros de domínio são **exceções tipadas** (`NotFoundError`, `ValidationError`, `ConflictError`, `BusinessRuleError`) lançadas por services e convertidas em HTTP **apenas** no error handler.
4. Nada de estado global mutável. Caches/conexões vivem em objetos criados no composition root (ou no contexto do framework, ex.: `flask.g`, `app.extensions`).

## Estrutura alvo — Python / Flask

```
<projeto>/
├── app.py                     # entry point fino: from src.app import create_app; app = create_app(); app.run(...)
├── requirements.txt
├── .env.example
└── src/
    ├── __init__.py
    ├── app.py                 # composition root: create_app()
    ├── config/
    │   └── settings.py        # Settings lidos de os.environ
    ├── database/
    │   └── connection.py      # get_db() por request (flask.g) + init_db/seed  | ou db = SQLAlchemy()
    ├── models/
    │   └── <entidade>_model.py
    ├── services/
    │   └── <dominio>_service.py
    ├── controllers/
    │   └── <dominio>_controller.py
    ├── views/                 # (ou routes/) Blueprints
    │   └── <dominio>_routes.py
    ├── middlewares/
    │   ├── error_handler.py
    │   └── auth.py            # se houver endpoints admin
    └── utils/
        ├── errors.py          # exceções de domínio
        └── validators.py
```

## Estrutura alvo — Node.js / Express

```
<projeto>/
├── package.json               # "start": "node src/server.js"
├── .env.example
└── src/
    ├── server.js              # entry point: createApp() + app.listen(config.port)
    ├── app.js                 # composition root: createApp({ db }) — express(), middlewares, rotas
    ├── config/
    │   └── index.js           # process.env → objeto congelado
    ├── database/
    │   └── connection.js      # abre o banco, wrapper Promise (run/get/all), schema + seed
    ├── models/
    │   └── <entidade>Model.js # classes/funções com SQL parametrizado, recebem db por construtor
    ├── services/
    │   └── <dominio>Service.js
    ├── controllers/
    │   └── <dominio>Controller.js
    ├── routes/                # views
    │   └── <dominio>Routes.js # express.Router()
    ├── middlewares/
    │   ├── errorHandler.js
    │   └── asyncHandler.js
    └── utils/
        └── errors.js
```

## Projetos parcialmente organizados

Quando o projeto já tem pastas `models/`, `routes/`, `services/`, `utils/`:

1. **Mantenha o layout de pastas existente** se ele já separa por camada (não mova tudo para `src/` só por estética — isso gera diff gigante sem ganho). Adicione as camadas que faltam: `config/`, `controllers/`, `middlewares/`.
2. **Rotas ficam finas:** extraia o corpo dos handlers para controllers; regras de negócio e queries agregadas vão para services/models.
3. **Use o que já existe:** se `utils/helpers.py` tem validadores e constantes não usados, passe a usá-los (ou mova para `utils/validators.py`) em vez de duplicar.
4. **Services órfãos:** se `services/` existe mas não é chamado, integre-o ao fluxo ou documente o motivo; tire configuração hardcoded dele.
5. **Models:** corrija serialização (sem senha), hashing de senha, APIs deprecated, e acrescente métodos de domínio (`is_overdue`) em vez de repetir lógica nas rotas.
6. **Scripts auxiliares** (ex.: `seed.py`) devem continuar funcionando com a nova estrutura.

## Contrato da API

- Rotas, métodos, nomes de campos do request e da resposta, e status de sucesso são preservados.
- Mensagens de erro podem ser padronizadas, mas mantenha a **chave** usada pelo projeto (`erro` vs `error`) e o status code.
- Quebras permitidas (sempre listadas no resumo da Fase 3, com status antes → depois):
  - remover campos sensíveis das respostas;
  - trocar um token falso por um token assinado no mesmo campo;
  - exigir `Authorization: Bearer <token>` (401 sem token) em rotas de escrita e em rotas que expõem dados de outros usuários;
  - exigir papel de admin (403) para definir `role`/`active`, excluir usuários e executar operações destrutivas ou de execução arbitrária.
- Fechar um finding CRITICAL/HIGH **não** é opcional por causa do contrato (Regra 8 do SKILL.md). Quebrar o contrato para isso é permitido, desde que documentado.

## Autenticação e autorização

- **Middleware** (`require_auth`, `require_admin`, `optional_auth`): lê `Authorization`, chama o serviço de autenticação para verificar o token e coloca o usuário em `g.current_user` (Flask) ou `req.user` (Express). Também responde 401/403.
- **Service:** aplica as regras de *quem pode o quê sobre qual recurso*, como dono x admin ou campos privilegiados. Recebe o usuário autenticado como parâmetro (`actor`) e nunca lê o request.
- **Controller:** repassa `g.current_user` ao service. Não decide permissão sozinho.
- **Routes:** declaram o guard de cada rota, de modo que a matriz de acesso fique visível num só lugar.
