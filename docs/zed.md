# Claude Code e Codex no painel do Zed

O Zed usa [agentes externos via ACP](https://zed.dev/docs/ai/external-agents). Abra a raiz Git que recebeu o AI-DLC. As instruções globais não instalam o motor em outras pastas.

1. No painel Agent, abra uma conversa nova com Ctrl+Alt+Shift+N. Escolha Claude Code ou Codex. Quando o adaptador for personalizado, procure os identificadores claude-acp e codex-acp.
2. No primeiro uso, autentique o cliente pela interface do provedor. Confira os caminhos do projeto e a confiança dos hooks. Não aceite permissões de um projeto desconhecido.
3. No Codex, envie `$aidlc --doctor`. No Claude Code, envie `/aidlc --doctor`. A lista de comandos ACP pode também mostrar a skill como `/aidlc`. Se o comando não aparecer, confirme a pasta e o bootstrap do cliente específico no [README](../README.md).
4. Peça ao agente para retomar pelo estado local do AI-DLC e mostrar a próxima decisão pendente antes de editar. Use somente um executor por unidade. Passe a revisão para outra conversa.

Se o Codex retornar `thread_active_writer`, outro cliente está escrevendo na conversa. Crie uma nova ou encerre a conversa no outro cliente antes de retomá-la. Não apague o histórico. A retomada pelo estado do projeto independe do ID da conversa.

## Atalhos opcionais

Mescle estas entradas com as bindings existentes no keymap do Zed. Cada uma inicia uma conversa separada, sem abrir um terminal.

```json
{
  "bindings": {
    "ctrl-alt-shift-o": ["agent::NewExternalAgentThread", {"agent": "codex-acp"}],
    "ctrl-alt-shift-c": ["agent::NewExternalAgentThread", {"agent": "claude-acp"}]
  }
}
```

A distribuição mantém as projeções dos clientes fora do Git. Cada máquina gera os arquivos pelo instalador oficial. Preserve as restrições locais de rede, escrita e execução ao revisar atualizações. O histórico do projeto permanece em aidlc/.
