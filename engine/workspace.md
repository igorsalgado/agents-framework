# Fluxo no workspace

Vale quando a sessão abre na pasta que reúne os projetos. O estado do AI-DLC fica nela, um por computador. Os projetos têm só um ponteiro.

## Entrada

A pessoa envia o link do Monday, o número do ticket ou vários deles.

1. Rode `python -B "<framework>/scripts/ticket.py" <links ou números>`. Ele mostra os registros locais, o projeto e a branch de cada ticket.
2. Leia os registros encontrados antes de consultar o Monday: `ticket.md`, `review.md`, `action.md` e os demais que forem úteis. Se houver mais de uma cópia, use a da worktree ou do projeto cuja branch tem o número. Se restar dúvida, pergunte.
3. Se faltar o `ticket.md`, leia o item no Monday, com atualizações e anexos, e grave-o. O Monday é só leitura: não comente, não mude status e não crie itens sem pedido explícito.
4. Identifique os projetos afetados pelo conteúdo e pelo código. Pergunte apenas se não der para concluir.
5. Leia o contexto de cada projeto em `<projeto>/.kiro/steering/`: sempre `product.md`, `tech.md` e `structure.md`, e os demais quando o assunto pedir. Vale para qualquer cliente. Se a pasta não existir, use o README e o código.
6. Se existir `<framework>/local/`, leia os critérios de lá que se aplicam: formato do plano antes de escrever o `action.md` e régua do time antes de revisar.

O pedido define o caminho. Pergunta ou análise não altera produto nem abre iniciativa.

## Ticket para desenvolver

1. Retome a iniciativa do ticket, se existir. Senão, crie uma, com o número no nome, os projetos afetados e a trava rígida: `--label "<número> <resumo>" --repos <projeto,...> --guard-policy strict`.
2. Uma sessão nova pode abrir com a iniciativa de outro ticket ativa. Confira o número antes de continuar e, se for outro, troque ou crie a correta. Nunca grave o trabalho de um ticket na iniciativa de outro.
3. Um ticket é uma iniciativa, mesmo quando envolve vários projetos. Tickets simultâneos no mesmo projeto usam worktrees, e `--repos` recebe o nome da pasta da worktree.
4. Mantenha os registros em `<projeto>/.vscode/.ticket/<número>/`, no projeto principal do ticket:

| Etapa do AI-DLC | Registro |
|---|---|
| Entrada | `ticket.md`: pedido original, link e nome da iniciativa |
| Leitura do código e requisitos | `review.md`: descoberta, riscos, perguntas e respostas |
| Plano de código, antes do aceite | `action.md`: plano, versão e estado. O aceite é registrado com data e versão, nunca presumido |
| Código e testes | `pr-ticket.md`: entrega, commit, evidências e pendências |
| Revisão | `review-pr.md`: revisão independente contra a base do PR |

5. O registro resume e aponta para a iniciativa. Não copie o histórico do motor.
6. Sem aceite do plano, o produto não é editado. Os registros locais podem ser escritos em qualquer etapa.

## Cerimônia de backlog

Entrada com um ou mais tickets para analisar ou estimar. É só leitura do produto e não abre iniciativa.

1. Trate cada ticket em separado. Uma falha em um deles não interrompe os outros.
2. Grave em `tickets-backlog/<número>.md` o pedido e em `tickets-backlog/review-<número>.md` a análise.
3. A análise responde: o que se pede e o que falta esclarecer, projetos e arquivos afetados, dependências entre projetos, riscos, critérios de aceite, tamanho relativo com justificativa e perguntas para a reunião. Separe o que foi visto no código do que é hipótese.
4. No chat, entregue uma tabela curta com ticket, projetos, tamanho, risco principal e dúvida que impede a estimativa.
5. Quando o ticket entrar em desenvolvimento, use essa análise como ponto de partida do `review.md`.

## Revisão de PR

Com um link de PR, revise contra a base real dele e grave em `<projeto>/.vscode/.review/pr-<número>.md`. Não altere o código nem publique comentários sem pedido.

## Limites

- `.vscode/.ticket`, `.vscode/.review`, `tickets-backlog` e `aidlc/` não vão para o Git.
- Commit, push, PR, merge e publicação dependem de pedido explícito.
