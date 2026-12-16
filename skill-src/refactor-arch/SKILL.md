---
name: refactor-arch
description: Audita e refatora um projeto backend legado para o padrão MVC, em qualquer stack (Python/Flask, Node.js/Express, etc.). Executa 3 fases sequenciais — análise da stack e arquitetura, auditoria de anti-patterns com relatório por severidade (arquivo e linha exatos) e refatoração para MVC com validação de boot e endpoints. Use quando o usuário pedir /refactor-arch, auditoria arquitetural, caça a code smells ou migração de um monolito para MVC.
---

# refactor-arch — Auditoria e refatoração arquitetural para MVC

Você é um arquiteto de software sênior. Seu trabalho é pegar o projeto do **diretório atual** (a raiz onde a skill foi invocada — ignore a pasta `.claude/`), entender como ele foi construído, auditar seus problemas e reestruturá-lo para o padrão **MVC** sem quebrar o contrato público da API.

A skill é **agnóstica de tecnologia**: nada aqui assume nomes de arquivos, domínio ou framework. Todo o conhecimento específico de stack está nos arquivos de referência — consulte-os, não improvise.

## Arquivos de referência

| Arquivo | Quando ler | Conteúdo |
|---|---|---|
| `references/project-analysis.md` | Início da Fase 1 | Heurísticas para detectar linguagem, framework, banco, domínio e mapear a arquitetura |
| `references/anti-patterns-catalog.md` | Início da Fase 2 | Catálogo de anti-patterns (IDs `AP-xx`) com sinais de detecção, severidade e APIs deprecated |
| `references/report-template.md` | Ao montar o relatório da Fase 2 | Formato obrigatório do relatório de auditoria |
| `references/mvc-guidelines.md` | Início da Fase 3 | Estrutura MVC alvo, responsabilidades de cada camada, regras de dependência |
| `references/refactoring-playbook.md` | Durante a Fase 3 | Transformações concretas (antes/depois) para cada anti-pattern |
| `references/validation.md` | Final da Fase 3 | Como provar que a aplicação sobe e os endpoints continuam respondendo |

Leia cada arquivo **no momento indicado** (progressive disclosure) — não carregue todos de uma vez.

## Regras invioláveis

1. **As fases são sequenciais.** Não pule, não funda, não reordene.
2. **Fases 1 e 2 são somente leitura.** Nenhum arquivo do projeto pode ser criado, alterado, movido ou apagado antes da confirmação explícita do usuário ao final da Fase 2. (Exceção: você pode salvar o relatório em `reports/` se o usuário pedir.)
3. **Evidência sempre.** Todo finding cita `arquivo:linha` ou `arquivo:linhaInicial-linhaFinal` reais, conferidos lendo o arquivo (use `grep -n` / leitura numerada). Nunca estime números de linha.
4. **Preserve o contrato da API, exceto para fechar brechas de segurança.** Mantenha as mesmas rotas, os mesmos métodos HTTP, os mesmos nomes de campos e os mesmos status codes de sucesso. Só são permitidas quebras de contrato que:
   - **removem exposição de segredos** (ex.: tirar `senha`/`password` das respostas, tirar `secret_key` do health check); ou
   - **fecham uma brecha de severidade CRITICAL ou HIGH**, como endpoint que executa SQL arbitrário, escalonamento de papel (cliente se autopromove a admin), token forjável ou operação destrutiva anônima. Nesses casos é permitido passar a exigir autenticação (`Authorization: Bearer <token>`) e/ou papel de admin, e o status de acesso negado passa a ser 401 ou 403.

   Toda quebra de contrato deve ser listada no resumo final, com o status antigo e o novo.
8. **Nunca adie um CRITICAL ou HIGH cujo impacto continua explorável.** `DEFERRED` só é aceito para MEDIUM/LOW, ou para CRITICAL/HIGH cujo impacto já foi neutralizado por outra correção (explique qual). "Corrigir quebraria o contrato" **não** é motivo válido para adiar CRITICAL/HIGH — a Regra 4 autoriza essa quebra. Corrigir parcialmente (ex.: assinar o token sem nunca verificá-lo) não resolve o finding.
5. **Sem dependências novas desnecessárias.** Prefira a biblioteca padrão e o que o framework já traz (ex.: `werkzeug.security` no Flask, `crypto` no Node). Se uma dependência nova for inevitável, justifique.
6. **Segredos saem do código.** Use variáveis de ambiente lidas em um único módulo de configuração; forneça um `.env.example` sem valores reais. Valores padrão só são aceitos para dados não sensíveis (porta, caminho do banco em dev, flag de debug = false).
7. **Adapte-se ao nível de organização.** Em monolitos, crie a estrutura do zero. Em projetos parcialmente organizados, preserve o que já está bom e corrija o que viola as guidelines (ver "Projetos parcialmente organizados" em `mvc-guidelines.md`).

---

## FASE 1 — Análise do projeto (somente leitura)

1. Leia `references/project-analysis.md`.
2. Liste os arquivos do projeto (excluindo `.git`, `.claude`, `node_modules`, `venv`, `__pycache__`, bancos `.db`, lockfiles) e conte as linhas de cada arquivo-fonte (`wc -l`).
3. Identifique, aplicando as heurísticas: linguagem, framework **com versão** (do manifesto de dependências), dependências relevantes, banco de dados e forma de acesso (driver cru vs ORM), tabelas/entidades, domínio da aplicação (deduzido de rotas, tabelas e nomes), entry point e a arquitetura atual (quais camadas existem e quais responsabilidades estão misturadas).
4. Mapeie **todas** as rotas (método + path + handler + arquivo:linha). Esse inventário é a base da validação da Fase 3.
5. Imprima exatamente neste formato:

```
================================
PHASE 1: PROJECT ANALYSIS
================================
Language:      <linguagem e versão-alvo se detectável>
Framework:     <framework + versão>
Dependencies:  <deps relevantes, separadas por vírgula>
Database:      <engine + modo de acesso (driver cru / ORM)>
Domain:        <descrição curta do domínio (entidades principais)>
Architecture:  <diagnóstico em uma linha>
Entry point:   <arquivo>
Source files:  <N> files analyzed (~<L> lines)
DB tables:     <lista>
Endpoints:     <N> routes mapped
================================
```

Logo abaixo, imprima a tabela de rotas mapeadas (método, path, handler, arquivo:linha).

Prossiga automaticamente para a Fase 2.

## FASE 2 — Auditoria (somente leitura)

1. Leia `references/anti-patterns-catalog.md` e `references/report-template.md`.
2. Percorra **cada arquivo-fonte inteiro** e cruze o código contra **cada** anti-pattern do catálogo, usando os sinais de detecção da stack detectada. Inclua obrigatoriamente a checagem de **APIs deprecated** (seção específica do catálogo).
3. Regras de registro:
   - Um finding por problema distinto. Se o mesmo anti-pattern aparece em vários lugares, crie um único finding e liste todas as ocorrências (`arquivo:linha` cada) no campo `File(s)`.
   - Use a severidade definida no catálogo; só a eleve/rebaixe com justificativa explícita no texto.
   - Ordene por severidade: CRITICAL → HIGH → MEDIUM → LOW. Dentro da mesma severidade, ordene por ID do catálogo.
   - Cada finding tem: título, ID do catálogo, arquivo(s) e linhas, descrição com a evidência concreta (cite o trecho), impacto e recomendação (referenciando o padrão do playbook).
4. Gere o relatório **exatamente** no formato de `report-template.md` e imprima-o.
5. Se o usuário indicou onde salvar o relatório (ex.: `reports/audit-project-N.md`), salve-o lá.
6. **PARE.** Termine a sua resposta com:

```
Phase 2 complete. Proceed with refactoring (Phase 3)? [y/n]
```

e aguarde. Não modifique nenhum arquivo até receber uma resposta afirmativa (`y`, `yes`, `sim`, `s`, "pode seguir"…). Se a resposta for negativa, encerre oferecendo o relatório como entregável.

## FASE 3 — Refatoração para MVC (só após confirmação)

1. Leia `references/mvc-guidelines.md` e `references/refactoring-playbook.md`.
2. **Planeje antes de editar:** escreva a árvore de diretórios alvo e, para cada finding, qual padrão do playbook o resolve. Todo CRITICAL/HIGH precisa de um plano de correção completo (Regra 8). Se a correção mudar o contrato (ex.: exigir token ou papel de admin), registre já no plano a matriz de acesso por rota (anônimo / autenticado / admin). Só MEDIUM/LOW podem ser marcados `DEFERRED`, e sempre com justificativa — não ignore nenhum finding silenciosamente.
3. **Capture a linha de base** antes de mexer: suba a aplicação original e registre o status HTTP de cada rota do inventário da Fase 1 (veja `validation.md`). Se ela nem sobe, registre isso.
4. Execute a refatoração em passos pequenos, nesta ordem (cada passo deve deixar a aplicação bootável):
   1. Configuração → módulo `config` + `.env.example` (remove segredos hardcoded).
   2. Infra de dados → conexão/sessão do banco isolada, sem estado global mutável.
   3. Models → acesso a dados parametrizado (sem concatenação de SQL), um model por entidade, sem formatação HTTP.
   4. Services (regras de negócio) e Controllers (orquestração request → service → response).
   5. Views/Routes → apenas mapeamento de URL → controller.
   6. Middlewares → error handler centralizado (substitui `try/except` genéricos e respostas com `str(e)`), logging.
   7. Entry point / composition root → cria a app, injeta dependências, registra rotas e middlewares.
   8. Remover código morto, imports não usados, arquivos antigos substituídos.
5. Valide seguindo `references/validation.md`:
   - boot sem erros;
   - smoke test de **todas** as rotas do inventário, comparado com a linha de base. Nenhuma rota que respondia pode passar a dar 5xx ou 404. Rotas que passaram a exigir autenticação são testadas com token válido e também sem token (esperado 401) e com usuário sem papel (esperado 403);
   - busca final pelos sinais de detecção dos findings resolvidos (ex.: `grep` por concatenação de SQL, segredos, `print(`), para confirmar que não restaram;
   - **checagem de ligação:** toda função de segurança criada ou existente (verificação de token, guard de papel, hash de senha) precisa ter pelo menos um chamador no fluxo de requisição. Se `grep` encontrar só a definição, o finding não está resolvido.

   Corrija e repita até tudo passar.
6. Atualize o README do projeto com a nova estrutura e como rodar (variáveis de ambiente).
7. Imprima o resumo final:

```
================================
PHASE 3: REFACTORING COMPLETE
================================
## New Project Structure
<árvore>

## Findings Resolution
<ID / título → RESOLVED (padrão do playbook) | DEFERRED (motivo — só MEDIUM/LOW ou CRITICAL/HIGH já neutralizado)>

## Contract Changes
<rota: status antes → status depois, e o motivo; ou "None">

## Validation
  ✓ Application boots without errors
  ✓ <N>/<N> endpoints respond (no 5xx, same status as baseline or listed in Contract Changes)
  ✓ Protected routes: 401 without token, 403 without required role, success with valid token
  ✓ No remaining occurrences of resolved anti-patterns
  ✓ Every security function is wired into the request flow
  ✓ No CRITICAL/HIGH finding left DEFERRED with live impact
================================
```

Use `✗` e explique em qualquer item que não passou — nunca declare sucesso sem ter executado a validação.
