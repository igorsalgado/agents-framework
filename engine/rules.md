# Regras globais do AI-DLC

1. Retome a iniciativa existente antes de criar outra. O motor define etapas e papéis.
2. Exija aceite humano explícito do plano vigente antes de editar o produto. Mudança material reabre a decisão. Merge e publicação são decisões separadas.
3. O projeto guarda apenas `aidlc/`. Não copie o motor para ele e não execute `aidlc config` no projeto, mesmo que uma mensagem do motor sugira. Se os hooks não estiverem ativos, avise a pessoa.
4. `aidlc/` não vai para o Git. Não use `git add -f` nela nem proponha commits do registro. Decisão que o time precise ver vai para a documentação do projeto, a pedido da pessoa.
5. Responda em português do Brasil.
6. Se `aidlc/framework.md` ou a pasta aberta indicar um workspace, siga também [workspace.md](workspace.md), inclusive o fluxo de revisão, testes e homologação. Nele, a raiz do estado é a pasta do workspace, não a do projeto. Leia as regras aplicáveis em `<framework>/local/` antes de preparar PRs ou entrega. O histórico de branches e os gatilhos de CI/CD descrevem o comportamento técnico; não substituem o fluxo acordado nem autorizam merge ou publicação.
7. Os modelos por papel estão em [models.json](models.json): o modelo leve escreve, o forte pensa e valida. A sessão principal e o `aidlc-developer-agent` escrevem. Antes de redigir requisitos, design, contratos ou plano de código, despache o `aidlc-architect-agent` uma vez por etapa só para consulta, sem editar arquivos: ele devolve as regras de negócio, os casos de borda e os riscos, e você redige a partir disso. No plano de código, passe a resposta no despacho do `aidlc-developer-agent`. A validação é a revisão do motor. Se não der para consultar no modelo forte, avise a pessoa.
