# VOX

**Voice Orchestration eXchange** · Listen. Interpret. Express.

VOX is the product born from the modernization of Virtual-Assis, a 2023 learning prototype. The repository and the Python package keep the original name for now.

O VOX é o produto que nasce da modernização do Virtual-Assis, um protótipo de aprendizado de 2023. O repositório e o pacote Python mantêm o nome original por enquanto.

Experimental voice assistant for Windows, in Brazilian Portuguese and English. It listens for "VOX", recognizes speech without the internet, carries out simple commands and answers aloud.

Assistente de voz experimental para Windows, em português do Brasil e inglês. Ele espera por "VOX", reconhece a fala sem internet, executa comandos simples e responde em voz alta.

- - -

## Voice commands · Comandos de voz

Start with "VOX", or say "VOX" alone and wait for the answer. · Comece com "VOX", ou diga só "VOX" e espere a resposta.

| Português | English | Result · Resultado |
| --- | --- | --- |
| "VOX, que horas são?" | "VOX, what time is it?" | Tells the time · Informa a hora |
| "VOX, que dia é hoje?" | "VOX, what day is today?" | Tells the date · Informa a data |
| "VOX, bom dia" | "VOX, hello" | Greets you · Saúda você |
| "VOX, abra o Google" | "VOX, open Google" | Opens Google, Wikipedia, YouTube or ChatGPT · Abre Google, Wikipédia, YouTube ou ChatGPT |
| "VOX, pesquise receita de bolo" | "VOX, search for cake recipes" | Searches on Google · Pesquisa no Google |
| "VOX, encerrar" | "VOX, exit" | Says goodbye and closes · Despede-se e encerra |

The answer comes in the language of the command. Phrases without "VOX" are ignored. All accepted phrases are in [`intents.py`](src/virtual_assis/core/intents.py).

A resposta vem no idioma do comando. Frases sem "VOX" são ignoradas. Todas as frases aceitas estão em [`intents.py`](src/virtual_assis/core/intents.py).

- - -

## Installation · Instalação

Requires Python 3.11 to 3.13, [Poetry](https://python-poetry.org/), a microphone and about 1 GB of free memory. The second command downloads the speech model, about 670 MB; after that, recognition needs no internet.

Requer Python 3.11 a 3.13, [Poetry](https://python-poetry.org/), microfone e cerca de 1 GB de memória livre. O segundo comando baixa o modelo de fala, cerca de 670 MB; depois disso, o reconhecimento não precisa de internet.

```bash
poetry install
poetry run python distribution/fetch_model.py
poetry run virtual-assis
```

To build the Windows executable, see [Distribution](docs/DISTRIBUTION.md). There is no public download yet.

Para gerar o executável para Windows, veja [Distribuição](docs/DISTRIBUTION.md). Ainda não há download público.

To try it without a microphone, use `--text` and type, or `--audio file.wav`. `--no-voice` answers only on the screen, `--check` checks the parts and `--test-voice` speaks two sentences.

Para experimentar sem microfone, use `--text` e digite, ou `--audio arquivo.wav`. `--no-voice` responde só na tela, `--check` confere as partes e `--test-voice` fala duas frases.

- - -

## Privacy · Privacidade

Speech is recognized on your computer and the audio is never sent or saved. Recognized phrases appear in the terminal. When you ask for a search, its words go to Google through the browser. The microphone is closed while VOX speaks.

A fala é reconhecida no seu computador e o áudio nunca é enviado nem salvo. As frases reconhecidas aparecem no terminal. Quando você pede uma pesquisa, as palavras dela vão ao Google pelo navegador. O microfone fica fechado enquanto o VOX fala.

- - -

## Development · Desenvolvimento

```bash
poetry run pytest
poetry run ruff check .
poetry run ruff format .
```

The behavior lives in `core`; recognition and speech are replaceable adapters, chosen in `app.py`. The reasons are in the [decision records](docs/adr/).

O comportamento fica em `core`; reconhecimento e fala são adaptadores substituíveis, escolhidos em `app.py`. Os motivos estão nos [registros de decisão](docs/adr/).

Set `VOX_LOG_LEVEL=INFO` to see structured logs in the terminal. They never include what was said.

Defina `VOX_LOG_LEVEL=INFO` para ver logs estruturados no terminal. Eles nunca incluem o que foi dito.

The tests use a fake microphone, voice, browser and clock; they need no speech model.

Os testes simulam microfone, voz, navegador e relógio; não precisam do modelo de fala.

- - -

## Status · Situação

Alpha under development, not yet approved in a real conversation. In the [voice evaluation](docs/VOICE_EVALUATION.md), with computer-generated voices, many commands still had to be repeated. Known issues are in the [backlog](docs/BACKLOG.md). Installation was checked on Windows with Python 3.12 and 3.13; Python 3.11, Linux and macOS have not been checked. See the [case study](docs/CASE_STUDY.md) for the comparison with the original.

Versão alfa em desenvolvimento, ainda não homologada em conversa real. Na [avaliação de voz](docs/VOICE_EVALUATION.md), com vozes geradas por computador, muitos comandos ainda precisariam ser repetidos. Os problemas conhecidos estão no [backlog](docs/BACKLOG.md). A instalação foi verificada no Windows com Python 3.12 e 3.13; Python 3.11, Linux e macOS não foram verificados. Veja no [estudo de caso](docs/CASE_STUDY.md) a comparação com o original.

The original project was developed with learning assistance from ChatGPT, and the modernization is AI-assisted. See [Use of AI](docs/AI_USAGE.md).

O projeto original foi desenvolvido com auxílio do ChatGPT no aprendizado, e a modernização é assistida por IA. Veja [Uso de IA](docs/AI_USAGE.md).
