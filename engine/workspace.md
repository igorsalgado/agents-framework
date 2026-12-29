# Fluxo no workspace

Vale quando a sessão abre na pasta que reúne os projetos. O estado do AI-DLC fica nela, um por computador. Os projetos têm só um ponteiro.

## Entrada

A pessoa envia o link do Monday, o número do ticket ou vários deles. Um ticket novo não tem nenhum arquivo local, e isso é o normal.

1. Rode `python -B "<framework>/scripts/ticket.py" <links ou números>`. Ele mostra se já existe iniciativa, branch, análise de backlog ou histórico antigo do ticket.
2. Se houver iniciativa, retome-a. Se não houver, leia o item no Monday, com atualizações e anexos. Ele é a fonte do pedido. O Monday é só leitura: não comente, não mude status e não crie itens sem pedido explícito. Se não conseguir acessá-lo, avise e peça o texto do ticket. Não deduza o conteúdo.
3. Identifique os projetos afetados pelo conteúdo e pelo código. Pergunte apenas se não der para concluir.
4. Leia o contexto de cada projeto em `<projeto>/.kiro/steering/`: sempre `product.md`, `tech.md` e `structure.md`, e os demais quando o assunto pedir. Vale para qualquer cliente. Se a pasta não existir, use o README e o código.
5. Antes de revisar código, preparar PRs ou planejar a entrega, leia as regras aplicáveis do time em `<framework>/local/`, se existir. O fluxo local de entrega fica em `local/delivery-workflow.md`; a régua de revisão, em `local/team-review-lens.md`, quando esses arquivos existirem.

O pedido define o caminho. Pergunta ou análise não altera produto nem abre iniciativa. Só o link, sem instrução, é um ticket para desenvolver: comece pela análise e pare no primeiro aceite.

## Ticket para desenvolver

1. Crie a iniciativa com o número no nome, os projetos afetados e a trava rígida: `--label "<número> <resumo>" --repos <projeto,...> --guard-policy strict`. Inclua no pedido o link e o conteúdo do ticket.
2. Uma sessão nova pode abrir com a iniciativa de outro ticket ativa. Confira o número antes de continuar e, se for outro, troque ou crie a correta. Nunca grave o trabalho de um ticket na iniciativa de outro. Cada conversa cuida de um só ticket: para trabalhar em outro ao mesmo tempo, abra outra sessão.
3. Um ticket é uma iniciativa, mesmo quando envolve vários projetos. Tickets simultâneos no mesmo projeto usam worktrees criadas dentro da pasta do workspace, como `<workspace>/<projeto>-<número>`, e `--repos` recebe o nome dessa pasta. Uma worktree fora do workspace teria um estado separado.
4. A iniciativa, em `aidlc/` na pasta do workspace, é o único registro: requisitos, perguntas, plano, aceite, testes e evidências. Não crie `ticket.md`, `review.md`, `action.md`, `pr-ticket.md` nem `review-pr.md`.
5. Sem aceite do plano, o produto não é editado.
6. O texto do PR é escrito a partir da iniciativa, quando a pessoa pedir.

Tickets da metodologia antiga têm uma pasta em `<projeto>/.vscode/.ticket/<número>/`. Use-a só como histórico: leia se o ticket for retomado, não complete os arquivos que faltam e nunca apague.

## Revisão e entrega do ticket

O desenvolvimento segue para revisão dos devs, validação em ambiente de desenvolvimento e homologação pelo QA. As branches, os comandos e os ambientes concretos são definidos nas regras locais do time e no contexto do projeto.

1. **Desenvolver e testar localmente.** Após o aceite do plano, implemente o ticket e registre os cenários executados, resultados, limitações e critérios de aceite ainda pendentes na iniciativa.
2. **Abrir o PR para revisão.** Quando solicitado, prepare o PR a partir da iniciativa, com o ticket, escopo entregue e evidências. Confirme a base conforme o fluxo do time. Abrir um PR não autoriza seu merge.
3. **Aguardar aprovação dos devs.** A aprovação de Build and Test no AI-DLC e a revisão feita pelo agente não substituem o aceite dos revisores humanos. Mudanças posteriores precisam ser consideradas na revisão e nos testes.
4. **Preparar os ambientes de validação.** Depois da aprovação dos devs e com autorização para a ação, use o procedimento local de entrega. Confira o efeito do comando antes de executá-lo: criar branches ou PRs de ambiente não comprova merge, execução bem-sucedida do pipeline ou disponibilidade da versão.
5. **Testar em desenvolvimento.** Confirme a versão disponível e execute os cenários do ticket no ambiente. Registre versão ou commit, ambiente, resultado e evidências. Testes locais não valem como teste nesse ambiente.
6. **Encaminhar para homologação.** Com a validação em desenvolvimento concluída e a versão disponível em homologação, prepare o roteiro, os resultados e as pendências para o QA. Encaminhar não significa homologar: registre o resultado do QA quando ele existir. Publicar comentários ou mudar o Monday exige pedido explícito.

Produção é uma decisão posterior e separada. Um PR com base na branch de produção pode ser usado para revisão sem ser integrado naquele momento. O histórico de PRs e a ausência de um gate de ambiente no GitHub não dispensam a revisão, os testes nem a homologação acordados. Se o merge disparar publicação automática, informe esse efeito antes da decisão de merge.

Na iniciativa, diferencie **implementado e testado localmente**, **aguardando revisão dos devs**, **aguardando publicação no ambiente**, **validado em desenvolvimento**, **aguardando QA**, **homologado** e **publicado em produção**, conforme as evidências disponíveis. São situações da entrega, não novas etapas ou alterações manuais do estado do motor. Etapas de implantação puladas ou um ciclo AI-DLC concluído não comprovam entrega em ambiente nem homologação.

## Cerimônia de backlog

Entrada com um ou mais tickets para analisar ou estimar. É só leitura do produto e não abre iniciativa.

1. Trate cada ticket em separado. Uma falha em um deles não interrompe os outros.
2. Grave em `tickets-backlog/<número>.md` o pedido e em `tickets-backlog/review-<número>.md` a análise.
3. A análise responde: o que se pede e o que falta esclarecer, projetos e arquivos afetados, dependências entre projetos, riscos, critérios de aceite, tamanho relativo com justificativa e perguntas para a reunião. Separe o que foi visto no código do que é hipótese.
4. No chat, entregue uma tabela curta com ticket, projetos, tamanho, risco principal e dúvida que impede a estimativa.
5. Quando o ticket entrar em desenvolvimento, use essa análise como ponto de partida da iniciativa.

## Revisão de PR

Com um link de PR, revise contra a base real dele e grave em `<projeto>/.vscode/.review/pr-<número>.md`. Não altere o código nem publique comentários sem pedido.

## Limites

- `.vscode/.ticket`, `.vscode/.review`, `tickets-backlog` e `aidlc/` não vão para o Git.
- Commit, push, PR, merge e publicação dependem de pedido explícito.
