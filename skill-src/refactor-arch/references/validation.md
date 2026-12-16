# Validação (Fase 3)

A refatoração só está concluída quando há **evidência executada** de que a aplicação sobe e de que todas as rotas do inventário da Fase 1 continuam respondendo.

## 1. Preparar ambiente (sem poluir o repositório)

| Stack | Comandos |
|---|---|
| Python | `python -m venv .venv && .venv/bin/pip install -r requirements.txt` (Windows: `.venv\Scripts\pip`) |
| Node | `npm install` |

Execute scripts auxiliares exigidos pelo README (ex.: `python seed.py`). Bancos de arquivo criados para teste (`*.db`) não devem ser commitados — confira o `.gitignore`.

## 2. Linha de base (antes de editar)

1. Suba a aplicação original em background e aguarde a porta responder.
2. Monte um arquivo de casos com **uma chamada por rota do inventário** (use payloads válidos tirados do código, README ou `api.http`; inclua também um caso de erro de validação por recurso quando houver).
3. Rode o smoke test, salve a saída e derrube o servidor.

Script de smoke test agnóstico (só stdlib do Python), salve fora do projeto ou em um diretório temporário:

```python
# smoke.py — uso: python smoke.py http://localhost:5000 cases.json
import json, sys, urllib.request, urllib.error
base, cases = sys.argv[1], json.load(open(sys.argv[2]))
failed = 0
for method, path, body, *rest in cases:
    headers = {"Content-Type": "application/json", **(rest[0] if rest else {})}
    data = json.dumps(body).encode() if body is not None else None
    req = urllib.request.Request(base + path, data=data, method=method, headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=10) as r: status = r.status
    except urllib.error.HTTPError as e: status = e.code
    except Exception as e: status = f"ERR {e}"
    ok = isinstance(status, int) and status < 500
    failed += not ok
    print(("✓" if ok else "✗"), method, path, "->", status)
print("FAILED" if failed else "ALL OK", f"({len(cases) - failed}/{len(cases)})")
```

Formato de `cases.json`:
```json
[["GET", "/produtos", null], ["POST", "/produtos", {"nome": "Teste", "preco": 10, "estoque": 1}]]
```

## 3. Depois da refatoração

1. **Boot:** suba pelo comando documentado (`python app.py`, `npm start`). Falha se houver exceção de import, erro de sintaxe ou porta não abrir em ~15 s.
2. **Smoke test:** rode os mesmos casos. Critérios:
   - nenhuma resposta 5xx ou erro de conexão;
   - o status de cada caso é igual ao da linha de base, **exceto** mudanças intencionais listadas em "Contract Changes" (ex.: endpoint admin agora 403 sem token);
   - spot-check do corpo: chaves de topo da resposta iguais às da linha de base.
3. **Regressão de anti-patterns:** repita as buscas do catálogo para os findings resolvidos, por exemplo:
   - SQL concatenado: `grep -nE "execute\(.*\+|\$\{.*\}.*(SELECT|INSERT|UPDATE|DELETE)" -r src`
   - segredos: `grep -nE "(secret|senha|password|key)\s*[=:]\s*['\"][^'\"]{4,}" -r src`
   - logs crus: `grep -n "print(\|console.log(" -r src` (o logger é aceitável)
   - deprecated: `grep -n "utcnow()\|query.get(" -r .`
4. Se algo falhar: corrija, e repita boot + smoke test. Não declare sucesso sem uma execução verde.
5. Derrube os servidores iniciados e apague artefatos temporários (bancos de teste, `.venv` se criado só para validar).

## 3.1 Rotas autenticadas

Se a refatoração passou a exigir autenticação (PB-04), o smoke test precisa:

1. Fazer login com um usuário comum e com um admin (do seed) e guardar os tokens.
2. Testar cada rota protegida **três vezes**:
   - sem token → 401;
   - com token de usuário comum → 403 nas rotas de admin, ou na ação proibida (ex.: `{"role": "admin"}`);
   - com o token adequado → o mesmo status de sucesso da linha de base.
3. Testar o escalonamento de papel, que precisa falhar: cadastro anônimo com `role: "admin"` → 403; usuário comum fazendo `PUT` em si mesmo com `role: "admin"` → 403; usuário comum fazendo `PUT` em outro usuário → 403.
4. Testar token adulterado ou forjado (ex.: o antigo `fake-jwt-token-1`) → 401.

O formato de `cases.json` aceita headers como quarto elemento: `["DELETE", "/users/3", null, {"Authorization": "Bearer <token>"}]`. Gere os tokens antes, chamando o login, e substitua no arquivo de casos.

## 4. Relato

Inclua no resumo final a contagem `N/N endpoints` e, se o usuário pedir, salve a saída do smoke test (ex.: `reports/logs/`).
