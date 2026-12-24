# Virtual-Assis

Experimental Python voice assistant exploring speech recognition, speech synthesis and simple desktop automation.

Assistente de voz experimental em Python que explora reconhecimento de fala, síntese de voz e automação simples do computador.

- - -

## Voice commands · Comandos de voz

Commands are spoken in English. · Os comandos são falados em inglês.

| Say · Diga | Result · Resultado |
| --- | --- |
| "Assis" | Greets you · Saúda você |
| "What time is it" | Tells date and time · Informa data e hora |
| "open Google", "open Wikipedia", "open YouTube", "open Chat GPT" | Opens the site · Abre o site |
| "open" + anything else · qualquer outra coisa | Searches on Google · Pesquisa no Google |
| "exit", "quit" | Says goodbye and closes · Despede-se e encerra |
| "Stop" | Closes · Encerra |

The assistant answers every phrase it hears; the wake word is not required before a command.

O assistente responde a toda frase que ouve; a palavra de ativação não é exigida antes de um comando.

- - -

## Installation · Instalação

Requires Python 3.11 to 3.13, [Poetry](https://python-poetry.org/), a microphone and an internet connection. On Linux and macOS, PyAudio also needs the PortAudio library.

Requer Python 3.11 a 3.13, [Poetry](https://python-poetry.org/), microfone e conexão com a internet. No Linux e no macOS, o PyAudio também precisa da biblioteca PortAudio.

```bash
poetry install
poetry run virtual-assis
```

Set `ASSIS_USER_NAME` to choose the name used in greetings. The default is `User`.

Defina `ASSIS_USER_NAME` para escolher o nome usado nas saudações. O padrão é `User`.

- - -

## Privacy · Privacidade

While running, the assistant records each phrase from the microphone and sends the audio to Google's speech recognition service. Recognized phrases are printed in the terminal; the assistant does not save them.

Durante o uso, o assistente grava cada frase do microfone e envia o áudio ao serviço de reconhecimento de fala do Google. As frases reconhecidas aparecem no terminal; o assistente não as salva.

- - -

## Development · Desenvolvimento

```bash
poetry run pytest
poetry run ruff check .
poetry run ruff format .
```

The tests use fake audio, browser and clock, and compare the assistant with recordings of the original prototype.

Os testes simulam áudio, navegador e relógio e comparam o assistente com registros do protótipo original.

- - -

## Status · Situação

Learning prototype under modernization. Installation was checked on Windows with Python 3.12 and 3.13; Python 3.11, Linux and macOS have not been checked. See the [engineering report](docs/ENGINEERING_FOUNDATION.md) (in Portuguese).

Protótipo de aprendizado em modernização. A instalação foi verificada no Windows com Python 3.12 e 3.13; Python 3.11, Linux e macOS não foram verificados. Veja o [relatório de engenharia](docs/ENGINEERING_FOUNDATION.md).

The original project was developed with learning assistance from ChatGPT.

O projeto original foi desenvolvido com auxílio do ChatGPT no aprendizado.
