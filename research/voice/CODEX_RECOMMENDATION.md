# Technical recommendation for Codex · Recomendação técnica para o Codex

> **Preliminary.** Items marked ⏳ depend on tests still running. Nothing here authorizes a change in the product: the owner decides. · **Preliminar.** Itens com ⏳ dependem de testes em execução. Nada aqui autoriza mudar o produto: quem decide é o proprietário.

**Keep Parakeet as the recognizer of alpha.2.** The hybrid architecture is viable and is the best path found for Portuguese, but it still acts when it should not and does not reach the goals. · **Manter o Parakeet como reconhecedor da alpha.2.** A arquitetura híbrida é viável e é o melhor caminho encontrado para o português, mas ainda age quando não deveria e não atinge as metas.

Evidence · Evidências: [comparison · comparação](OPEN_SOURCE_COMPARISON.md), [first round · primeira rodada](VOICE_ARCHITECTURE_RECOMMENDATION.md).

- - -

## In order · Em ordem

| | What · O quê | Why · Por quê | State · Estado |
| --- | --- | --- | --- |
| 1 | Load Parakeet when speech starts and unload it after 15 s · Carregar o Parakeet quando a fala começar e descarregar após 15 s | Idle memory from 768 to about 72 MB, same precision · Memória em repouso de 768 para cerca de 72 MB, mesma precisão | Ready to be built and measured · Pronto para construir e medir |
| 2 | Measure each layer apart: VOX heard, command understood, action right · Medir cada camada à parte: VOX ouvido, comando entendido, ação certa | Shows where a command is lost · Mostra onde o comando se perde | Ready · Pronto |
| 3 | Record consenting people saying VOX · Gravar pessoas que consintam dizendo VOX | All calls so far are synthetic · Todos os chamados até agora são sintéticos | Needs the owner's authorization · Exige autorização do proprietário |
| 4 | Closed grammar before Parakeet · Gramática fechada antes do Parakeet | Portuguese: from 42–46% to 74–76% in two rounds · Português: de 42–46% para 74–76% em duas rodadas | Only after item 3 · Só depois do item 3 |
| 5 | Silero VAD in place of the volume · Silero VAD no lugar do volume | Loses no phrase, but does not raise the right commands · Não perde frases, mas não aumenta os acertos | Not now ⏳ · Agora não ⏳ |

- - -

## Hybrid architecture · Arquitetura híbrida

```mermaid
flowchart LR
    A[Sound · Som] --> B[Start and end<br>Início e fim]
    B --> C[Closed grammar<br>Gramática fechada]
    C -->|Not VOX · Não é VOX| D[Ignore · Ignorar]
    C -->|Clear command<br>Comando claro| E[Intent · Intenção]
    C -->|Search or doubt<br>Pesquisa ou dúvida| F[Parakeet<br>on demand · sob demanda]
    F --> E
    E --> G[Fixed list of actions<br>Lista fixa de ações]
```

- **Closed commands** never depend on free text: the sound is compared only with the phrases VOX accepts. · **Comandos fechados** nunca dependem de texto livre: o som é comparado só com as frases que o VOX aceita.
- **Searches** need Parakeet, and a misheard word there gives a wrong search. · **Pesquisas** precisam do Parakeet, e uma palavra mal ouvida gera pesquisa errada.
- **With or without the VOX detector?** Without it there is one model less and fewer undue actions (26 against 33 of 198), but Portuguese falls from 75.8% to 69.7%. The number of phrases does not allow a final choice. · **Com ou sem o detector de VOX?** Sem ele há um modelo a menos e menos ações indevidas (26 contra 33 de 198), mas o português cai de 75,8% para 69,7%. O número de frases não permite uma escolha final.
- **Cost · Custo:** 423 MB more in use, 366 MB more to distribute, and about 0.6 s more per command. · 423 MB a mais em uso, 366 MB a mais para distribuir e cerca de 0,6 s a mais por comando.

- - -

## Where commands are lost · Onde os comandos se perdem

Second round, deduced from the final answer of each pipeline. · Segunda rodada, deduzido da resposta final de cada caminho.

| | alpha.2, PT | alpha.2, EN | Detector + closed CTC + Parakeet, PT | EN |
| --- | --- | --- | --- | --- |
| Commands · Comandos | 132 | 352 | 132 | 352 |
| Accepted as a call · Aceitos como chamado | 90 | 271 | 129 | 332 |
| Received an intent · Receberam uma intenção | 75 | 255 | 110 | 317 |
| Right intent · Intenção certa | 67 | 255 | 106 | 312 |
| All right · Tudo certo | 61 | 247 | 100 | 299 |

Most of the loss is before the intent. Changing the intent rules would bring little. · A maior parte da perda vem antes da intenção. Mudar as regras de intenção traria pouco.

- - -

## Do not · Não fazer

- **Do not adopt the openWakeWord detector:** 21 false calls per hour, and two model files with an unclear license. · **Não adotar o detector openWakeWord:** 21 chamados falsos por hora e dois arquivos de modelo com licença incerta.
- **Do not use the Sherpa-ONNX detector as the only trigger:** it misses 74% of the calls. · **Não usar o detector do Sherpa-ONNX como único gatilho:** perde 74% dos chamados.
- **Do not include the large Portuguese Vosk model:** it is GPLv3. · **Não incluir o modelo grande de português do Vosk:** é GPLv3.
- **Do not correct text by similarity to reach "VOX":** it brings "fox" and "box" closer too. · **Não corrigir o texto por semelhança para chegar a "VOX":** isso também aproxima "fox" e "box".

- - -

## Acceptance · Aceite

The goals did not change. A candidate must show, with voices never used before: · As metas não mudaram. Uma candidata precisa mostrar, com vozes nunca usadas:

- 95% or more of calls heard and of right commands, in each language; · 95% ou mais dos chamados ouvidos e dos comandos certos, em cada idioma;
- no wrong or undue action, including similar words and invalid commands; · nenhuma ação errada ou indevida, incluindo palavras parecidas e comandos inválidos;
- 95% of answers within 2 seconds; · 95% das respostas em até 2 segundos;
- lower idle use and no network. · menor consumo em repouso e nenhuma rede.

Still untested: stuttering and self-correction, television and sung music, a bad microphone, real distances, and both languages in one phrase. · Ainda sem teste: gagueira e autocorreção, televisão e música cantada, microfone ruim, distâncias reais e os dois idiomas na mesma frase.

**This is a technical delivery, not a homologation.** · **Esta é uma entrega técnica, não uma homologação.**
