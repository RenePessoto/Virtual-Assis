# Voice Dependencies

> Desk study made before the measurements. The results and the final choice are in the [voice evaluation](VOICE_EVALUATION.md).
>
> Estudo documental feito antes das medições. Os resultados e a escolha final estão na [avaliação de voz](VOICE_EVALUATION.md).

**English summary.** Desk evaluation of voice libraries for an isolated proof of concept; nothing was installed or measured. First candidates: Faster Whisper for offline recognition (Sherpa-ONNX as the alternative) and Piper (`piper1-gpl`) for speech, with pyttsx3 as the reference. Vosk, the `silero-vad` package and gTTS stay out of the first round. Piper is GPL, so the repository licence must be chosen before adopting it. The full evaluation below is in Portuguese.

- - -

Avaliação de bibliotecas de voz para uma prova de conceito isolada. Consulta feita em 24/12/2026 ao PyPI, aos repositórios oficiais e às páginas dos modelos.

É uma análise documental: nenhuma biblioteca avaliada foi instalada ou medida, e o comportamento do projeto não mudou. As dependências foram resolvidas para Windows x64 e Python 3.12 sem instalação. As observações sobre licenças são técnicas, não jurídicas.

## Recomendação

| Função | Hoje | Avaliar primeiro | Alternativa | Fora da primeira rodada |
| --- | --- | --- | --- | --- |
| Reconhecimento | Google, pela internet | Faster Whisper | Sherpa-ONNX | Vosk |
| Síntese | pyttsx3 | Piper (`piper1-gpl`) | manter pyttsx3 | gTTS |
| Detecção de voz | limiar de energia do SpeechRecognition | Silero embutido no Faster Whisper | VAD do Sherpa-ONNX | pacote `silero-vad` |
| Captura | PyAudio | manter PyAudio | sounddevice | |

O maior ganho está no reconhecimento: é a única parte que hoje depende da internet e envia áudio a terceiros. A síntese já funciona offline com pyttsx3 e só deve mudar se a qualidade compensar.

## Candidatos

| Biblioteca | Versão | Licença do código | Windows, Python 3.12 | Pacotes instalados | Manutenção |
| --- | --- | --- | --- | --- | --- |
| Faster Whisper | 1.2.1 (out/2025) | MIT | sim | 24 | Poucos commits (19 em 12 meses); o motor CTranslate2 é muito ativo |
| Sherpa-ONNX | 2.0.4 (dez/2026) | Apache-2.0 | sim | 2 | Muito ativa, concentrada em um autor |
| Vosk | 0.3.45 (dez/2022) | Apache-2.0 | sim | 12 | Repositório ativo, mas sem versão nova no PyPI há quatro anos |
| Piper | 1.9.2 (dez/2026) | GPL-3.0-or-later | sim | 7 | Muito ativa, concentrada em um autor; procura mantenedores |
| pyttsx3 | 2.99 (jul/2025) | MPL-2.0 | sim, em uso | 4 | Baixa: 4 commits em 12 meses |
| sounddevice | 0.5.6 (ago/2026) | MIT | sim, com PortAudio incluído | 3 | Ativa |
| silero-vad | 6.3 (nov/2026) | MIT | sim | 13, com PyTorch | Ativa |
| Ruff | 0.17.8 (dez/2026) | MIT | sim, em uso | 1 | Muito ativa |

O PyPI não registra vulnerabilidades conhecidas nas versões acima. As dependências transitivas ainda não foram verificadas nesse ponto.

## Reconhecimento

### Faster Whisper

- **Idiomas:** um mesmo modelo multilíngue atende português e inglês, sem separar o português do Brasil do de Portugal.
- **Modelos:** licença MIT; `tiny` 78 MB, `base` 148 MB, `small` 486 MB.
- **Integração:** o SpeechRecognition já oferece `recognize_faster_whisper`, o que permite testar sem trocar a captura. Esse atalho recarrega o modelo a cada frase; para uso real, o modelo deve ficar carregado.
- **Offline:** o primeiro uso baixa o modelo. Depois, é preciso apontar para uma cópia local e confirmar que não há acesso à rede.
- **Risco:** é o candidato com mais dependências transitivas.

### Sherpa-ONNX

- **Integração:** reúne reconhecimento, síntese e detecção de voz com só dois pacotes.
- **Modelos:** aceita Whisper e Parakeet TDT 0.6B v3 (488 MB, 25 idiomas, inclui português e inglês, CC BY 4.0).
- **Atenção à licença:** o modelo NVIDIA FastConformer específico de português é CC BY-NC 4.0, que proíbe uso comercial.
- **Mudança recente:** a versão 2.0 removeu o eSpeak NG para eliminar código GPL. As vozes Piper passaram a exigir um léxico ou fonemas externos, e as vozes brasileiras atuais pedem Piper 1.5 ou superior. O uso delas aqui não está garantido.

### Vosk

- **Português:** o modelo pequeno (31 MB, Apache-2.0) tem taxa de erro publicada de 32,6% no Common Voice. O grande (1,6 GB) tem 27,7% e é GPLv3.
- **Inglês:** o modelo pequeno (40 MB) tem 9,85% no LibriSpeech. Os conjuntos são diferentes, então os números não se comparam diretamente.
- **Conclusão:** fica como reserva para equipamentos muito limitados.

## Síntese

### Piper

Considerar só `OHF-Voice/piper1-gpl`. O repositório antigo, `rhasspy/piper`, está arquivado.

- **Português do Brasil:** quatro vozes, com cerca de 63 MB cada.
- **Vozes sugeridas para o teste:** `pt_BR-cadu-medium` e `pt_BR-jeff-medium` em português; `en_US-joe-medium` em inglês. A voz e a base de treino das três são CC0.
- **Outras vozes:** a licença muda caso a caso. `pt_BR-faber-medium` parte de uma base CC BY 4.0, que exige atribuição, e `en_US-ryan-medium` proíbe uso comercial.
- **Licença GPL:** distribuir o projeto com o Piper como dependência direta exige uma licença compatível com GPL. Este repositório ainda não tem licença, portanto essa decisão vem antes de adotar o Piper.

### pyttsx3

Usa as vozes instaladas no Windows, sem baixar modelos. A qualidade e os idiomas variam conforme o computador. Hoje o projeto usa a primeira voz da lista, que pode não ser em inglês. Continua como referência e alternativa de menor custo.

### gTTS

Já removido: não era usado, depende da internet e não teve commits nos últimos 12 meses.

## Captura e detecção de voz

- **sounddevice:** tem manutenção melhor que o PyAudio, cuja última versão é de novembro de 2023 e não tem pacote para Python 3.14 no Windows. Mas o microfone do SpeechRecognition exige PyAudio, então a troca só compensa se a captura também deixar de usar o SpeechRecognition.
- **silero-vad:** o pacote oficial exige PyTorch, um download de 132 MB. O mesmo modelo já vem no Faster Whisper e há suporte a ele no Sherpa-ONNX. Não há motivo para instalá-lo à parte.

## Ferramentas de desenvolvimento

O Ruff já substituiu blue e isort. O blue não tem versão nova desde 2022 e fixa uma versão antiga do Black. O isort continua mantido, mas seria redundante.

## Prova de conceito proposta

Em pasta ou branch separada, com ambiente próprio, sem alterar `pyproject.toml` nem o pacote `virtual_assis`.

**Comparações**

1. Reconhecimento: Google (referência), Faster Whisper `base` e `small`, Sherpa-ONNX com Parakeet v3.
2. Síntese: pyttsx3 (referência) e Piper com as vozes sugeridas.
3. Detecção de voz: limiar atual e Silero embutido.

**Medições**

| Critério | Como medir |
| --- | --- |
| Precisão | Taxa de erro por palavra e acerto do comando, em português e inglês, com e sem ruído |
| Desempenho | Tempo de carga do modelo e tempo entre o fim da fala e o texto, só com CPU |
| Recursos | Memória máxima, uso de CPU e espaço em disco |
| Qualidade vocal | Escuta às cegas das mesmas frases, com nota de 1 a 5 |
| Offline | Execução completa com a rede desligada |

**Cuidados**

- Usar as mesmas gravações em todos os testes, feitas com consentimento e fora do Git.
- O teste com o Google envia áudio para fora: usar apenas frases sem conteúdo pessoal.
- Fixar versões e registrar origem, licença e hash dos modelos, que não devem ser versionados.
- Definir os limites mínimos de aceitação antes de medir.

**Decisão esperada:** no máximo uma biblioteca de reconhecimento e uma de síntese. Se nenhuma superar a atual com clareza, manter a atual.

## Decisões do proprietário

1. Licença do repositório, que define se o Piper pode ser adotado.
2. Se haverá uso comercial, o que exclui modelos e vozes CC BY-NC.
3. Se os comandos em português entram no escopo. Hoje eles são só em inglês.

## Fontes

- Pacotes: [PyPI](https://pypi.org/)
- Reconhecimento: [Faster Whisper](https://github.com/SYSTRAN/faster-whisper), [Sherpa-ONNX](https://github.com/k2-fsa/sherpa-onnx), [remoção do eSpeak NG](https://github.com/k2-fsa/sherpa-onnx/issues/3731), [modelos Vosk](https://alphacephei.com/vosk/models)
- Modelos: [Parakeet v3](https://huggingface.co/nvidia/parakeet-tdt-0.6b-v3), [FastConformer em português](https://huggingface.co/nvidia/stt_pt_fastconformer_hybrid_large_pc)
- Síntese: [Piper](https://github.com/OHF-Voice/piper1-gpl), [licenças das vozes](https://github.com/OHF-Voice/piper1-gpl/blob/main/docs/LICENSING.md), [vozes](https://huggingface.co/rhasspy/piper-voices), [pyttsx3](https://github.com/nateshmbhat/pyttsx3)
- Áudio: [sounddevice](https://github.com/spatialaudio/python-sounddevice), [Silero VAD](https://github.com/snakers4/silero-vad)
