# Company Apps

Use somente nos projetos que exigem este contrato, independentemente da branch do framework.

O passo a passo está em [engine/workspace.md](../engine/workspace.md).

| Registro em `.vscode/.ticket/<número>/` | Conteúdo |
|---|---|
| ticket.md | Pedido original e ID da iniciativa |
| review.md | Descoberta, riscos, perguntas e respostas |
| action.md | Plano após esclarecer dúvidas. Registre versão e aceite explícito antes da implementação |
| pr-ticket.md | Escopo entregue, commit, evidências e pendências |
| review-pr.md | Revisão independente contra a base efetiva do PR |

Vincule o registro à iniciativa AI-DLC. Evite duplicar texto. Separe iniciativas concorrentes em worktrees. Não envie tickets privados ao framework. Responder dúvidas não aprova um plano.

Em PHP, siga PSR-12 e a versão do projeto. Preserve regras de negócio em serviços, migrations para esquema, parâmetros vinculados nas consultas e escape de saída nas views. Em CakePHP 2.x preserve App::uses, ClassRegistry::init, AppModel, AppController, Containable e serviços em app/Lib/Service ou app/Service conforme o projeto. Não introduza APIs posteriores. Em Laravel, siga a estrutura Laravel local.
