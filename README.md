# Agents Framework v2

Esta distribuição complementa o [AI-DLC oficial](https://github.com/awslabs/aidlc-workflows). O motor seleciona etapas e especialistas, mantém o estado do projeto e conduz as aprovações. O framework acrescenta o contrato de evidências, testes de navegador e migração dos adaptadores locais. Para tarefas simples, responda diretamente.

## Preparar um projeto consumidor

1. Use Git e uma cópia limpa do projeto. Registre o SHA e preserve as configurações locais, inclusive arquivos ignorados. Comece sem credenciais e sem plugins. A versão de referência do [motor](https://github.com/awslabs/aidlc-workflows/releases/tag/v2.12.0) é 2.12.0.
2. Na raiz do projeto, execute `aidlc config --harness codex` e `aidlc doctor`. Confira o diff, os arquivos novos, permissões de rede, regras Git e hooks antes de confiar no projeto. Siga o [guia do Codex](https://awslabs.github.io/aidlc-workflows/guide/harnesses/codex-cli/) e rode `$aidlc --doctor` em nova sessão. Nunca copie a configuração de projeto inteira para o perfil global.
3. Inicie com `$aidlc bugfix Corrigir o defeito reproduzido pelo teste de regressão`. Para mudanças maiores use Feature ou Refactor. Retome a iniciativa existente, aceite o plano vigente explicitamente e reavalie mudanças de escopo. Não deduza aprovação de uma resposta técnica. Não autorize merge ou publicação pelo resultado dos testes.
4. Em Company Apps, inclua as [regras corporativas](docs/company-apps.md) nas instruções do consumidor. Para outros projetos, deixe o perfil inativo. Mantenha fatos de domínio e convenções no projeto. No diário pessoal registre apenas resumo e referência.

## Extensão opcional de QA

O [plugin](plugins/quality/.aidlc-plugin/plugin.json) acrescenta à persona oficial de qualidade instruções sobre Playwright, diagnóstico opcional via Chrome DevTools MCP e o formato local de evidências. Não inicia auxiliares nem depende de um modelo local. Para testar e construir a partir desta raiz em PowerShell, defina `$projeto` como caminho absoluto do consumidor configurado.

```powershell
aidlc plugin validate plugins/quality
aidlc plugin test plugins/quality --install $projeto --harness codex --json
aidlc plugin build codex plugins/quality/dist/codex --plugin-root plugins/quality
```

O teste compõe uma cópia. Exija grafo compilado, composição idempotente e zero descartes. O build injeta o hook oficial. Para ativação, distribua a saída pelo [mecanismo de plugins do ambiente](https://awslabs.github.io/aidlc-workflows/harness-engineering/10-authoring-a-plugin/), revise a confiança e verifique a persona em sessão nova. Após atualizar o motor, sincronize os plugins e repita o teste. Um build local não ativa o plugin.

## Verificação da entrega

No checkout limpo do produto, execute o validador desta distribuição com Python 3.11+ e Git. A política vem de uma revisão confiável e o relatório vem do executor de testes. Um exemplo de política é `{"unit":"U1","required":["smoke"]}`. O relatório abaixo requer um arquivo real `smoke.log` ao lado do JSON. Substitua o SHA ilustrativo pelo commit completo testado.

```json
{"unit":"U1","commit":"<git rev-parse HEAD>","scenarios":[
  {"id":"smoke","status":"pass","evidence":"smoke.log"}
]}
```

```powershell
python "$framework/scripts/quality_gate.py" --unit U1 --required policy.json --evidence results.json
```

Defina `$framework` como caminho da distribuição. Somente pass (0) libera o teste. Fail (1) e blocked (2) interrompem o avanço. Ausência de ambiente é blocked. O validador verifica consistência e existência de arquivos, não autentica logs nem detecta alterações locais sem commit. Use um checkout de CI isolado e não aceite uma política enfraquecida pelo próprio PR. Configure as verificações obrigatórias no repositório de destino.

## Validar esta distribuição

Em Windows, rode `python -B scripts/check_distribution.py`. Esse comando verifica os contratos do validador, dos adaptadores, do pacote e da versão de Whisper presente na branch. Em `tests/browser`, com Node 22+, execute `npm ci`, `npx playwright install chromium` e `npm test`. O exemplo isolado verifica cadastro válido, campo obrigatório e detecção de uma regressão deliberada. Os testes do produto continuam no projeto consumidor.

## Migração e reversão

- Antes de trocar uma instalação v1, preserve artefatos fora do Git. Execute `python scripts/migrate_adapters.py` na nova cópia. Revise as entradas MANUAL, incluindo as instruções globais, o caminho do Whisper e as regras de delegação. Evite duas orquestrações.
- Depois de revisar a simulação, use `python scripts/migrate_adapters.py --target DIRETORIO_V2 --apply --backup DIRETORIO_NOVO`. O destino deve ser estável e o backup deve ficar fora dele. Somente arquivos v1 conhecidos são elegíveis. Verifique Codex e Claude em novas sessões antes de aposentar os caminhos anteriores.
- Para reverter, desative a extensão, restaure a configuração anterior do consumidor e simule `python scripts/migrate_adapters.py --restore DIRETORIO_BACKUP`. Acrescente `--apply` após revisar. Se houver conflito com edição posterior, preserve a edição para revisão. Volte à revisão anterior por PR de reversão e verifique retomada, tickets e evidências.
- [Whisper](whisper/SKILL.md) e [carreira](talent-agent/agent.md) continuam independentes. Siga o comando de Whisper na branch instalada. A distribuição preserva o executor PowerShell em main e o Python em main-work.

## IDE

[Claude Code e Codex no painel do Zed](docs/zed.md)
