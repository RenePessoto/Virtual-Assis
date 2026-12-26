# Technical recommendation for Codex · Recomendação técnica para o Codex

> Nothing here authorizes a change in the product: the owner decides. · Nada aqui autoriza mudar o produto: quem decide é o proprietário.

**Keep Parakeet as the recognizer of alpha.2.** The hybrid architecture is viable and is the best path found for Portuguese, but it still acts when it should not and does not reach the goals. · **Manter o Parakeet como reconhecedor da alpha.2.** A arquitetura híbrida é viável e é o melhor caminho encontrado para o português, mas ainda age quando não deveria e não atinge as metas.

Evidence · Evidências: [comparison · comparação](OPEN_SOURCE_COMPARISON.md), [first round · primeira rodada](VOICE_ARCHITECTURE_RECOMMENDATION.md).

- - -

## In order · Em ordem

| | What · O quê | Why · Por quê | State · Estado |
| --- | --- | --- | --- |
| 1 | Load Parakeet when speech starts and unload it after 15 s · Carregar o Parakeet quando a fala começar e descarregar após 15 s | Idle memory from 768 to about 72 MB, same precision · Memória em repouso de 768 para cerca de 72 MB, mesma precisão | **Delay accepted by the owner**; ready to be built and measured · **Atraso aceito pelo proprietário**; pronto para construir e medir |
| 2 | Measure each layer apart: VOX heard, command understood, action right · Medir cada camada à parte: VOX ouvido, comando entendido, ação certa | Shows where a command is lost · Mostra onde o comando se perde | Ready · Pronto |
| 3 | Record consenting people saying VOX · Gravar pessoas que consintam dizendo VOX | All calls so far are synthetic · Todos os chamados até agora são sintéticos | Needs the owner's authorization · Exige autorização do proprietário |
| 4 | Closed grammar before Parakeet · Gramática fechada antes do Parakeet | Portuguese: from 42–46% to 74–76% in two rounds · Português: de 42–46% para 74–76% em duas rodadas | Only after item 3, and after it stops answering people who did not call it · Só depois do item 3, e depois que parar de responder a quem não o chamou |
| 5 | Silero VAD in place of the volume · Silero VAD no lugar do volume | Required by item 4 without a detector; with alpha.2 alone it brings no more right commands · Exigido pelo item 4 sem detector; só com a alpha.2 não traz mais acertos | Together with item 4 · Junto com o item 4 |

- - -

## Hybrid architecture · Arquitetura híbrida

```mermaid
flowchart LR
    A[Sound · Som] --> B[Start and end: Silero<br>Início e fim: Silero]
    B --> C[Closed grammar<br>Gramática fechada]
    C -->|Not VOX · Não é VOX| D[Ignore · Ignorar]
    C -->|Clear command<br>Comando claro| E[Intent · Intenção]
    C -->|Search or doubt<br>Pesquisa ou dúvida| F[Parakeet<br>on demand · sob demanda]
    F --> E
    E --> G[Fixed list of actions<br>Lista fixa de ações]
```

- **Closed commands** never depend on free text: the sound is compared only with the phrases VOX accepts. · **Comandos fechados** nunca dependem de texto livre: o som é comparado só com as frases que o VOX aceita.
- **Searches** need Parakeet, and a misheard word there gives a wrong search. · **Pesquisas** precisam do Parakeet, e uma palavra mal ouvida gera pesquisa errada.
- **It interrupts people.** In 6.7 h of real speech, with nobody calling VOX, the hybrid did no wrong action but answered 949 times that it did not understand (297 with the detector, none in alpha.2). It cannot be adopted before this is solved; staying silent when in doubt is an idea **not tested**. · **Ele interrompe as pessoas.** Em 6,7 h de fala real, sem ninguém chamar o VOX, o híbrido não executou nenhuma ação errada, mas respondeu 949 vezes que não entendeu (297 com o detector, nenhuma na alpha.2). Não pode ser adotado antes de resolver isso; ficar em silêncio na dúvida é uma ideia **não testada**.
- **With or without the VOX detector?** Without it there is one model less and fewer undue actions (26 against 33 of 198), but Portuguese falls from 75.8% to 69.7%. The number of phrases does not allow a final choice. · **Com ou sem o detector de VOX?** Sem ele há um modelo a menos e menos ações indevidas (26 contra 33 de 198), mas o português cai de 75,8% para 69,7%. O número de frases não permite uma escolha final.
- **Silero before the grammar.** Phrases in a continuous sound: 379 of 484 right, against 304 today, but 47 wrong actions against 41. Without Silero, the hybrid answered noise as if it were speech. · **Silero antes da gramática.** Frases em um som contínuo: 379 de 484 certas, contra 304 hoje, mas 47 ações erradas contra 41. Sem o Silero, o híbrido respondeu a ruído como se fosse fala.
- **Its price · O preço dele:** with people talking behind, the end of the phrase takes up to 3.2 s to be noticed (95th percentile), above the 2 s goal before recognition even starts. · com pessoas falando ao fundo, o fim da frase leva até 3,2 s para ser percebido (percentil 95), acima da meta de 2 s antes mesmo de reconhecer.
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

## Files affected · Arquivos afetados

Read in alpha.2, commit `7bd90cc`. Nothing was changed there. · Lidos na alpha.2, commit `7bd90cc`. Nada foi alterado lá.

| Step · Etapa | File · Arquivo | What changes · O que muda |
| --- | --- | --- |
| 1 | `adapters/parakeet_recognizer.py` | Check the files when created, load the model on the first phrase, and offer a way to release it · Conferir os arquivos ao ser criado, carregar o modelo na primeira frase e oferecer um modo de liberá-lo |
| 1 | `adapters/microphone.py` | Release the model when the 10 s wait ends in silence · Liberar o modelo quando a espera de 10 s terminar em silêncio |
| 1 | `app.py`, `load_recognizer` | The loading message no longer belongs to the start · A mensagem de carga deixa de ser do início |
| 1 | `tests/unit/test_adapters.py`, `test_app.py` | New cases below · Casos novos abaixo |
| 4 | New adapter beside · Novo adaptador ao lado de `parakeet_recognizer.py` | The closed grammar; reference in · A gramática fechada; referência em `ctc_grammar.py` |
| 4 | `core/ports.py`, `core/assistant.py` | Today a listener returns text. The grammar returns an intent, so the contract changes: record it in an ADR · Hoje um ouvinte devolve texto. A gramática devolve uma intenção, então o contrato muda: registrar em um ADR |
| 4 | `distribution/fetch_model.py`, `VOX.spec`, `NOTICE.txt` | One more model, its hash and its credit · Mais um modelo, seu hash e seu crédito |

`core/intents.py` does not need to change in any step. · `core/intents.py` não precisa mudar em nenhuma etapa.

- - -

## Small steps · Passos pequenos

Each one is a separate delivery, tested and reversible by undoing one commit. · Cada um é uma entrega separada, testada e reversível desfazendo um commit.

1. **Load on the first phrase.** Without a missing file going unnoticed: VOX must still refuse to start without the model. · **Carregar na primeira frase.** Sem deixar passar um arquivo ausente: o VOX deve continuar se recusando a iniciar sem o modelo.
2. **Release in silence.** `listen` already stops after 10 s with nothing heard. Using that moment avoids threads and timers. This is a deduction from the code: 15 s was the value measured. · **Liberar no silêncio.** O `listen` já para após 10 s sem ouvir nada. Usar esse momento evita threads e temporizadores. É uma dedução a partir do código: o valor medido foi 15 s.
3. **Measure** idle memory, first answer and next answers on the real executable. Stop here and deliver. · **Medir** memória em repouso, primeira resposta e respostas seguintes no executável real. Parar aqui e entregar.
4. **Closed grammar**, only with real recordings and the owner's approval. · **Gramática fechada**, só com gravações reais e aprovação do proprietário.

- - -

## Tests for steps 1 to 3 · Testes para os passos 1 a 3

- Starting without a model file still names what is missing. · Iniciar sem um arquivo do modelo continua dizendo o que falta.
- The model is loaded once for several phrases in a row. · O modelo é carregado uma vez para várias frases seguidas.
- Silence releases it; the next phrase loads it again and is recognized. · O silêncio o libera; a frase seguinte o carrega de novo e é reconhecida.
- The microphone stays closed while the model loads. · O microfone fica fechado enquanto o modelo carrega.
- The same recordings give exactly the same texts as before. · As mesmas gravações dão exatamente os mesmos textos de antes.
- Idle memory at or below 100 MB, and the first answer within 3 s after the phrase ends. **Proposed limits**, not the owner's. · Memória em repouso de até 100 MB e primeira resposta em até 3 s após o fim da frase. **Limites propostos**, não do proprietário.

- - -

## Dependencies, licenses and risks · Dependências, licenças e riscos

| | Steps 1 to 3 · Passos 1 a 3 | Step 4 · Passo 4 |
| --- | --- | --- |
| New packages · Pacotes novos | None · Nenhum | ONNX Runtime (MIT), also runs Silero · também executa o Silero |
| New model · Modelo novo | None · Nenhum | Omnilingual CTC 300M, Apache-2.0, 366 MB; Silero VAD, MIT, 1.3 MB · 1,3 MB |
| Main risk · Risco principal | The first command after a silence takes about 1.8 s more, which can put it above the 2 s goal · O primeiro comando após um silêncio leva cerca de 1,8 s a mais, o que pode passar da meta de 2 s | It answers people who did not call it, and does not reduce undue actions · Responde a quem não o chamou e não reduz as ações indevidas |
| Other risk · Outro risco | Constant conversation keeps the model loaded and nothing is saved · Conversa constante mantém o modelo carregado e nada se economiza | Two models to load, distribute and keep up to date · Dois modelos para carregar, distribuir e manter |

Full list · Lista completa: [LICENSES.md](LICENSES.md).

- - -

## Acceptance · Aceite

The goals did not change. A candidate must show, with voices never used before: · As metas não mudaram. Uma candidata precisa mostrar, com vozes nunca usadas:

- 95% or more of calls heard and of right commands, in each language; · 95% ou mais dos chamados ouvidos e dos comandos certos, em cada idioma;
- no wrong or undue action, including similar words and invalid commands; · nenhuma ação errada ou indevida, incluindo palavras parecidas e comandos inválidos;
- 95% of answers within 2 seconds; the owner accepted, on 26 December 2026, about 1.8 s more only on the first command after a silence; · 95% das respostas em até 2 segundos; o proprietário aceitou, em 26/12/2026, cerca de 1,8 s a mais só no primeiro comando após um silêncio;
- no answer to people who did not call VOX (**proposed**; alpha.2 gave none in 6.7 h); · nenhuma resposta a quem não chamou o VOX (**proposto**; a alpha.2 não deu nenhuma em 6,7 h);
- lower idle use and no network. · menor consumo em repouso e nenhuma rede.

Still untested: stuttering and self-correction, television and sung music, a bad microphone, real distances, and both languages in one phrase. · Ainda sem teste: gagueira e autocorreção, televisão e música cantada, microfone ruim, distâncias reais e os dois idiomas na mesma frase.

- - -

## Open questions · Questões pendentes

- How does VOX behave with real people? No recording exists. **Needs the owner:** authorization to record. · Como o VOX se comporta com pessoas reais? Não há gravações. **Depende do proprietário:** autorização para gravar.
- With or without the VOX detector? It needs more phrases and real voices. · Com ou sem o detector de VOX? Exige mais frases e vozes reais.
- Who trained Silero VAD on what? Its data is not published. · Com quais dados o Silero VAD foi treinado? Não são publicados.

Reproduce · Reproduzir: [README.md](README.md). Settings fixed before the second round · Configurações fixadas antes da segunda rodada: commit `2349abb`.

**This is a technical delivery, not a homologation.** · **Esta é uma entrega técnica, não uma homologação.**
