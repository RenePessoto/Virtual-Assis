# Legacy Modernization Case Study · Estudo de caso de modernização de legado

How a small 2023 learning prototype is being turned into a testable application, with AI assistance and human direction.

Como um pequeno protótipo de aprendizado de 2023 está sendo transformado em uma aplicação testável, com auxílio de IA e direção humana.

The product is now called VOX. "Virtual-Assis" remains the name of the repository, of the package and of this history.

O produto agora se chama VOX. "Virtual-Assis" continua sendo o nome do repositório, do pacote e desta história.

- - -

## Original state · Estado original

The untouched original is commit [`e3d3ce6`](https://github.com/RenePessoto/Virtual-Assis/tree/e3d3ce6). Its behavior is recorded in `tests/characterization/legacy_traces.json`.

O original, sem alterações, é o commit [`e3d3ce6`](https://github.com/RenePessoto/Virtual-Assis/tree/e3d3ce6). Seu comportamento está registrado em `tests/characterization/legacy_traces.json`.

- - -

## Before and after · Antes e depois

| Aspect · Aspecto | Before · Antes `e3d3ce6` | After · Depois `570c3ed` |
| --- | --- | --- |
| Starts · Inicia | No, missing module · Não, faltava um módulo | Yes · Sim |
| Builds a package · Gera pacote | No · Não | Yes · Sim |
| Automated tests · Testes automatizados | 0 | 47 |
| Lint findings, same rules · Apontamentos de lint, mesmas regras | 49 | 0 |
| Copies of the command logic · Cópias da lógica de comandos | 3 | 1 |
| Direct runtime dependencies · Dependências diretas de execução | 4, two unused · 4, duas sem uso | 2 |
| Compiled files in Git · Arquivos compilados no Git | 7 | 0 |
| `pyproject.toml` files · Arquivos `pyproject.toml` | 2 | 1 |
| Non-blank lines of Python, without tests · Linhas de Python não vazias, sem testes | 276 | 265 |

Line count shows size, not quality. No performance comparison was made: the original does not start.

O número de linhas mostra tamanho, não qualidade. Não houve comparação de desempenho: o original não inicia.

### Reproducing · Como reproduzir

- Lint: Ruff 0.17.8, rules `E F I N UP B S`, except `S311`, 88 columns. · Lint: Ruff 0.17.8, regras `E F I N UP B S`, exceto `S311`, 88 colunas.
- Behavior: `tests/characterization/record_legacy.py` explains how to record the original again. · Comportamento: `tests/characterization/record_legacy.py` explica como registrar o original novamente.

- - -

## Stages · Etapas

| Stage · Etapa | Status · Situação |
| --- | --- |
| 1. [Engineering foundation](ENGINEERING_FOUNDATION.md) · Fundação | Awaiting independent review · Aguarda revisão independente |
| 2. Architecture, injection and logging · Arquitetura, injeção e logging ([ADRs](adr/)) | Independent review completed at `7c87132`; remarks in the [backlog](BACKLOG.md) · Revisão independente concluída em `7c87132`; ressalvas no [backlog](BACKLOG.md) |
| 3. [VOX executable](DISTRIBUTION.md), `0.1.0-alpha.1` · [Executável VOX](DISTRIBUTION.md), `0.1.0-alpha.1` | [Partially satisfactory](HOMOLOGATION.md) · [Parcialmente satisfatória](HOMOLOGATION.md) |
| 4. [Voice engineering](VOICE_EVALUATION.md), `0.1.0-alpha.2` · [Engenharia de voz](VOICE_EVALUATION.md), `0.1.0-alpha.2` | Awaiting independent review and human homologation · Aguarda revisão independente e homologação humana |

- - -

## Checks of stage 2 · Verificações da etapa 2

On Windows 11, 24 December 2026. · No Windows 11, em 24/12/2026.

- 47 tests passed on Python 3.12.11, in a new clone and environment, and on 3.13.5. · 47 testes aprovados no Python 3.12.11, em clone e ambiente novos, e no 3.13.5.
- The wheel was installed in an empty Python 3.13.5 environment. · O wheel foi instalado em um ambiente Python 3.13.5 vazio.
- Four computer-generated phrases were read from files, recognized by the real Google service and answered correctly. Speech and browser were replaced by text. · Quatro frases geradas por computador foram lidas de arquivos, reconhecidas pelo serviço real do Google e respondidas corretamente. Fala e navegador foram substituídos por texto.

**Not checked:** a live conversation with microphone and loudspeaker, Python 3.11, Linux and macOS.

**Não verificado:** conversa real com microfone e alto-falante, Python 3.11, Linux e macOS.
