# Voice evaluation · Avaliação de voz

Measurements made for VOX 0.1.0-alpha.2 on 24 December 2026. · Medições feitas para o VOX 0.1.0-alpha.2 em 24/12/2026.

**Choice:** Sherpa-ONNX with Parakeet v3 for recognition, Windows voices for speech. **Expect to repeat commands:** with new synthetic voices, the chosen engine understood 49 of 88.

**Escolha:** Sherpa-ONNX com Parakeet v3 para reconhecimento, vozes do Windows para a fala. **Será preciso repetir comandos:** com vozes sintéticas novas, o motor escolhido entendeu 49 de 88.

- - -

## Method · Método

- **No real voice was used.** All audio was generated on the computer, and none was sent anywhere. · **Nenhuma voz real foi usada.** Todo o áudio foi gerado no computador e nada foi enviado.
- **Tuning set:** 252 recordings, 6 voices, 42 phrases. The accepted words and the wake-word boost were adjusted by looking at it. · **Conjunto de ajuste:** 252 gravações, 6 vozes, 42 frases. As palavras aceitas e o reforço de "VOX" foram ajustados olhando para ele.
- **New set:** 128 recordings, 4 other voices, 32 phrases, most of them different. It was used after the adjustments, and nothing was changed because of it. · **Conjunto novo:** 128 gravações, 4 outras vozes, 32 frases, a maioria diferente. Foi usado depois dos ajustes, e nada foi alterado por causa dele.
- Half of each set has noise added, 10 dB below the voice. · Metade de cada conjunto tem ruído adicionado, 10 dB abaixo da voz.
- A command counts as correct when VOX would do the right thing. For searches, the words searched are not checked. · Um comando conta como certo quando o VOX faria a coisa certa. Nas pesquisas, as palavras pesquisadas não são conferidas.
- Notebook with Intel i7-1255U, 4 threads, no graphics card. · Notebook com Intel i7-1255U, 4 threads, sem placa gráfica.

- - -

## Recognition · Reconhecimento

Commands understood · Comandos entendidos

| | Parakeet v3 | Whisper `base` | Whisper `tiny` |
| --- | --- | --- | --- |
| **New set · Conjunto novo** | **49/88** | 42/88 | 36/88 |
| Portuguese · Português | 26/44 | 17/44 | 12/44 |
| English · Inglês | 23/44 | 25/44 | 24/44 |
| **Tuning set · Conjunto de ajuste** | **128/156** | 114/156 | 97/156 |
| Portuguese · Português | 56/78 | 44/78 | 28/78 |
| English · Inglês | 72/78 | 70/78 | 69/78 |
| Wrong action on a command, both sets · Ação errada em um comando, os dois conjuntos | 2/244 | 2/244 | 1/244 |
| Action without a command, both sets · Ação sem comando, os dois conjuntos | 0/136 | 0/136 | 1/136 |
| Invented words in silence · Palavras inventadas no silêncio | No · Não | No · Não | "VOX" |

Cost · Custo

| | Parakeet v3 | Whisper `base` | Whisper `tiny` |
| --- | --- | --- | --- |
| Time per phrase, median · Tempo por frase, mediana | 0.4 s | 1.6 s | 0.8 s |
| Time per phrase, 95th percentile · percentil 95 | 0.5 s | 2.4 s | 1.3 s |
| Loading · Carga | 2–4 s | 0.7 s | 0.6 s |
| Peak memory · Memória máxima | 900 MB | 330 MB | 235 MB |
| Model on disk · Modelo em disco | 672 MB | 145 MB | 75 MB |
| Model license · Licença do modelo | CC BY 4.0 | MIT | MIT |
| Engine license · Licença do motor | Apache-2.0 | MIT | MIT |

Whisper ran with Faster Whisper 1.2.1, int8, the word "VOX" as a hint, and a second attempt in the other language when unsure. Parakeet ran with Sherpa-ONNX 2.0.4, int8, and a boost for "VOX".

O Whisper usou o Faster Whisper 1.2.1, int8, a palavra "VOX" como dica e uma segunda tentativa no outro idioma em caso de dúvida. O Parakeet usou o Sherpa-ONNX 2.0.4, int8, e um reforço para "VOX".

### First round · Primeira rodada

Before the command rules existed, 168 of the tuning recordings were compared word by word, at first with the default settings. Processor time per phrase and word error rate:

Antes das regras de comando, 168 das gravações de ajuste foram comparadas palavra por palavra, com as configurações iniciais. Tempo de processador por frase e taxa de erro por palavra:

| Engine · Motor | CPU | Portuguese, clean / noise · Português, limpo / ruído | English, clean / noise · Inglês, limpo / ruído |
| --- | --- | --- | --- |
| Parakeet v3, no boost · sem reforço | 4.6 s | 17.9 / 26.3% | 13.0 / 31.9% |
| Faster Whisper `base`, hint · com dica | 8.3 s | 28.2 / 39.1% | 6.5 / 8.7% |
| Faster Whisper `tiny`, hint · com dica | 5.1 s | 40.4 / 66.0% | 10.1 / 13.8% |
| Sherpa-ONNX, Whisper `base` | 3.7 s | 37.2 / 53.2% | 14.5 / 37.7% |
| Sherpa-ONNX, Whisper `tiny` | 1.8 s | 72.4 / 75.6% | 81.2 / 132.6% |

### Why Parakeet · Por que o Parakeet

It leads in Portuguese in both sets and answers sooner. The advantage on new voices is modest, Whisper `base` is slightly ahead in English, and the cost in disk and memory is much higher. A test with real voices may change this decision.

Ele lidera em português nos dois conjuntos e responde antes. A vantagem com vozes novas é modesta, o Whisper `base` fica um pouco à frente em inglês, e o custo em disco e memória é bem maior. Um teste com vozes reais pode mudar esta decisão.

### Where it fails · Onde falha

- "VOX" said alone was understood in 5 of 20 recordings. With a command after it, 172 of 224. · "VOX" dito sozinho foi entendido em 5 de 20 gravações. Com um comando depois, em 172 de 224.
- Results depend heavily on the voice: from 9 of 26 to 25 of 26. · O resultado depende muito da voz: de 9 em 26 a 25 em 26.
- Very short words, such as "oi", "hi" and "quit", are the hardest. Some are written in Cyrillic letters. · Palavras muito curtas, como "oi", "hi" e "quit", são as mais difíceis. Algumas são escritas em letras cirílicas.
- Stronger boost is worse: at 5 the word is repeated in English phrases; at 8 it is heard in silence. · Reforço maior piora: em 5 a palavra se repete em frases em inglês; em 8 ela é ouvida no silêncio.

Every phrase and what Parakeet heard are in [the recognition record](evidence/alpha2_recognition.csv). · Cada frase e o que o Parakeet ouviu estão no [registro de reconhecimento](evidence/alpha2_recognition.csv).

- - -

## Speech · Síntese

Eight answers, five times each, written to memory without playing. · Oito respostas, cinco vezes cada, geradas em memória sem tocar.

| | Windows voices · Vozes do Windows | Piper 1.9.2, medium |
| --- | --- | --- |
| Time to generate, median · Tempo para gerar, mediana | 0.01 s | 0.14 s |
| Loading · Carga | 0.2–0.4 s | 1.1–1.3 s |
| Processor per answer · Processador por resposta | 0.02 s | 1.4 s |
| Peak memory · Memória máxima | 60–70 MB | 260 MB |
| Extra size · Tamanho extra | none · nenhum | about 60 MB per voice, plus the library · cerca de 60 MB por voz, mais a biblioteca |
| License · Licença | pyttsx3: MPL-2.0 | GPL-3.0-or-later |

The Windows voices were measured directly, through the same system interface that pyttsx3 uses. **Naturalness was not evaluated:** it needs listeners.

As vozes do Windows foram medidas diretamente, pela mesma interface do sistema que o pyttsx3 usa. **A naturalidade não foi avaliada:** ela exige ouvintes.

- - -

## Limits of this evaluation · Limites desta avaliação

- Synthetic voices do not represent real speech, accents, rooms or microphones. · Vozes sintéticas não representam fala, sotaques, ambientes ou microfones reais.
- Nobody listened to the recordings. Some synthetic voices may pronounce "VOX" badly, and part of the errors may come from that. · Ninguém ouviu as gravações. Algumas vozes sintéticas podem pronunciar mal "VOX", e parte dos erros pode vir disso.
- The noise is artificial and constant. · O ruído é artificial e constante.
- One computer was used. Times vary with other programs open. · Foi usado um único computador. Os tempos variam com outros programas abertos.
- No minimum accuracy was defined before measuring. · Nenhuma precisão mínima foi definida antes de medir.
