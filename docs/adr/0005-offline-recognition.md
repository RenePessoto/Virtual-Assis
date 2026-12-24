# ADR 0005 — Offline recognition with Parakeet v3 · Reconhecimento offline com Parakeet v3

**Status:** proposed; awaiting independent review and human homologation · proposta; aguarda revisão independente e homologação humana

## Context · Contexto

Alpha.1 sent every phrase to Google and often got no words back. The owner asked for fully offline recognition in Brazilian Portuguese and English.

A alpha.1 enviava cada frase ao Google e muitas vezes não recebia palavras de volta. O proprietário pediu reconhecimento totalmente offline em português brasileiro e inglês.

## Decision · Decisão

- Use Sherpa-ONNX with NVIDIA's Parakeet TDT 0.6B v3 model, int8. In the [evaluation](../VOICE_EVALUATION.md) it had the best result in Portuguese and answered about four times faster than Faster Whisper `base`. · Usar o Sherpa-ONNX com o modelo Parakeet TDT 0.6B v3 da NVIDIA, em int8. Na [avaliação](../VOICE_EVALUATION.md), teve o melhor resultado em português e respondeu cerca de quatro vezes mais rápido que o Faster Whisper `base`.
- Make "VOX" slightly more likely, with a boost of 2.0. At 5 the model repeats the word; at 8 it hears it in silence. · Tornar "VOX" um pouco mais provável, com reforço de 2,0. Em 5 o modelo repete a palavra; em 8 ele a ouve no silêncio.
- Remove the Google adapter. An online alternative would weaken the privacy promise. · Remover o adaptador do Google. Uma alternativa on-line enfraqueceria a promessa de privacidade.
- Ship the model with the executable. VOX never downloads anything; `distribution/fetch_model.py` downloads a fixed revision for development and checks the hashes. · Entregar o modelo junto do executável. O VOX nunca baixa nada; `distribution/fetch_model.py` baixa uma revisão fixa para desenvolvimento e confere os hashes.

## Consequences · Consequências

- The folder grows from about 21 MB to about 710 MB, and memory from about 40 MB to about 900 MB. · A pasta cresce de cerca de 21 MB para cerca de 710 MB, e a memória de cerca de 40 MB para cerca de 900 MB.
- The model is CC BY 4.0: attribution is required and included in `NOTICE.txt`. · O modelo é CC BY 4.0: a atribuição é obrigatória e está em `NOTICE.txt`.
- The GPL FLAC encoder is no longer distributed. · O codificador FLAC, GPL, deixa de ser distribuído.
- Faster Whisper `base` is the fallback if size matters more: it needs about 145 MB and was slightly better in English on new voices. Changing means one adapter. · O Faster Whisper `base` é a reserva se o tamanho pesar mais: ocupa cerca de 145 MB e foi um pouco melhor em inglês com vozes novas. A troca exige um adaptador.
