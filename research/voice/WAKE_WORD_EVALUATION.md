# Wake word evaluation · Avaliação da palavra de ativação

Can a small specialized detector hear "VOX" better than the full recognizer? · Um detector pequeno e especializado ouve "VOX" melhor que o reconhecedor completo?

**No candidate is ready.** The one that hears VOX most often also wakes up for ordinary speech many times per hour. The one that never wakes up by mistake misses three of every four calls. The goal of 95% activation was **not met**.

**Nenhum candidato está pronto.** O que mais ouve VOX também acorda com conversa comum muitas vezes por hora. O que nunca acorda por engano perde três de cada quatro chamados. A meta de 95% de ativação **não foi atingida**.

- - -

## Results on voices never used before · Resultados com vozes nunca usadas

One single run, with the settings fixed beforehand ([protocol](data/PROTOCOL.md)). · Uma única execução, com as configurações fixadas antes ([protocolo](data/PROTOCOL.md)).

| Detector | VOX heard · VOX ouvido (1404) | Portuguese · Português | English · Inglês | Similar words · Palavras parecidas (312) | False per hour · Falsas por hora |
| --- | --- | --- | --- | --- | --- |
| Trained, threshold 0.1 · Treinado, limiar 0,1 | 75.4% | 91.3% | 65.5% | 77.9% | 94.3 |
| Trained, 0.5 · Treinado, 0,5 | 57.7% | 73.2% | 48.0% | 51.6% | 21.3 |
| Trained, 0.9 · Treinado, 0,9 | 44.2% | 52.6% | 39.0% | 33.7% | 4.7 |
| Sherpa-ONNX KWS `gigaspeech`, boosted · reforçado | 41.9% | 34.8% | 46.4% | 7.7% | 5.1 |
| Sherpa-ONNX KWS `zh-en` | 25.9% | 36.7% | 19.1% | 4.8% | **0.0** |

- "False per hour" comes from **14.2 hours of real people** reading aloud in both languages, none saying VOX. With zero events in that time, the true rate may still be up to 0.21 per hour (95% confidence). · "Falsas por hora" vem de **14,2 horas de pessoas reais** lendo em voz alta nos dois idiomas, sem ninguém dizer VOX. Com zero ocorrências nesse tempo, a taxa real ainda pode chegar a 0,21 por hora (95% de confiança).
- "VOX heard" comes only from **synthetic voices**. Real voices may be better or worse. · "VOX ouvido" vem só de **vozes sintéticas**. Vozes reais podem ser melhores ou piores.
- In 40 minutes of silence, white noise, hum and clicks, only the trained detector at 0.1 woke up: 14 times, all with clicks. · Em 40 minutos de silêncio, ruído branco, zumbido e cliques, só o detector treinado a 0,1 acordou: 14 vezes, todas com cliques.

By sound condition, trained detector at 0.5: clean 69%, white noise 54%, echo 54%, people talking behind 30%. · Por condição de som, detector treinado a 0,5: limpo 69%, ruído branco 54%, eco 54%, pessoas falando ao fundo 30%.

- - -

## Why VOX is hard · Por que VOX é difícil

- It is a single short syllable, with about half a second of sound. Common wake phrases have three or more syllables. · É uma única sílaba curta, com cerca de meio segundo de som. Frases de ativação comuns têm três ou mais.
- Its neighbors are ordinary words: "voz", "vós", "fox", "box", "fax", "works". · Suas vizinhas são palavras comuns: "voz", "vós", "fox", "box", "fax", "works".
- Of 3,000 real Portuguese words spoken alone, 467 woke the trained detector at 0.5. Of 3,000 English ones, 245 did. · De 3.000 palavras reais em português ditas isoladas, 467 acordaram o detector treinado a 0,5. De 3.000 em inglês, 245.

- - -

## Training on synthetic voices did not carry over · O treino com vozes sintéticas não se transferiu

On the tuning set, whose voices come from the same generator used in training, the detector at 0.5 heard 85.8%. On the validation set, where most voices come from another generator, it heard 57.7%. · No conjunto de ajuste, cujas vozes vêm do mesmo gerador usado no treino, o detector a 0,5 ouviu 85,8%. No de validação, em que a maioria das vozes vem de outro gerador, ouviu 57,7%.

It learned how one generator says VOX, more than how people say it. More synthetic examples of the same kind should not be expected to fix this. **Real voices are needed**, recorded with consent.

Ele aprendeu como um gerador diz VOX, mais do que como as pessoas dizem. Não se deve esperar que mais exemplos sintéticos do mesmo tipo resolvam. **São necessárias vozes reais**, gravadas com consentimento.

- - -

## Cost and fit · Custo e adequação

Notebook with Intel i7-1255U, listening in real time, median of three runs. · Notebook com Intel i7-1255U, ouvindo em tempo real, mediana de três execuções.

| | Trained · Treinado | KWS `zh-en` |
| --- | --- | --- |
| Processor, of one core · Processador, de um núcleo | 5.5% | 3.4% |
| Memory added · Memória acrescentada | 40 MB | 61 MB |
| Work per 80 ms step, median / 95th · Trabalho por passo de 80 ms, mediana / percentil 95 | 4.3 / 6.7 ms | 0.5 / 10.6 ms |
| Model files · Arquivos do modelo | 3 MB | 5 MB, int8 |
| Training for a new word · Treino para uma palavra nova | Yes, on this computer · Sim, neste computador | Not needed; the word is written as text · Desnecessário; a palavra é escrita como texto |
| Windows | Works · Funciona | Works · Funciona |

The KWS `gigaspeech` model has the same size and engine; only its precision was measured. · O modelo KWS `gigaspeech` tem o mesmo tamanho e motor; só a precisão foi medida.

- - -

## What was tested · O que foi testado

- **Sherpa-ONNX keyword spotting**, with its two models that cover English. "VOX" is given in several spellings. Neither model knows Portuguese. Thresholds from 0.02 to 0.2 and boosts up to 6 were tried on the tuning set. · **Detecção de palavras do Sherpa-ONNX**, com seus dois modelos que cobrem inglês. "VOX" é fornecido em várias grafias. Nenhum deles conhece português. Limiares de 0,02 a 0,2 e reforços até 6 foram testados no conjunto de ajuste.
- **openWakeWord approach**: the two feature models it uses, plus a small network trained here with 12,000 synthetic examples of VOX, 40,000 of similar words and about 14 hours of real speech. The ready-made wake word models published by openWakeWord are non-commercial and were not used; the status of the feature files needs care too ([LICENSES.md](LICENSES.md)). · **Abordagem do openWakeWord**: os dois modelos de características que ele usa, mais uma rede pequena treinada aqui com 12.000 exemplos sintéticos de VOX, 40.000 de palavras parecidas e cerca de 14 horas de fala real. Os modelos de ativação prontos do openWakeWord são não comerciais e não foram usados; a situação dos arquivos de características também pede cuidado ([LICENSES.md](LICENSES.md)).
- **Not tested · Não testados**: LiveKit WakeWord and nanowakeword use the same idea and need a graphics card or long training; they would face the same lack of real voices. Porcupine is proprietary and needs an access key. · LiveKit WakeWord e nanowakeword usam a mesma ideia e exigem placa gráfica ou treino longo; enfrentariam a mesma falta de vozes reais. O Porcupine é proprietário e exige chave de acesso.

- - -

Data · Dados: [`results/wake`](results/wake), [`results/false_actions`](results/false_actions), [`results/resources_detectors.csv`](results/resources_detectors.csv). Licenses · Licenças: [LICENSES.md](LICENSES.md).
