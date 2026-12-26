# Voice architecture recommendation · Recomendação de arquitetura de voz

**Do not replace the alpha.2 recognizer now.** No combination tested met the goals. One small change is worth making (loading on demand), and one missing piece decides everything else: recordings of real people saying VOX.

**Não substituir o reconhecedor da alpha.2 agora.** Nenhuma combinação testada atingiu as metas. Uma mudança pequena vale a pena (carregar sob demanda), e uma peça que falta decide todo o resto: gravações de pessoas reais dizendo VOX.

> First round. A second one, with other voices, is in the [comparison](OPEN_SOURCE_COMPARISON.md); there the closed grammar was also better in English. The current advice is in [CODEX_RECOMMENDATION.md](CODEX_RECOMMENDATION.md). · Primeira rodada. Uma segunda, com outras vozes, está na [comparação](OPEN_SOURCE_COMPARISON.md); nela a gramática fechada também foi melhor em inglês. A recomendação atual está em [CODEX_RECOMMENDATION.md](CODEX_RECOMMENDATION.md).

- - -

## Goals · Metas

Validation set, one single run, voices never used before. · Conjunto de validação, uma única execução, vozes nunca usadas.

| Goal · Meta | alpha.2 | Best alternative · Melhor alternativa | Met? · Atingida? |
| --- | --- | --- | --- |
| Activation ≥ 95% · Ativação ≥ 95% | 58–65%¹ | 75.4%, with 94 false per hour · com 94 falsas por hora | **No · Não** |
| Correct in Portuguese ≥ 95% · Certos em português ≥ 95% | 42.3% (38–47%) | 73.9% (70–78%) | **No · Não** |
| Correct in English ≥ 95% · Certos em inglês ≥ 95% | 68.3% (65–72%) | 60.7% (57–64%) | **No · Não** |
| No wrong or undue action · Nenhuma ação errada ou indevida | 119 | 159 | **No · Não** |
| Latency, 95th percentile ≤ 2 s · Latência, percentil 95 ≤ 2 s | 0.6 s | 2.0 s² | alpha.2 yes; alternative no · alpha.2 sim; alternativa não |
| Lower idle use · Menor consumo em repouso | 768 MB, 0.3% CPU | 72 MB, 5% CPU | **Memory only · Só memória** |
| Fully offline · Totalmente offline | Yes · Sim | Yes · Sim | **Yes · Sim** |

¹ Not measured directly: the lower number is the share of right answers, the higher one is the share of phrases that got any answer. · Não medido diretamente: o número menor é a parcela de respostas certas; o maior, a de frases que tiveram alguma resposta.
² 2.02 s, measured while another experiment used the same computer. Loading time is not included. · 2,02 s, medidos enquanto outro experimento usava o mesmo computador. O tempo de carga não está incluído.

"Best alternative" is the trained detector at 0.1, a closed grammar over the sound (Omnilingual CTC) and Parakeet for searches and doubtful cases. · "Melhor alternativa" é o detector treinado a 0,1, uma gramática fechada sobre o som (Omnilingual CTC) e o Parakeet para pesquisas e casos duvidosos.

- - -

## Pipelines compared · Caminhos comparados

| Validation · Validação | alpha.2 | Detector + Parakeet | Detector + closed CTC + Parakeet | Detector + Vosk |
| --- | --- | --- | --- | --- |
| Portuguese, right · Português, certos (440) | 42.3% | 55.2% | **73.9%** | 45.2% |
| English, right · Inglês, certos (704) | **68.3%** | 43.0% | 60.7% | 33.1% |
| Wrong action on a command · Ação errada em um comando (1144) | **51** | 70 | 75 | 61 |
| — of these, only an unnecessary answer · destas, só uma resposta desnecessária | 26 | 41 | 44 | 33 |
| — of these, wrong search or site · destas, pesquisa ou site errado | 25 | 29 | 31 | 28 |
| Action on an invalid command · Ação em comando inválido (260) | **0** | 15 | 1 | 3 |
| Undue action, phrase without VOX · Ação indevida, frase sem VOX (468) | **68** | 84 | 83 | 85 |
| Actions in 6.7 h of real speech · Ações em 6,7 h de fala real | **0** | — | 1 | — |
| Invalid commands answered with "I did not understand" · Comandos inválidos respondidos com "não entendi" (260) | 130 | 148 | **194** | 160 |

Search terms are checked word by word here, so "resultados" for "resultado" counts as wrong. · Os termos de pesquisa são conferidos palavra por palavra aqui; "resultados" no lugar de "resultado" conta como erro.

- - -

## What the evidence says · O que as evidências dizem

1. **The word VOX is the bottleneck.** In English, the alternative understood 90% of the commands whose VOX was detected (427 of 476). It lost 228 before trying, because the detector did not wake up. · **A palavra VOX é o gargalo.** Em inglês, a alternativa entendeu 90% dos comandos cujo VOX foi detectado (427 de 476). Perdeu 228 antes de tentar, porque o detector não acordou.
2. **A closed grammar helps Portuguese.** It compares the sound with the commands VOX accepts, instead of guessing free text in 25 languages. No closed command was swapped for another in the validation. · **A gramática fechada ajuda o português.** Ela compara o som com os comandos que o VOX aceita, em vez de adivinhar texto livre em 25 idiomas. Nenhum comando fechado foi trocado por outro na validação.
3. **Synthetic voices are not enough** to train or to approve a detector: results fell from 86% to 58% just by changing the voice generator. · **Vozes sintéticas não bastam** para treinar nem para aprovar um detector: o resultado caiu de 86% para 58% só com a troca do gerador de vozes.
   The best alternative shows the same: in English it went from 94% on the tuning set to 61% on the validation. · A melhor alternativa mostra o mesmo: em inglês, foi de 94% no conjunto de ajuste para 61% na validação.
4. **Long searches remain fragile.** Every site wrongly opened by alpha.2 or by the best alternative, on a command, was a search with a misheard word. · **Pesquisas longas continuam frágeis.** Todo site aberto por engano pela alpha.2 ou pela melhor alternativa, em um comando, foi uma pesquisa com uma palavra mal ouvida.

- - -

## Recommendation · Recomendação

### 1. Load the model on demand, triggered by volume · Carregar o modelo sob demanda, pelo volume

Keep the alpha.2 recognition. Load Parakeet when someone starts to speak and unload it after about 15 seconds of silence. No detector is needed. · Manter o reconhecimento da alpha.2. Carregar o Parakeet quando alguém começar a falar e descarregá-lo após cerca de 15 segundos de silêncio. Não é preciso detector.

- **Benefit · Benefício:** idle memory from 768 MB to at most 72 MB; same precision, since the model is the same; no new dependency. · memória em repouso de 768 MB para no máximo 72 MB; mesma precisão, pois o modelo é o mesmo; nenhuma dependência nova.
- **Disadvantage · Desvantagem:** about 1.8 s more on the first command. In a room with constant conversation the model stays loaded and nothing is saved. · cerca de 1,8 s a mais no primeiro comando. Em um ambiente com conversa constante o modelo fica carregado e nada se economiza.
- **Risk · Risco:** low. · baixo.
- **Evidence · Evidência:** strategy C was measured with a detector as the trigger. Using the volume instead is a deduction and must be measured by whoever implements it. · a estratégia C foi medida com um detector como gatilho. Usar o volume é uma dedução e deve ser medido por quem implementar.

### 2. Decide about the similar words · Decidir sobre as palavras parecidas

Removing "Fox", "Box" and the others eliminates all undue actions seen in alpha.2 and costs 34 right commands of 440 in Portuguese and 163 of 704 in English. It is a choice between safety and convenience, and it belongs to the owner. · Remover "Fox", "Box" e as demais elimina todas as ações indevidas vistas na alpha.2 e custa 34 comandos certos de 440 em português e 163 de 704 em inglês. É uma escolha entre segurança e conveniência, e cabe ao proprietário.

### 3. Record real voices before any new detector · Gravar vozes reais antes de qualquer novo detector

A few consenting people, both languages, different microphones and distances. Without this, no wake word result can be trusted, good or bad. Requires explicit authorization, because it means opening a microphone. · Algumas pessoas que consintam, os dois idiomas, microfones e distâncias diferentes. Sem isso, nenhum resultado de ativação é confiável, bom ou ruim. Exige autorização explícita, porque significa abrir um microfone.

### 4. Only then, revisit the closed grammar · Só depois, retomar a gramática fechada

It is the most promising piece for precision, but today it would trade fewer errors in Portuguese for more in English. · É a peça mais promissora para a precisão, mas hoje trocaria menos erros em português por mais erros em inglês.

- **Cost · Custo:** 423 MB more while in use, 366 MB more to distribute, about 0.7 s per command. · 423 MB a mais durante o uso, 366 MB a mais para distribuir, cerca de 0,7 s por comando.

### An idea to study, not a proposal to rename · Uma ideia para estudar, não uma proposta de troca de nome

A longer call that keeps the name, such as "Ei, VOX" / "Hey, VOX", gives a detector more sound to work with. It was **not tested**, and it changes how people call VOX, so it depends on the owner's authorization. · Um chamado mais longo que mantém o nome, como "Ei, VOX" / "Hey, VOX", dá mais som ao detector. **Não foi testado** e muda a forma de chamar o VOX, então depende da autorização do proprietário.

- - -

## Not recommended · Não recomendado

- **Trained detector as it is · Detector treinado como está:** 21 false activations per hour at 0.5. · 21 falsas ativações por hora a 0,5.
- **Sherpa-ONNX KWS as the only trigger · Como único gatilho:** zero false activations, but misses 74% of the calls. · zero falsas ativações, mas perde 74% dos chamados.
- **Vosk with a closed grammar · Vosk com gramática fechada:** very light and fast, but less precise in English, and it cannot do free searches. · muito leve e rápido, mas menos preciso em inglês, e não faz pesquisas livres.
- **Whisper with a closed grammar · Whisper com gramática fechada:** 4.7 s per command. · 4,7 s por comando.

- - -

## Limits of this research · Limites desta pesquisa

- **No real person said VOX.** Every call is synthetic. Only the false activations use real voices. · **Nenhuma pessoa real disse VOX.** Todo chamado é sintético. Só as falsas ativações usam vozes reais.
- Validation Portuguese has a single voice generator, with 10 voices. · O português da validação tem um único gerador de vozes, com 10 vozes.
- Real speech is people reading, not a living room with television and children. · A fala real é de pessoas lendo, não uma sala com televisão e crianças.
- The microphone was not opened and no action was carried out. This is **not** a homologation. · O microfone não foi aberto e nenhuma ação foi executada. Isto **não** é uma homologação.

- - -

Details · Detalhes: [errors · erros](VOICE_ERROR_ANALYSIS.md), [wake word · ativação](WAKE_WORD_EVALUATION.md), [resources · recursos](RESOURCE_BENCHMARK.md), [licenses · licenças](LICENSES.md).
