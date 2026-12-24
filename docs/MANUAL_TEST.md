# Manual test · Teste manual

For VOX 0.1.0-alpha.2. Takes about ten minutes and needs a microphone and a loudspeaker. Internet is needed only by the browser.

Para o VOX 0.1.0-alpha.2. Leva cerca de dez minutos e exige microfone e alto-falante. Só o navegador precisa de internet.

**No audio leaves the computer. A search opens Google in the browser with the words you asked to search for.**

**Nenhum áudio sai do computador. Uma pesquisa abre o Google no navegador com as palavras que você pediu para pesquisar.**

- - -

## Preparation · Preparação

1. Keep the whole folder together; `VOX.exe` needs `_internal` and `models`. · Mantenha a pasta inteira; `VOX.exe` precisa de `_internal` e `models`.
2. Open a terminal inside the folder. · Abra um terminal dentro da pasta.
3. Run `.\VOX.exe --check`. The four lines must say `ok`. · Execute `.\VOX.exe --check`. As quatro linhas devem dizer `ok`.
4. Run `.\VOX.exe --test-voice`. **You must hear one sentence in Portuguese and one in English.** If the screen says `spoken` and you hear nothing, stop here and check whether Windows is muted, the volume and which sound output is in use. VOX cannot tell that the sound is muted. · Execute `.\VOX.exe --test-voice`. **Você deve ouvir uma frase em português e outra em inglês.** Se a tela disser `spoken` e você não ouvir nada, pare aqui e confira se o Windows está mudo, o volume e qual saída de som está em uso. O VOX não percebe que o som está mudo.

- - -

## Script · Roteiro

Open `VOX.exe`. Speak only after the line `Diga "VOX"...`, without a long pause after "VOX". · Abra o `VOX.exe`. Fale somente depois da linha `Diga "VOX"...`, sem pausa longa depois de "VOX".

| # | Do · Faça | Expected · Esperado | OK? |
| --- | --- | --- | --- |
| 1 | "VOX, que horas são?" | Says the time in Portuguese · Diz a hora em português | |
| 2 | "VOX, what time is it?" | Says the time in English · Diz a hora em inglês | |
| 3 | "VOX, que dia é hoje?" | Says the date · Diz a data | |
| 4 | "VOX, bom dia" | Greets according to the time · Saúda conforme o horário | |
| 5 | "VOX, abra a Wikipédia" | Opens the site, then says so · Abre o site e depois informa | |
| 6 | "VOX, search for weather forecast" | Opens the search · Abre a pesquisa | |
| 7 | "VOX", wait for the answer, "que horas são?" · "VOX", espere a resposta, "que horas são?" | "Sim?", then the time · "Sim?", depois a hora | |
| 8 | "VOX, conte uma piada" | "Desculpe, não entendi o comando." | |
| 9 | "Que horas são?", without VOX · sem VOX | Does nothing; the screen says it was ignored · Não faz nada; a tela diz que foi ignorado | |
| 10 | Stay silent for 20 seconds · Fique em silêncio por 20 segundos | Keeps waiting, says nothing · Continua esperando, sem falar | |
| 11 | Turn off the internet and repeat step 1 · Desligue a internet e repita o passo 1 | Works the same · Funciona igual | |
| 12 | "VOX, encerrar" | Says goodbye and closes · Despede-se e fecha | |
| 13 | Open again and press Ctrl+C · Abra de novo e pressione Ctrl+C | Closes without an error · Fecha sem erro | |

Repeat steps 1, 2 and 5 five times each and note how many worked. This is the most useful number of the test. · Repita os passos 1, 2 e 5 cinco vezes cada e anote quantas funcionaram. Este é o número mais útil do teste.

- - -

## Reading the screen · Como ler a tela

| Line · Linha | Meaning · Significado |
| --- | --- |
| `Ouvi / Heard: ...` | What was recognized. No action yet · O que foi reconhecido. Ainda sem ação |
| `Ignorado / Ignored` | The phrase was not for VOX · A frase não era para o VOX |
| `open_site: done` | The action was carried out · A ação foi executada |
| `open_site: failed` | The action was attempted and failed · A ação foi tentada e falhou |
| `VOX: ...` | The answer that is spoken · A resposta que é falada |
| `Resposta sem voz / Answer not spoken` | The voice failed, with the reason · A voz falhou, com o motivo |

- - -

## Report · Registro

For each failure, note the step and what appeared after `Ouvi / Heard:`. Hearing "VOX" as another word, such as "Fox" or "Voz", is a known limitation. For event logs, without what was said, run in PowerShell:

Para cada falha, anote o passo e o que apareceu depois de `Ouvi / Heard:`. Ouvir "VOX" como outra palavra, como "Fox" ou "Voz", é uma limitação conhecida. Para ver os eventos, sem o que foi dito, execute no PowerShell:

```powershell
$env:VOX_LOG_LEVEL='INFO'; .\VOX.exe
```

- - -

## Without a microphone · Sem microfone

- `.\VOX.exe --text`: type the phrases · digite as frases.
- `.\VOX.exe --audio file.wav`: use recorded phrases, one per file · use frases gravadas, uma por arquivo.
- Add `--no-voice` to answer only on the screen · Acrescente `--no-voice` para responder só na tela.
