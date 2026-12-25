# License matrix · Matriz de licenças

What each piece allows, read at its source on 25 December 2026. This is a technical reading, not legal advice. · O que cada peça permite, lido na fonte em 25/12/2026. É uma leitura técnica, não um parecer jurídico.

**Nothing listed here was added to the product.** Everything is free of charge and runs on the computer. · **Nada desta lista foi incluído no produto.** Tudo é gratuito e roda no computador.

- - -

## Engines and models · Motores e modelos

| Piece · Peça | License · Licença | Could go into VOX? · Poderia entrar no VOX? |
| --- | --- | --- |
| Sherpa-ONNX 2.0.4 | Apache-2.0 | Yes; already used · Sim; já usado |
| Parakeet TDT 0.6B v3 | CC BY 4.0 | Yes, with credit; already used · Sim, com crédito; já usado |
| KWS `gigaspeech` 3.3M | Apache-2.0, according to its README · segundo o README | Probably; the terms of the GigaSpeech recordings should be checked · Provavelmente; convém verificar os termos das gravações do GigaSpeech |
| KWS `zh-en` 3M | **Not stated · Não informada** | **Not before asking its authors · Não antes de consultar os autores** |
| Omnilingual ASR 300M CTC v2 | Apache-2.0 | Yes · Sim |
| Vosk 0.3.45, `small-pt-0.3`, `small-en-us-0.15` | Apache-2.0 | Yes · Sim |
| Faster Whisper 1.2.1, Whisper `base` | MIT | Yes · Sim |
| openWakeWord, code · código | Apache-2.0 | Yes · Sim |
| openWakeWord, two feature files · dois arquivos de características | **Unclear · Incerta**¹ | **Clarify first · Esclarecer antes** |
| openWakeWord, ready-made wake words · palavras prontas | CC BY-NC-SA 4.0 | No; not used · Não; não usado |
| VOX detector trained here · Detector de VOX treinado aqui | Not chosen² · Não escolhida² | Not recommended · Não recomendado |
| Silero VAD 6.3 | MIT; training data not published · dados de treino não publicados | Yes · Sim |
| Vosk, large Portuguese model · modelo grande de português | GPLv3; not used · não usado | No, without accepting its terms for the whole product · Não, sem aceitar os termos dela para o produto inteiro |
| SpeechRecognition 3.19.0 | BSD-3-Clause | Yes; already used · Sim; já usado |
| ONNX Runtime 1.32.0 | MIT | Yes · Sim |
| scikit-learn, NumPy, SciPy | BSD-3-Clause | Only used for training · Só usados no treino |

¹ The speech embedding model comes from Google under Apache-2.0. The converted files are published by openWakeWord, whose README says its included models are CC BY-NC-SA 4.0, without excluding these two. A product should ask the author or convert the original again. · O modelo de características vem do Google sob Apache-2.0. Os arquivos convertidos são publicados pelo openWakeWord, cujo README diz que os modelos incluídos são CC BY-NC-SA 4.0, sem excluir esses dois. Um produto deveria consultar o autor ou converter o original novamente.
² It is not in the repository, and depends on item 1. · Não está no repositório e depende do item 1.

- - -

## Voices used to create the recordings · Vozes usadas para criar as gravações

| Voice · Voz | License · Licença |
| --- | --- |
| Piper 1.9.2, program · programa | GPL-3.0-or-later; used only as a tool here · usado só como ferramenta |
| Piper `cadu`, `jeff`, `faber` | CC0 |
| Piper `edresson`, `libritts_r`, `vctk` | CC BY 4.0. `libritts_r` was trained from the voice `lessac`, which has its own terms · `libritts_r` foi treinada a partir da voz `lessac`, que tem termos próprios |
| Kokoro 82M 1.0 | Apache-2.0 |
| Supertonic 3 | Model: Open RAIL-M, with use restrictions. Code: MIT · Modelo: Open RAIL-M, com restrições de uso. Código: MIT |

The Piper voices `dii` and `miro` are non-commercial and were not used. · As vozes `dii` e `miro` do Piper são não comerciais e não foram usadas.

- - -

## Recordings of real people · Gravações de pessoas reais

| Set · Conjunto | License · Licença | Use · Uso |
| --- | --- | --- |
| FLEURS (Google) | CC BY 4.0 | Training, tuning and validation, in separate parts · Treino, ajuste e validação, em partes separadas |
| LibriSpeech | CC BY 4.0 | `dev-clean`: training · treino. `test-clean`: validation · validação |
| Multilingual LibriSpeech, Portuguese · português | CC BY 4.0 | Validation · Validação |
| Multilingual Spoken Words (MLCommons) | CC BY 4.0 | Validation · Validação |

All are public sets. No recording is in this repository, and none was sent anywhere. · Todos são conjuntos públicos. Nenhuma gravação está neste repositório e nenhuma foi enviada.

- - -

## Ruled out by license · Descartados pela licença

| Piece · Peça | Reason · Motivo |
| --- | --- |
| Porcupine (Picovoice) | Proprietary; needs an access key · Proprietário; exige chave de acesso |
| L2-ARCTIC | Non-commercial · Não comercial |

Addresses and hashes · Endereços e hashes: [`data/sources.csv`](data/sources.csv).
