# VOX 0.1.0-alpha.1 · Distribution · Distribuição

Experimental build for human homologation. Not released and not approved.

Versão experimental para homologação humana. Não publicada e não homologada.

- - -

## Build · Geração

```bash
poetry install
poetry run python distribution/build.py
```

The result is `dist/VOX-0.1.0-alpha.1-win-x64/VOX.exe`, with a SHA-256 manifest beside the folder. An existing folder is never overwritten.

O resultado é `dist/VOX-0.1.0-alpha.1-win-x64/VOX.exe`, com um manifesto SHA-256 ao lado da pasta. Uma pasta existente nunca é sobrescrita.

| Evaluated build · Versão avaliada | |
| --- | --- |
| Source commit · Commit de origem | `ceeb7dd` |
| Tools · Ferramentas | Python 3.13.5, PyInstaller 6.22.3 |
| SHA-256, `VOX.exe` | `aae1b368019db7085ea431ea50a60cc36d20d5af7b9ac66cd6cef4ea42bd0d55` |
| SHA-256, manifest · manifesto | `15bafa71258a3da851afd708f35573c55298dbf80011f723c8f1ca7328aee645` |

- - -

## Changes made for safe use · Alterações para uso seguro

- Audio now goes to Google over HTTPS. The library default was HTTP, without encryption. · O áudio agora vai ao Google por HTTPS. O padrão da biblioteca era HTTP, sem criptografia.
- A notice says that audio is sent to Google before the microphone is opened. · Um aviso informa que o áudio é enviado ao Google antes de abrir o microfone.
- A missing or blocked microphone, and any unexpected error, produce an explanation instead of closing the window. · Microfone ausente ou bloqueado, e qualquer erro inesperado, geram uma explicação em vez de fechar a janela.
- Ctrl+C stops the program cleanly. · Ctrl+C encerra o programa corretamente.
- `VOX.exe --check` checks microphone, voices and audio encoder without recording or speaking. · `VOX.exe --check` confere microfone, vozes e codificador de áudio sem gravar nem falar.

- - -

## Measurements · Medições

One Windows 11 x64 notebook, 24 December 2026. They are references, not guarantees. · Um notebook com Windows 11 x64, em 24/12/2026. São referências, não garantias.

| Measure · Medida | Result · Resultado |
| --- | --- |
| Folder size · Tamanho da pasta | 21.2 MB, 32 files · 21,2 MB, 32 arquivos |
| Start to privacy notice · Início até o aviso de privacidade | 0.14–0.16 s (4 runs · 4 execuções) |
| Start to listening · Início até começar a ouvir | 1.55–1.57 s, including 1 s of noise calibration · incluindo 1 s de calibração de ruído |
| Memory while listening, 24 s · Memória enquanto ouve, 24 s | 35–39 MB resident, 19–21 MB private · 35–39 MB residente, 19–21 MB privada |
| Processor in those 24 s · Processador nesses 24 s | about 0.25 s in total · cerca de 0,25 s no total |
| Stop with Ctrl+C · Encerrar com Ctrl+C | under 0.1 s, code 0 · menos de 0,1 s, código 0 |

The files had been read recently; a first start after turning on the computer was not measured. · Os arquivos tinham sido lidos havia pouco; o primeiro início após ligar o computador não foi medido.

- - -

## Validation · Validação

**`VOX.exe`, without Python in the PATH, in a folder with spaces and accents** · **sem Python no PATH, em pasta com espaço e acento**

- Every loaded module came from the VOX folder or Windows. · Todos os módulos carregados vieram da pasta do VOX ou do Windows.
- Microphone, voices and audio encoder worked. · Microfone, vozes e codificador de áudio funcionaram.
- With the network blocked, the failure was reported and listening continued. · Com a rede bloqueada, a falha foi informada e a escuta continuou.
- No process remained after Ctrl+C or closing the window. · Nenhum processo restou após Ctrl+C ou fechar a janela.

**Separate test executable with the same modules** · **Executável de teste separado, com os mesmos módulos**

- Four computer-generated phrases were recognized by Google over HTTPS. · Quatro frases geradas por computador foram reconhecidas pelo Google por HTTPS.
- The speech adapter ran three times in a row with the volume at zero. · O adaptador de fala funcionou três vezes seguidas com o volume em zero.

**Not validated** · **Não validado**

- A live conversation: see the [manual test](MANUAL_TEST.md). · Uma conversa real: veja o [teste manual](MANUAL_TEST.md).
- A computer that never had Python, other Windows versions and long sessions. · Um computador que nunca teve Python, outras versões do Windows e sessões longas.

Known issues are in the [backlog](BACKLOG.md). · Os problemas conhecidos estão no [backlog](BACKLOG.md).
