# Homologation record · Registro de homologação

Results of tests made by a person with a real microphone. · Resultados de testes feitos por uma pessoa com microfone real.

- - -

## 0.1.0-alpha.1 · Partially satisfactory · Parcialmente satisfatória

Reported by the owner on 24 December 2026. · Relatada pelo proprietário em 24/12/2026.

| Observation · Observação | Result · Resultado |
| --- | --- |
| The program starts · O programa inicia | Yes · Sim |
| Microphone detected · Microfone detectado | Yes · Sim |
| Installed voices found · Vozes instaladas encontradas | 6 |
| Transcription · Transcrição | Some phrases; many `UnknownValueError` · Algumas frases; muitos `UnknownValueError` |
| Spoken answers · Respostas faladas | None noticed · Nenhuma percebida |

### Diagnosis of the silence · Diagnóstico do silêncio

The voice was tested alone, with the same code as alpha.1, while measuring the sound sent to the loudspeaker.

A voz foi testada isoladamente, com o mesmo código da alpha.1, medindo o som enviado ao alto-falante.

- Three phrases in a row produced sound, also inside an executable: peaks of about 0.46 to 0.49 of the maximum, for 1.2 to 1.4 s. The volume was at 100% and not muted. · Três frases seguidas produziram som, também dentro de um executável: picos de cerca de 0,46 a 0,49 do máximo, por 1,2 a 1,4 s. O volume estava em 100% e sem mudo.
- Alpha.1 spoke only when a phrase matched a command, but printed "Successfully recognized user command" for any transcription. · A alpha.1 só falava quando a frase correspondia a um comando, mas exibia "Successfully recognized user command" para qualquer transcrição.

**Most likely cause:** no transcribed phrase matched a command, and the message suggested otherwise. This was inferred, not reproduced with the original session. Speaking right after using the microphone, for example with a Bluetooth headset, was not tested.

**Causa mais provável:** nenhuma frase transcrita correspondeu a um comando, e a mensagem sugeria o contrário. Isso foi deduzido, não reproduzido com a sessão original. Falar logo após usar o microfone, por exemplo com fone Bluetooth, não foi testado.

- - -

## 0.1.0-alpha.2 · Pending · Pendente

Follow the [manual test](MANUAL_TEST.md). · Siga o [teste manual](MANUAL_TEST.md).
