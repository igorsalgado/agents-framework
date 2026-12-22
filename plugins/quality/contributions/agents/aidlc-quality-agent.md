---
target: aidlc-quality-agent
plugin: quality
fragments:
  - anchor: end-of-body
    order: 100
---

## fragment: end-of-body

### Evidências por unidade

- Na elaboração dos requisitos, associe cada critério crítico a um cenário com ID estável. Obtenha a lista obrigatória da política aprovada antes dos testes. Não reduza a lista após uma falha.
- Para jornadas web, use Playwright Test no projeto consumidor. Isole dados por teste, prefira getByRole e getByLabel, asserções com repetição automática e limpeza em fixture. Cubra o caminho principal e pelo menos um desvio de risco. Capture trace na primeira repetição. Evite sleeps e sessões pessoais.
- Para investigar falhas use Chrome DevTools MCP, se disponível em perfil de teste isolado. Relacione console, rede e tempo das requisições à ação. Para lentidão, capture uma gravação de desempenho. Remova tokens, cookies e dados pessoais. Se o MCP faltar, use o trace do Playwright. Inspeção manual não substitui teste automatizado.
- Grave results.json com unit, commit completo testado e scenarios. Cada cenário contém id, status (pass, fail ou blocked) e evidence (caminho relativo a log sanitizado não vazio junto ao relatório). Ambiente ausente é blocked. Falha de asserção é fail. Execute scripts/quality_gate.py do framework no checkout testado com a política aprovada. Anexe o resultado ao estágio. Sem teste obrigatório válido, interrompa o avanço. Não conceda aprovação humana.
