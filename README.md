# Agents Framework

Fonte única de verdade para trabalhar com agentes de IA em projetos de software. O método, as regras, os especialistas e os hooks ficam aqui. Cada projeto recebe só um ponteiro para este repositório e guarda o próprio estado.

- [Instalar](#instalar)
- [Usar no dia a dia](#usar-no-dia-a-dia)
- [O método AI-DLC](#o-método-ai-dlc)
- [Modelos por papel](#modelos-por-papel)
- [Como adaptamos o método](#como-adaptamos-o-método)
- [Estrutura](#estrutura)
- [Manutenção](#manutenção)

## Branch main-work

Esta branch acrescenta à `main`:

- **Kiro**, com hooks, skill e agentes em `~/.kiro`. Selecione o agente `aidlc` no chat.
- **Workspace com vários projetos.** O estado fica na pasta que os reúne, e cada projeto recebe só um ponteiro em `aidlc/framework.md`, fora do Git. O `.gitignore` dos projetos não é alterado.
- **Fluxo de tickets, backlog, revisão e entrega**, em [engine/workspace.md](engine/workspace.md): desenvolvimento, PR, aprovação dos devs, validação em desenvolvimento e homologação pelo QA. Os comandos e ambientes do time ficam em `local/delivery-workflow.md`, fora do Git.

```powershell
python -B engine/install.py --workspace "C:/caminho/dos/projetos"           # mostra o que muda
python -B engine/install.py --workspace "C:/caminho/dos/projetos" --apply   # instala
python -B scripts/ticket.py <links ou números>                              # localiza os registros
```

Com `--workspace`, só os projetos dessa pasta são atendidos. Eles podem estar soltos ou em uma pasta de grupo (`grupo/projeto`). `Notes`, `_backups` e pastas com `.obsidian` ou `.no-aidlc` ficam de fora. O caminho fica em `engine/local.json`, e regras internas ficam em `local/`. Os dois estão fora do Git, porque este repositório é público.

Para receber novidades: `git fetch`, depois `git merge origin/main` nesta branch, os testes e a instalação de novo.

## Instalar

A instalação é feita uma vez por computador. Requer Windows, Git, Python 3.11+ e o [AI-DLC](https://github.com/awslabs/aidlc-workflows/releases) na versão indicada em [engine/VERSION](engine/VERSION). Clone este repositório dentro da pasta onde ficam seus projetos, porque ela define o alcance do framework. Se o caminho do clone ou do Python tiver espaços, o instalador usa a forma curta do Windows e avisa quando ela não existir.

### Com um agente

Abra o agente na raiz deste repositório e envie:

```text
Instale o Agents Framework neste computador seguindo o README.
1. Confira os requisitos e compare `aidlc version` com engine/VERSION. Se faltar algo, me diga o que instalar e pare.
2. Rode `python -B engine/install.py`, mostre o que será alterado e aguarde meu aceite.
3. Rode `python -B engine/install.py --apply` e depois `python -B scripts/check_distribution.py`.
4. Aponte hooks, skills ou instruções globais de instalações anteriores que conflitem com esta. Não remova nada sem meu aceite.
5. Diga o que preciso fazer manualmente, como confiar nos hooks e abrir uma sessão nova.
```

### Manualmente

```powershell
python -B engine/install.py            # mostra o que muda
python -B engine/install.py --apply    # instala ou atualiza
```

Depois, abra uma sessão nova. Se o cliente pedir confiança nos hooks, revise e aceite. Sem os hooks, o ponteiro não é criado e as travas não funcionam.

### O que acontece em cada projeto

Ao abrir uma sessão em um repositório Git, o hook cria o ponteiro se ele não existir e inclui `/aidlc/` no `.gitignore`:

```text
projeto/
├─ .gitignore          recebe a linha /aidlc/
└─ aidlc/              fora do Git
   ├─ framework.md     ponteiro para este repositório
   └─ spaces/          memória, decisões e estado do projeto
```

Na primeira sessão, o `.gitignore` aparece como alterado no Git. Faça o commit dessa linha uma vez. Uma regra no Git global do computador também ignora a pasta.

O alcance são os repositórios na mesma pasta deste framework e as worktrees deles, em qualquer local. Ficam de fora `Notes`, `_backups`, cofres Obsidian e repositórios com um arquivo `.no-aidlc` na raiz.

## Usar no dia a dia

Escreva o pedido normalmente. Perguntas são respondidas direto. Pedidos de mudança entram no método.

| Você quer | Escreva |
|---|---|
| Entender algo | `como funciona o cálculo de frete?` |
| Corrigir um defeito | `corrija o total do carrinho quando há cupom` |
| Criar algo novo | `implemente exportação em CSV na tela de pedidos` |
| Escolher o tamanho do fluxo | skill `aidlc` com `bugfix`, `feature`, `refactor` etc. |
| Ver onde o trabalho parou | skill `aidlc` com `--status` |
| Continuar | `continue` ou skill `aidlc` sem argumentos |
| Ir para uma etapa | skill `aidlc` com `--stage requirements-analysis` |

A skill `aidlc` é chamada com o prefixo do seu cliente, `/aidlc` ou `$aidlc`.

### Exemplo

1. Você pede: `corrija o total do carrinho quando há cupom`.
2. O agente sugere o escopo `bugfix`, lê o código e mostra o que encontrou. Você aprova ou pede ajustes.
3. Ele escreve os requisitos da correção. Você aprova.
4. Ele apresenta o plano de código. **Até o seu aceite, a edição do produto fica bloqueada.**
5. Ele implementa, testa e mostra as evidências. Você aprova.
6. No workspace, a entrega segue para PR, aprovação dos devs, testes em desenvolvimento e homologação pelo QA, conforme [engine/workspace.md](engine/workspace.md) e as regras locais do time. Merge e publicação são decisões suas, separadas; concluir os testes locais não comprova homologação nem publicação.

O bloqueio de edição age na etapa de código. Nas anteriores, o agente é contido pelas regras, não por uma trava técnica.

Em cada aceite, você pode aprovar, pedir mudanças ou alterar o rumo. Se a sessão fechar, a próxima continua do mesmo ponto.

### Reuniões transcritas

Gravar e transcrever é um processo separado, feito no [Whisper Box](https://github.com/igorsalgado/whisper-box). Com o texto pronto, envie o caminho ao agente:

```text
Whisper, faça a ata desta reunião: C:\caminho\transcricao.txt
```

O agente só lê o texto. Ele não grava, não transcreve e não inicia o Whisper Box.

## O método AI-DLC

AI-DLC (AI-Driven Development Life Cycle) leva um pedido da ideia à operação em etapas curtas. O agente faz o trabalho de cada etapa, e uma pessoa decide se ele avança.

```mermaid
flowchart LR
    P[Pedido] --> I[Inicialização] --> D[Ideação] --> C[Concepção] --> K[Construção] --> O[Operação]
    D -. aceite .-> D
    C -. aceite .-> C
    K -. aceite .-> K
    O -. aceite .-> O
```

| Fase | Pergunta | Etapas |
|---|---|---|
| Inicialização | Onde estamos? | preparar pasta, reconhecer o projeto, iniciar estado |
| Ideação | Vale a pena e qual é o limite? | intenção, pesquisa de mercado, viabilidade, escopo, equipe, rascunhos, aprovação |
| Concepção | O que exatamente será feito? | leitura do código existente, práticas, requisitos, histórias, protótipos, domínio, unidades, contratos, plano de entrega |
| Construção | Como fazer e provar que funciona? | desenho funcional, requisitos não funcionais e seu desenho, infraestrutura, código, testes, integração contínua |
| Operação | Como colocar no ar e manter? | pipeline, ambientes, implantação, observabilidade, incidentes, desempenho, melhoria |

Nem todo pedido passa por tudo. O escopo define as etapas, e o plano pode ser ajustado antes de começar:

| Escopo | Para | Ideação | Concepção | Construção | Operação |
|---|---|---|---|---|---|
| `bugfix` | corrigir defeito | — | código, requisitos | código, testes | implantação |
| `security-patch` | corrigir falha de segurança | — | código, requisitos | requisitos não funcionais, código, testes | implantação |
| `refactor` | melhorar sem mudar o comportamento | — | código, requisitos | desenho, código, testes | implantação |
| `express` | mudança pequena até a produção | — | código, requisitos | código, testes | implantação, observabilidade |
| `poc` | testar uma hipótese | intenção | código, requisitos | código, testes | — |
| `infra` | infraestrutura | — | práticas, requisitos | infraestrutura, código, testes | implantação, observabilidade |
| `classic` | mudança média com desenho completo | — | todas | desenho, código, testes | — |
| `mvp` | primeira versão | parcial | todas | todas | — |
| `feature` | funcionalidade completa | todas | todas | todas | todas |
| `enterprise` | funcionalidade com o maior detalhe | todas | todas | todas | todas |

Cada etapa tem um especialista responsável: produto, design, entrega, arquitetura, nuvem, conformidade, segurança, desenvolvimento, qualidade, pipeline ou operação. O motor escolhe quem atua, e você não precisa chamá-los pelo nome.

A documentação completa está no [guia oficial](https://awslabs.github.io/aidlc-workflows/).

## Modelos por papel

O modelo leve escreve, e o forte pensa e valida. [engine/models.json](engine/models.json) define o modelo e o esforço dos especialistas que rodam em subagente. O instalador grava os valores no cabeçalho de cada agente. Quem não está no arquivo usa o modelo da sessão.

| Papel | Quem | Claude | Codex | Kiro |
|---|---|---|---|---|
| Escreve requisitos, design, contratos, build e teste | sessão principal | Sonnet 5.6 | gpt-6-luna, high | claude-sonnet-5 |
| Escreve o código | `aidlc-developer-agent` | Sonnet 5.6, medium | gpt-6-luna, high | claude-sonnet-5 |
| Pensa antes da escrita | `aidlc-architect-agent` | Opus 5.6, high | gpt-6.2-sol, high | claude-opus-5 |
| Valida | `aidlc-architecture-reviewer-agent`, `aidlc-product-lead-agent` | Opus 5.6, high | gpt-6.2-sol, high | claude-opus-5 |

No Kiro, o agente `aidlc` já fixa o modelo da sessão. O esforço do Kiro é configurado por modelo, e não por agente. No Claude e no Codex, a sessão principal não é configurada pelo instalador. Escolha o modelo ao abrir o trabalho:

```powershell
claude --model sonnet
codex -m gpt-6-luna -c model_reasoning_effort=high
```

Antes de redigir requisitos, design, contratos ou plano de código, a sessão consulta o `aidlc-architect-agent`, conforme as [regras](engine/rules.md). A validação é a revisão do motor, que não existe no escopo `express` nem em todas as etapas.

## Como adaptamos o método

| Padrão do AI-DLC | Neste framework |
|---|---|
| O motor, com centenas de arquivos, é copiado para cada projeto | Fica só aqui. O projeto tem um ponteiro |
| Cada projeto é configurado com `aidlc config` | O ponteiro é criado ao abrir a sessão |
| Decisões e estado são versionados | Ficam em `aidlc/`, que entra no `.gitignore` do projeto. O que o time precisa saber vai para a documentação do projeto |
| O fluxo começa por comando | Um pedido de mudança já inicia ou retoma o fluxo |
| Persona de qualidade genérica | Exige [evidência por cenário](engine/overlays/aidlc-quality-agent.md) no commit testado |

As regras completas estão em [engine/rules.md](engine/rules.md).

Consequências desse modelo:

- O estado existe só no computador. Outra máquina ou uma worktree nova começa sem ele.
- Uma worktree com iniciativa aberta fica travada (`git worktree lock`), porque removê-la apagaria `aidlc/`. A trava sai quando a iniciativa é concluída ou arquivada. Para descartar mesmo assim, use `git worktree unlock <pasta>`.
- `aidlc config` não deve ser executado nos projetos, porque copia o motor para dentro deles.
- `aidlc doctor` acusa a falta dessa cópia. Neste modelo, isso é esperado.
- O nome da pasta `aidlc/` é fixo no motor.

## Estrutura

| Caminho | Conteúdo |
|---|---|
| `engine/rules.md` | regras globais |
| `engine/workspace.md` | fluxo de tickets, backlog, revisão e entrega |
| `local/delivery-workflow.md` | comandos e fluxo de entrega do time, quando configurado; fora do Git |
| `scripts/ticket.py` | localiza os registros de um ticket |
| `engine/install.py` | instalação no perfil do usuário |
| `engine/gate.py` | cria o ponteiro, atualiza o `.gitignore` e liga cada sessão ao motor |
| `engine/models.json` | modelo e esforço por especialista e cliente |
| `engine/overlays/` | complementos dos especialistas |
| `engine/core/` | motor gerado na instalação, fora do Git |
| `scripts/quality_gate.py` | valida evidências de teste |
| `docs/company-apps.md` | contrato extra para projetos Company Apps |
| `whisper/` | [leitura de transcrições prontas](whisper/SKILL.md), independente do método |
| `talent-agent/` | [apoio de carreira](talent-agent/agent.md), independente do método |

### Validar evidências

```powershell
python "$framework/scripts/quality_gate.py" --unit U1 --required policy.json --evidence results.json
```

A política lista os cenários obrigatórios: `{"unit":"U1","required":["smoke"]}`. O relatório traz `unit`, `commit` completo e `scenarios`, cada um com `id`, `status` e `evidence` (um arquivo de log ao lado do relatório). O código de saída é 0 para `pass`, 1 para `fail` e 2 para `blocked`. Um resultado aprovado não substitui o aceite humano.

## Manutenção

- **Mudar uma regra:** edite `engine/rules.md`. Vale para todos os projetos na hora.
- **Mudar um especialista:** edite ou crie o arquivo em `engine/overlays/` e rode a instalação de novo.
- **Trocar um modelo:** edite `engine/models.json`, rode a instalação de novo e abra uma sessão nova. Editar o agente direto no perfil não adianta, porque a instalação o regrava.
- **Atualizar o motor:** instale a nova versão do AI-DLC, altere `engine/VERSION` e rode a instalação de novo.
- **Testar:** `python -B scripts/check_distribution.py`. Em `tests/browser`, use `npm ci`, `npx playwright install chromium` e `npm test`.
- **Desinstalar:** `python -B engine/install.py --remove --apply`. As pastas `aidlc/` dos projetos são mantidas.

A `main` mantém um estado por projeto e é a base comum. Esta branch, a `main-work`, é outro fluxo, descrito no início. O que serve às duas entra na `main` e chega aqui por merge, nunca o contrário. Este repositório é público: regras internas de empresas não entram aqui.
