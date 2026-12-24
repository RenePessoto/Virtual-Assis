# Manual test · Teste manual

For VOX 0.1.0-alpha.1. Takes a few minutes and needs a microphone, a loudspeaker and internet.

Para o VOX 0.1.0-alpha.1. Leva alguns minutos e exige microfone, alto-falante e internet.

**While VOX is open, everything the microphone captures may be sent to Google. Do not have private conversations during the test.**

**Enquanto o VOX estiver aberto, tudo o que o microfone captar pode ser enviado ao Google. Não tenha conversas particulares durante o teste.**

- - -

## Preparation · Preparação

1. Keep the whole folder together; `VOX.exe` needs `_internal`. · Mantenha a pasta inteira; `VOX.exe` precisa de `_internal`.
2. In a terminal inside the folder, run `.\VOX.exe --check`. The three lines must say `ok`. · Em um terminal dentro da pasta, execute `.\VOX.exe --check`. As três linhas devem dizer `ok`.
3. Open `VOX.exe`. Wait for `Say something...` before each phrase. · Abra o `VOX.exe`. Espere `Say something...` antes de cada frase.

- - -

## Script · Roteiro

Speak in English, one phrase at a time. · Fale em inglês, uma frase por vez.

| # | Do · Faça | Expected · Esperado | OK? |
| --- | --- | --- | --- |
| 1 | Read the opening text · Leia o texto inicial | Says that audio goes to Google · Informa que o áudio vai ao Google | |
| 2 | "What time is it" | Speaks date and time · Fala data e hora | |
| 3 | "Open Wikipedia" | Speaks and opens the site · Fala e abre o site | |
| 4 | "Open Python tutorials" | Opens a Google search · Abre uma pesquisa no Google | |
| 5 | "Assis" | Greets you · Saúda você | |
| 6 | Mumble something · Murmure algo | Asks you to repeat, or stays listening · Pede para repetir ou continua ouvindo | |
| 7 | Turn off the internet and speak · Desligue a internet e fale | `could not request results`; keeps listening · continua ouvindo | |
| 8 | Turn it on again and say "Exit" · Religue e diga "Exit" | Says goodbye and closes · Despede-se e fecha | |
| 9 | Open again and press Ctrl+C · Abra de novo e pressione Ctrl+C | Closes without an error · Fecha sem erro | |

- - -

## Expected oddities · Estranhezas esperadas

These are in the [backlog](BACKLOG.md) and are not new defects. · Estão no [backlog](BACKLOG.md) e não são defeitos novos.

- The voice may have another language's accent. · A voz pode ter o sotaque de outro idioma.
- The name "Assis" may be recognized as another word. · O nome "Assis" pode ser reconhecido como outra palavra.
- If Google returns "Open" or "Exit" with a capital letter, the command is ignored. · Se o Google devolver "Open" ou "Exit" com inicial maiúscula, o comando é ignorado.

- - -

## Report · Registro

Note the failed step, what appeared on the screen and whether the text after `User said:` was correct. For event logs, run `$env:ASSIS_LOG_LEVEL='INFO'; .\VOX.exe` in PowerShell.

Anote o passo que falhou, o que apareceu na tela e se o texto após `User said:` estava correto. Para ver os eventos, execute `$env:ASSIS_LOG_LEVEL='INFO'; .\VOX.exe` no PowerShell.
