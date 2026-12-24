# ADR 0006 — Whole-phrase commands and wake word · Comandos por frase inteira e palavra de ativação

**Status:** direction set by the owner; details proposed, awaiting independent review · diretriz do proprietário; detalhes propostos, aguardam revisão independente

## Context · Contexto

Alpha.1 looked for pieces of text: "sometimes" told the time, "Open" was ignored, and the screen said "Successfully recognized" even when nothing was done.

A alpha.1 procurava trechos de texto: "sometimes" informava a hora, "Open" era ignorado, e a tela dizia "Successfully recognized" mesmo quando nada era feito.

## Decision · Decisão

- A command starts with "VOX", or follows "VOX" said alone. Anything else is ignored. · Um comando começa com "VOX" ou vem logo após "VOX" dito sozinho. O resto é ignorado.
- The whole phrase is compared with a fixed list, without case, accents or punctuation. Small recognition errors are accepted from 85% similarity. · A frase inteira é comparada com uma lista fixa, sem maiúsculas, acentos ou pontuação. Pequenos erros de reconhecimento são aceitos a partir de 85% de semelhança.
- Words often heard instead of "VOX", such as "Fox" and "Voz", are accepted only before a complete command. · Palavras ouvidas com frequência no lugar de "VOX", como "Fox" e "Voz", só são aceitas antes de um comando completo.
- The command decides the language of the answer. · O comando decide o idioma da resposta.
- Transcription, intent, action and answer are separate events. "Done" appears only after the action. · Transcrição, intenção, ação e resposta são eventos separados. "Done" aparece somente depois da ação.
- Unknown sites are not searched automatically: a search sends words to Google, so it must be requested. · Sites desconhecidos não são pesquisados automaticamente: a pesquisa envia palavras ao Google, então precisa ser pedida.
- There is no generative AI; the behavior is predictable and testable. · Não há IA generativa; o comportamento é previsível e testável.

## Consequences · Consequências

- Phrases outside the list are not understood, even when their meaning is clear. · Frases fora da lista não são entendidas, mesmo com sentido claro.
- If "VOX" is heard as an unlisted word, the command is ignored and must be repeated. · Se "VOX" for ouvido como uma palavra não listada, o comando é ignorado e precisa ser repetido.
- "The browser opened" means Windows accepted the address; VOX does not check whether the page loaded. · "O navegador abriu" significa que o Windows aceitou o endereço; o VOX não confere se a página carregou.
