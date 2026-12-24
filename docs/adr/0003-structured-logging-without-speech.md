# ADR 0003 — Structured logging without speech · Logging estruturado sem a fala

**Status:** direction set by the owner; implementation reviewed independently at `7c87132` · diretriz do proprietário; implementação revisada de forma independente em `7c87132`

## Context · Contexto

Logs help to diagnose problems, but this program hears whatever is said near the microphone.

Logs ajudam a diagnosticar problemas, mas este programa ouve tudo o que é dito perto do microfone.

## Decision · Decisão

- Use Python's standard `logging`, with one JSON object per line. · Usar o `logging` padrão do Python, com um objeto JSON por linha.
- Record only the event, the command name and the failure reason. Phrases, search terms and the user's name are never logged. · Registrar somente o evento, o nome do comando e o motivo da falha. Frases, termos de pesquisa e nome do usuário nunca entram no log.
- Write to `stderr`, never to a file. The level comes from `ASSIS_LOG_LEVEL`; the default is `WARNING`. · Escrever em `stderr`, nunca em arquivo. O nível vem de `ASSIS_LOG_LEVEL`; o padrão é `WARNING`.

## Consequences · Consequências

- No new dependency and nothing left on disk. · Nenhuma dependência nova e nada gravado em disco.
- A test checks that spoken content does not reach the log. · Um teste confere que o conteúdo falado não chega ao log.
- Unexpected errors still appear as a standard Python traceback. · Erros inesperados ainda aparecem como o relatório de erro padrão do Python.
