# ADR 0001 — Simplified hexagonal architecture · Arquitetura hexagonal simplificada

**Status:** direction set by the owner; implementation reviewed independently at `7c87132` · diretriz do proprietário; implementação revisada de forma independente em `7c87132`

## Context · Contexto

The prototype mixed microphone, recognition, commands, speech and browser in one file. Speech libraries are expected to change.

O protótipo misturava microfone, reconhecimento, comandos, fala e navegador em um arquivo. A troca das bibliotecas de voz é esperada.

## Decision · Decisão

- `core` holds the behavior and imports no audio, browser or adapter module. · `core` contém o comportamento e não importa módulos de áudio, navegador ou adaptadores.
- Two ports: `SpeechRecognizer` and `Speaker`. They are the parts meant to be replaced. · Duas portas: `SpeechRecognizer` e `Speaker`. São as partes que se pretende substituir.
- Browser, clock, random choice and terminal are injected as plain functions. · Navegador, relógio, sorteio e terminal são injetados como funções simples.
- `app.py` is the only place that chooses adapters. There is no injection framework. · `app.py` é o único lugar que escolhe adaptadores. Não há framework de injeção.

## Consequences · Consequências

- The core is tested without audio, network or patches. · O núcleo é testado sem áudio, rede ou substituições em tempo de execução.
- A new voice library means one new adapter and one changed line in `app.py`. · Uma nova biblioteca de voz exige um adaptador e uma linha alterada em `app.py`.
- There are more files than the program's size alone would require. · Há mais arquivos do que o tamanho do programa exigiria por si só.
- Choosing adapters by configuration was left out: only one of each exists. · A escolha de adaptadores por configuração ficou de fora: só existe um de cada.
