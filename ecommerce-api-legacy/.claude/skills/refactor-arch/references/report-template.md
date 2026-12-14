# Template do Relatório de Auditoria (Fase 2)

O relatório é impresso no terminal e, se solicitado, salvo como Markdown. Siga **exatamente** a estrutura abaixo. Partes entre `<>` são preenchidas; não remova seções (use "None" quando vazia).

## Regras de preenchimento

- **Ordem:** CRITICAL → HIGH → MEDIUM → LOW; dentro da mesma severidade, por ID do catálogo.
- **Numeração:** findings numerados sequencialmente (`#1`, `#2`…) após a ordenação.
- **File(s):** caminho relativo à raiz do projeto + linha (`models.py:28`) ou intervalo (`models.py:4-22`). Várias ocorrências separadas por vírgula. Linhas conferidas com leitura numerada.
- **Description:** cite a evidência literal curta (trecho de código entre crases).
- **Recommendation:** ação concreta + referência ao padrão do playbook (`PB-xx`).
- **Summary:** contagem real por severidade; `Total` = soma.
- Linguagem: títulos e rótulos em inglês (como no template), textos descritivos no idioma do usuário.

## Template

````markdown
================================
ARCHITECTURE AUDIT REPORT
================================
Project: <nome da pasta>
Stack:   <Linguagem> + <Framework versão>
Files:   <N> analyzed | ~<L> lines of code
Date:    <YYYY-MM-DD>

## Summary
CRITICAL: <n> | HIGH: <n> | MEDIUM: <n> | LOW: <n>

| # | Severity | ID | Finding | Location |
|---|---|---|---|---|
| 1 | CRITICAL | AP-02 | SQL Injection | models.py:28, models.py:47-50 |
| … | | | | |

## Findings

### #1 [CRITICAL] <Título do anti-pattern> (AP-xx)
File(s): <arquivo:linha[, arquivo:linha-linha]>
Description: <o que foi encontrado, com evidência `trecho`>
Impact: <consequência concreta para segurança/manutenção/performance>
Recommendation: <ação> — PB-xx

### #2 [HIGH] ...

## Deprecated APIs
| API | Location | Modern replacement |
|---|---|---|
| <api> | <arquivo:linha> | <substituto> |
<ou "None detected for <stack/versões>">

## Architecture Notes
- Camadas atuais: <o que existe e o que cada uma faz de fato>
- Estrutura MVC proposta (resumo): <árvore curta>

================================
Total: <N> findings
================================

Phase 2 complete. Proceed with refactoring (Phase 3)? [y/n]
````

## Exemplo de finding bem escrito

```markdown
### #2 [CRITICAL] SQL Injection (AP-02)
File(s): models.py:28, models.py:47-50, models.py:109-111, models.py:289-297
Description: Queries montadas por concatenação de entrada do usuário, ex.: `"SELECT * FROM usuarios WHERE email = '" + email + "' AND senha = '" + senha + "'"`.
Impact: Bypass de login com `' OR '1'='1`, leitura/alteração de qualquer tabela.
Recommendation: Usar placeholders `?` em todas as queries do model — PB-02.
```

## Exemplo de finding mal escrito (não faça)

```markdown
### [HIGH] Código ruim
File: models.py
Description: O código tem problemas de SQL.
```
(sem linha, sem evidência, sem ID, sem recomendação acionável)
