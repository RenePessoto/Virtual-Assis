# Open source comparison · Comparação de projetos abertos

> **Preliminary.** The second round of tests is still running; items marked ⏳ are not final. · **Preliminar.** A segunda rodada de testes ainda está em execução; itens com ⏳ não são finais.

Twelve projects, checked at their sources on 25 December 2026. Only the four of priority 1 were run; the others were read, not installed. · Doze projetos, conferidos na fonte em 25/12/2026. Só os quatro da prioridade 1 foram executados; os demais foram lidos, não instalados.

- - -

## Priority 1: tested here · Prioridade 1: testados aqui

| | Sherpa-ONNX 2.0.4 | Vosk 0.3.45 | openWakeWord 0.6.0 | Silero VAD 6.3 |
| --- | --- | --- | --- | --- |
| Role for VOX · Papel no VOX | Runs the models; keyword spotting · Executa os modelos; detecção de palavra | Closed commands · Comandos fechados | Detector of the word VOX · Detector da palavra VOX | Where speech starts and ends · Onde a fala começa e termina |
| Code license · Licença do código | Apache-2.0 | Apache-2.0 | Apache-2.0 | MIT |
| Model license · Licença dos modelos | Each its own; the `zh-en` detector states none · Cada um tem a sua; o detector `zh-en` não informa | Small ones: Apache-2.0. Large Portuguese: **GPLv3** · Pequenos: Apache-2.0. Português grande: **GPLv3** | Ready-made: **CC BY-NC-SA 4.0**; feature files unclear · Prontos: **CC BY-NC-SA 4.0**; arquivos de características incertos | MIT |
| Training data · Dados de treino | Varies by model · Varia por modelo | Not detailed for Portuguese · Não detalhados para o português | Some sets are non-commercial · Alguns conjuntos são não comerciais | Not published · Não publicados |
| Maintenance · Manutenção | Very active; release on 2026-12-09 · Muito ativa | Commits in December 2026, but the Python package is from 2022 · Commits em dezembro de 2026, mas o pacote Python é de 2022 | Slow: last release in 2024-02 · Lenta: última versão em 2024-02 | Active; release on 2026-11-23 · Ativa |
| Windows, Python 3.12 and · e 3.13 | **Ran on both · Executado nos dois** | **Ran on both · Executado nos dois** | **Ran on both · Executado nos dois** | **Ran on both · Executado nos dois** |
| C# and · e .NET | **Ran on .NET 10** (official package · pacote oficial) | **Ran on .NET 10** (package 0.3.38, from 2022 · pacote 0.3.38, de 2022) | No official package; ONNX files can be used · Sem pacote oficial; arquivos ONNX podem ser usados | Official example, not run · Exemplo oficial, não executado |
| Brazilian Portuguese · Português brasileiro | Yes with Parakeet and Omnilingual; no detector · Sim com Parakeet e Omnilingual; nenhum detector | Yes, weak in open speech · Sim, fraco em fala livre | Officially English only; trained here · Oficialmente só inglês; treinado aqui | Any language · Qualquer idioma |
| Offline | Yes · Sim | Yes · Sim | Yes · Sim | Yes · Sim |
| Cost while idle · Custo em repouso | Detector: 3.4% of a core, 61 MB · Detector: 3,4% de um núcleo, 61 MB | — | 5.5% of a core, 40 MB · 5,5% de um núcleo, 40 MB | 0.7% of a core¹ · 0,7% de um núcleo¹ |
| Measured result · Resultado medido | Detector misses 74% of calls, zero false ones · Detector perde 74% dos chamados, zero falsos | 0.06 s per command, but less precise in English · 0,06 s por comando, mas menos preciso em inglês | Hears 58% of calls, 21 false per hour · Ouve 58% dos chamados, 21 falsos por hora | Found 484 of 484 phrases, cut none · Achou 484 de 484 frases, não cortou nenhuma |
| Decision · Decisão | **Keep** as the engine; **no** as the detector · **Manter** como motor; **não** como detector | **Reserve**, for weak computers · **Reserva**, para computadores fracos | **Not now**: precision and license · **Agora não**: precisão e licença | **Candidate** ⏳ · **Candidato** ⏳ |

¹ Python processing time divided by sound time, with other tests on the same computer. · Tempo de processamento em Python dividido pelo tempo de som, com outros testes no mesmo computador.

- - -

## Priority 2: references · Prioridade 2: referências

| Project · Projeto | License · Licença | State · Estado | What can be reused · O que se aproveita | Verdict · Conclusão |
| --- | --- | --- | --- | --- |
| [speech-to-phrase](https://github.com/OHF-Voice/speech-to-phrase) | Apache-2.0 | Active, moved to `OHF-Voice/apps` · Ativo, mudou para `OHF-Voice/apps` | The idea: compare the sound with a closed list of phrases. The new version swapped Kaldi for a constrained CTC decoder, the same family as our closed grammar · A ideia: comparar o som com uma lista fechada de frases. A nova versão trocou o Kaldi por um decodificador CTC restrito, da mesma família da nossa gramática fechada | **Best reference.** No Portuguese model in the new version; made for Linux and Docker · **Melhor referência.** Sem modelo de português na nova versão; feito para Linux e Docker |
| [rhasspy3](https://github.com/rhasspy/rhasspy3) | MIT | Archived; last code in 2023 · Arquivado; último código em 2023 | Each stage as a replaceable part · Cada etapa como peça substituível | Reading only · Só leitura |
| [rhasspy](https://github.com/rhasspy/rhasspy) | MIT | Archived; last version in 2021 · Arquivado; última versão em 2021 | Commands written as a grammar · Comandos escritos como gramática | Reading only · Só leitura |
| [glassist-wakeword-trainer](https://github.com/gustavomorozi/glassist-wakeword-trainer) | MIT; needs non-commercial base models · exige modelos-base não comerciais | October 2026, no releases, one author · Outubro de 2026, sem versões, um autor | Brazilian; trains with the user's voice and mines hard sounds. Its author warns that words with fewer than three syllables fire by mistake · Brasileiro; treina com a voz do usuário e busca sons difíceis. O autor avisa que palavras com menos de três sílabas disparam por engano | Method yes, program no: its voice generation uses an online service · Método sim, programa não: a geração de voz usa um serviço online |
| [waketorch](https://github.com/alejandrolopezdata/waketorch) | Apache-2.0 | 0.1.0, in progress, one author · 0.1.0, em construção, um autor | Trains its own small model with 30 to 50 real recordings, without the openWakeWord license issue · Treina um modelo próprio com 30 a 50 gravações reais, sem o problema de licença do openWakeWord | Look again when there are real recordings · Rever quando houver gravações reais |
| [0xD34D/microWakeWord](https://github.com/0xD34D/microWakeWord) | Apache-2.0 | Copy stopped in 2024; the active one is [OHF-Voice/micro-wake-word](https://github.com/OHF-Voice/micro-wake-word) · Cópia parada em 2024; o ativo é o da OHF-Voice | Very small models · Modelos muito pequenos | No: made for microcontrollers, needs TensorFlow · Não: feito para microcontroladores, exige TensorFlow |
| [jiwer](https://github.com/jitsi/jiwer) | Apache-2.0 | Stable; 4.0.0 in 2025 · Estável; 4.0.0 em 2025 | Word error rate · Taxa de erro por palavra | Only for open dictation; here arguments are checked exactly · Só para ditado livre; aqui os argumentos são conferidos exatamente |
| [wyoming-vosk](https://github.com/rhasspy/wyoming-vosk) | MIT | Active in 2026, no Python package · Ativo em 2026, sem pacote Python | Correcting the text to the closest accepted phrase; alternative spellings for words outside the vocabulary · Corrigir o texto para a frase aceita mais próxima; grafias alternativas para palavras fora do vocabulário | Idea only: approximation by text also brings "fox" closer to "vox" · Só a ideia: a aproximação por texto também leva "fox" para "vox" |

- - -

## Pipelines, two unseen rounds · Caminhos, duas rodadas inéditas

Each round ran once, with settings fixed before. The second uses other voices (Kokoro) and the same phrases. · Cada rodada foi executada uma vez, com configurações fixadas antes. A segunda usa outras vozes (Kokoro) e as mesmas frases.

| | alpha.2 (Parakeet) | Detector + closed CTC + Parakeet · Detector + CTC fechado + Parakeet | Hybrid without detector · Híbrido sem detector |
| --- | --- | --- | --- |
| Portuguese, round 1 · Português, rodada 1 | 42.3% (440) | 73.9% | — |
| Portuguese, round 2 · Português, rodada 2 | 46.2% (132) | **75.8%** | 69.7% |
| English, round 1 · Inglês, rodada 1 | **68.3%** (704) | 60.7% | — |
| English, round 2 · Inglês, rodada 2 | 70.2% (352) | **84.9%** | 84.1% |
| Undue action without VOX, round 1 · Ação indevida sem VOX, rodada 1 | **68** of · de 468 | 83 | — |
| Undue action without VOX, round 2 · Ação indevida sem VOX, rodada 2 | 26 of · de 198 | 33 | 26 |
| Wrong action on a command, round 2 · Ação errada em comando, rodada 2 | **22** of · de 484 | 28 | 28 |
| Time, median / 95th, round 2 · Tempo, mediana / percentil 95, rodada 2 | **0.32 / 0.42 s** | 0.89 / 1.52 s | 0.90 / 1.50 s |
| Actions in 6.7 h of real speech · Ações em 6,7 h de fala real | **0** | 1 | ⏳ |

**No pipeline meets the goals** of 95% right and zero undue actions. The advantage in Portuguese appeared in both rounds; the one in English did not. · **Nenhum caminho atinge as metas** de 95% de acertos e zero ações indevidas. A vantagem em português apareceu nas duas rodadas; a do inglês, não.

- - -

## Finding where the phrase ends · Achar onde a frase termina

484 phrases inside a continuous sound, recognized by alpha.2 after the cut. · 484 frases dentro de um som contínuo, reconhecidas pela alpha.2 após o corte.

| | Volume, as today · Volume, como hoje | Silero VAD, 0.5 s |
| --- | --- | --- |
| Phrases found · Frases achadas | 461 | **484** |
| Phrases cut · Frases cortadas | 7 | **0** |
| Right commands · Comandos certos | **304** | 300 |
| Wait after the phrase, median / 95th · Espera após a frase, mediana / percentil 95 | 0.56 / **0.74 s** | 0.54 / 2.74 s |
| The same with other voices behind · O mesmo com outras vozes ao fundo | 0.54 / **0.74 s** | 1.24 / 3.20 s |
| Triggers in silence and noise · Disparos em silêncio e ruído | ⏳ | ⏳ |

Silero misses nothing, but that alone does not produce more right commands: the phrases it recovers do not become right commands. With other people talking it also takes longer to notice the end, because it hears speech, not who is speaking. · O Silero não perde nada, mas isso sozinho não gera mais acertos: as frases que ele recupera não chegam a virar comandos certos. Com outras pessoas falando ele também demora mais a perceber o fim, porque reconhece fala, não quem fala.

- - -

## Limits · Limites

- No real person said VOX. All calls are synthetic. · Nenhuma pessoa real disse VOX. Todos os chamados são sintéticos.
- Round 2 has only 3 Portuguese voices and reuses the phrases of round 1. · A rodada 2 tem só 3 vozes em português e repete as frases da rodada 1.
- Results reported by the projects' authors were not repeated here. · Resultados informados pelos autores dos projetos não foram repetidos aqui.
- Compatibility was checked by transcribing one recording, or loading the model, on each version. It is not a full test. · A compatibilidade foi conferida transcrevendo uma gravação, ou carregando o modelo, em cada versão. Não é um teste completo.
