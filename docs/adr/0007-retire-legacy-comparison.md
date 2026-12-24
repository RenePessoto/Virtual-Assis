# ADR 0007 — Retire the comparison with the prototype · Encerrar a comparação com o protótipo

**Status:** proposed; awaiting independent review · proposta; aguarda revisão independente

## Context · Contexto

[ADR 0002](0002-preserve-legacy-behavior.md) required the new code to repeat 33 recorded scenarios, including defects. The behavior requested for alpha.2 contradicts them.

O [ADR 0002](0002-preserve-legacy-behavior.md) exigia que o novo código repetisse 33 cenários registrados, inclusive defeitos. O comportamento pedido para a alpha.2 os contradiz.

## Decision · Decisão

- Remove the test that compares the assistant with those recordings. Its last approved version is in commit `5cc65d2`. · Remover o teste que compara o assistente com esses registros. A última versão aprovada está no commit `5cc65d2`.
- Keep the recordings and the script that made them, as evidence of the original. · Manter os registros e o script que os gerou, como evidência do original.
- Describe the new behavior in direct tests, written before the code. · Descrever o novo comportamento em testes diretos, escritos antes do código.

## Consequences · Consequências

- The product no longer promises the prototype's behavior. · O produto não promete mais o comportamento do protótipo.
- The random greetings and the user's name were left out; they can return if wanted. · As saudações aleatórias e o nome do usuário ficaram de fora; podem voltar se desejado.
