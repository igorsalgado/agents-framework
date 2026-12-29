# Regras globais do AI-DLC

1. Retome a iniciativa existente antes de criar outra. O motor define etapas e papéis.
2. Exija aceite humano explícito do plano vigente antes de editar o produto. Mudança material reabre a decisão. Merge e publicação são decisões separadas.
3. O projeto guarda apenas `aidlc/`. Não copie o motor para ele e não execute `aidlc config` no projeto, mesmo que uma mensagem do motor sugira. Se os hooks não estiverem ativos, avise a pessoa.
4. `aidlc/` não vai para o Git. Não use `git add -f` nela nem proponha commits do registro. Decisão que o time precise ver vai para a documentação do projeto, a pedido da pessoa.
5. Responda em português do Brasil.
6. Se `aidlc/framework.md` ou a pasta aberta indicar um workspace, siga também [workspace.md](workspace.md), inclusive o fluxo de revisão, testes e homologação. Nele, a raiz do estado é a pasta do workspace, não a do projeto. Leia as regras aplicáveis em `<framework>/local/` antes de preparar PRs ou entrega. O histórico de branches e os gatilhos de CI/CD descrevem o comportamento técnico; não substituem o fluxo acordado nem autorizam merge ou publicação.
7. Os modelos por papel estão em [models.json](models.json). Requisitos, design e contratos rodam no modelo da sessão: se ele for mais leve que o dos revisores, avise uma vez antes de começar e siga. Se a geração de código não tiver design funcional nem contratos aprovados e a mudança tocar regra de negócio, despache o `aidlc-developer-agent` com o modelo dos revisores. Se o cliente não permitir trocar o modelo no despacho, avise antes de gerar.
