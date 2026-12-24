# ADR 0008 — Keep the Windows voices · Manter as vozes do Windows

**Status:** proposed; depends on the owner's choice of license · proposta; depende da escolha de licença pelo proprietário

## Context · Contexto

Piper and pyttsx3 were [compared](../VOICE_EVALUATION.md). Both work offline. Piper is GPL-3.0-or-later, and this repository has no license yet.

Piper e pyttsx3 foram [comparados](../VOICE_EVALUATION.md). Os dois funcionam offline. O Piper é GPL-3.0-or-later, e este repositório ainda não tem licença.

## Decision · Decisão

- Keep pyttsx3 and choose the installed voice by language: Brazilian Portuguese or American English first, then any accent of the same language. · Manter o pyttsx3 e escolher a voz instalada pelo idioma: primeiro português do Brasil ou inglês americano, depois qualquer sotaque do mesmo idioma.
- If there is no voice for the language, show the answer and report the failure. Never read it with a voice of another language. · Se não houver voz para o idioma, mostrar a resposta e informar a falha. Nunca ler com voz de outro idioma.
- Do not adopt Piper before the license is chosen. · Não adotar o Piper antes da escolha da licença.

## Consequences · Consequências

- No extra files, and answers start sooner. · Nenhum arquivo extra, e as respostas começam mais cedo.
- Naturalness is limited by the voices in Windows and was not compared by listeners. · A naturalidade fica limitada às vozes do Windows e não foi comparada por ouvintes.
- A computer without a Portuguese voice answers only on the screen in Portuguese. · Um computador sem voz em português responde em português somente na tela.
