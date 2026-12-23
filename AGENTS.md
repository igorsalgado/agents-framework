# Agents Framework

Fonte única do método de trabalho dos agentes. Os projetos têm apenas a pasta `aidlc/`, com um ponteiro para cá e o próprio estado.

- Regras do ciclo de desenvolvimento: [engine/rules.md](engine/rules.md).
- Fluxo de tickets, backlog e revisão no workspace: [engine/workspace.md](engine/workspace.md).
- Instalação e funcionamento: [README.md](README.md).
- Use [docs/company-apps.md](docs/company-apps.md) somente nos projetos Company Apps.
- [Whisper](whisper/SKILL.md) e [carreira](talent-agent/agent.md) têm entradas independentes.
- Mantenha tickets, credenciais e traces privados fora deste repositório.
- Ao alterar o framework, rode `python -B scripts/check_distribution.py`. A `main` é a base comum, com um estado por projeto. A `main-work` é o fluxo de workspace, tickets e Kiro, e recebe a `main` por merge. Não leve o fluxo da `main-work` para a `main`.
