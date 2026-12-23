# Fluxo no workspace

Vale quando a sessão abre na pasta que reúne os projetos. O estado do AI-DLC fica nela, um por computador. Os projetos têm só um ponteiro.

## Entrada

A pessoa envia o link do Monday, o número do ticket ou vários deles. Um ticket novo não tem nenhum arquivo local, e isso é o normal.

1. Rode `python -B "<framework>/scripts/ticket.py" <links ou números>`. Ele mostra se já existe iniciativa, branch, análise de backlog ou histórico antigo do ticket.
2. Se houver iniciativa, retome-a. Se não houver, leia o item no Monday, com atualizações e anexos. Ele é a fonte do pedido. O Monday é só leitura: não comente, não mude status e não crie itens sem pedido explícito. Se não conseguir acessá-lo, avise e peça o texto do ticket. Não deduza o conteúdo.
3. Identifique os projetos afetados pelo conteúdo e pelo código. Pergunte apenas se não der para concluir.
4. Leia o contexto de cada projeto em `<projeto>/.kiro/steering/`: sempre `product.md`, `tech.md` e `structure.md`, e os demais quando o assunto pedir. Vale para qualquer cliente. Se a pasta não existir, use o README e o código.
5. Antes de revisar código, leia a régua do time em `<framework>/local/`, se existir.

O pedido define o caminho. Pergunta ou análise não altera produto nem abre iniciativa. Só o link, sem instrução, é um ticket para desenvolver: comece pela análise e pare no primeiro aceite.

## Ticket para desenvolver

1. Crie a iniciativa com o número no nome, os projetos afetados e a trava rígida: `--label "<número> <resumo>" --repos <projeto,...> --guard-policy strict`. Inclua no pedido o link e o conteúdo do ticket.
2. Uma sessão nova pode abrir com a iniciativa de outro ticket ativa. Confira o número antes de continuar e, se for outro, troque ou crie a correta. Nunca grave o trabalho de um ticket na iniciativa de outro. Cada conversa cuida de um só ticket: para trabalhar em outro ao mesmo tempo, abra outra sessão.
3. Um ticket é uma iniciativa, mesmo quando envolve vários projetos. Tickets simultâneos no mesmo projeto usam worktrees criadas dentro da pasta do workspace, como `<workspace>/<projeto>-<número>`, e `--repos` recebe o nome dessa pasta. Uma worktree fora do workspace teria um estado separado.
4. A iniciativa, em `aidlc/` na pasta do workspace, é o único registro: requisitos, perguntas, plano, aceite, testes e evidências. Não crie `ticket.md`, `review.md`, `action.md`, `pr-ticket.md` nem `review-pr.md`.
5. Sem aceite do plano, o produto não é editado.
6. O texto do PR é escrito a partir da iniciativa, quando a pessoa pedir.

Tickets da metodologia antiga têm uma pasta em `<projeto>/.vscode/.ticket/<número>/`. Use-a só como histórico: leia se o ticket for retomado, não complete os arquivos que faltam e nunca apague.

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
