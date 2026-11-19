# Tools: Whisper

## Projeto de transcrição

- Projeto: **Whisper Box**, separado do framework.
- Repositório privado: https://r.jina.ai/https://github.com/igorsalgado/whisper-box
- Contrato executável: `whisper-box.py`, na raiz desse projeto.
- Documentação de referência: `README.md`, `AGENTS.md` e `docs/VALIDACAO.md` do Whisper Box.
- Pré-requisitos: Python 3.8+ (somente biblioteca padrão), Docker com engine Linux e modelo previamente preparado. Funciona em Windows, Linux e macOS.

## Localização

O comando do agente resolve o projeto nesta ordem:

1. Parâmetro `--project-root` fornecido pelo chamador.
2. Variável de ambiente `WHISPER_BOX_ROOT`.
3. `~/Desktop/Dev/whisper-box` (no Windows, `%USERPROFILE%\Desktop\Dev\whisper-box`).

Isso atende diferentes usuários, sistemas operacionais e as branches `master` e `main-work`, sem fixar o nome do perfil.

## Comando do agente

Na raiz do framework:

```bash
python whisper/scripts/transcribe.py --input "/caminho/para/gravacao.mp4"
```

No Windows, use `py -3` ou `python`; em Linux/macOS, `python3`.

O agente executa esse comando. O usuário apenas solicita: **“Whisper, transcreva esta gravação e me entregue a saída.”**

- `--language`: `pt` por padrão; também `en`, `es` e `auto`. Só vale com `--input`.
- `--job`: acompanha um trabalho existente; substitui `--input`.
- `--timeout-seconds`: orçamento de espera, de 1 a 86.400 s, padrão de 7.200 s; a inferência pode continuar após esse prazo.
- `--project-root`: caminho alternativo do Whisper Box.

O comando encapsula `start → submit → wait → result`. `wait` é renovado internamente em janelas de até 30 s. stdout contém somente o JSON final; stderr contém diagnóstico e um evento com `job_id` para reconexão.

## Preparação inicial

Imagem e modelo precisam existir antes da primeira reunião. Quando o usuário solicitar a configuração inicial, execute `python whisper-box.py prepare` no projeto, com internet. Uma demanda normal de transcrição não dispara downloads automaticamente.

O runtime usa CPU, um trabalho por vez e rede desabilitada. O agente não altera limites, modelo ou Compose do projeto.

## Validação do agente

```bash
python whisper/tests/test_transcribe.py
```

O teste usa um backend simulado em diretório temporário e cobre onze casos: espera renovada sem repetir submissão, retomada, orçamento esgotado, falha do trabalho, falha no start, resultado pendente, arquivo de saída ausente, trabalho inexistente, mídia ausente, projeto ausente e argumentos inválidos. Não depende de Docker ou modelo para testar o contrato do helper.

Em 12/11/2026, o comando único também foi executado com o Whisper Box real: recuperou os quatro artefatos da gravação autorizada já transcrita e acompanhou uma nova mídia sintética, incluindo espera expirada e retomada do mesmo identificador. Em 19/11/2026, o helper foi migrado de PowerShell para Python e reexecutado com o Whisper Box real no Windows (retomada por `--job` e nova submissão por `--input`). Nenhuma gravação ou saída real acompanha o framework.
