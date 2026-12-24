# VOX 0.1.0-alpha.2 · Distribution · Distribuição

Experimental build for independent review and human homologation. Not released and not approved.

Versão experimental para revisão independente e homologação humana. Não publicada e não homologada.

- - -

## Build · Geração

```bash
poetry install
poetry run python distribution/fetch_model.py
poetry run python distribution/build.py
```

The first script downloads the speech model and checks its hashes. The result is the folder `dist/VOX-0.1.0-alpha.2-win-x64`, with a SHA-256 manifest beside it. An existing folder is never overwritten.

O primeiro script baixa o modelo de fala e confere os hashes. O resultado é a pasta `dist/VOX-0.1.0-alpha.2-win-x64`, com um manifesto SHA-256 ao lado. Uma pasta existente nunca é sobrescrita.

| Evaluated build · Versão avaliada | |
| --- | --- |
| Source commit · Commit de origem | `f5e996d` |
| Tools · Ferramentas | Python 3.13.5, PyInstaller 6.22.3 |
| Size · Tamanho | 746 MB, 79 files; 672 MB are the model · 746 MB, 79 arquivos; 672 MB são o modelo |
| SHA-256, `VOX.exe` | `26a0cac89a877a726610f2c7b24a9a72af51705e4b78e564c348782421c94ad0` |
| SHA-256, manifest · manifesto | `83b5a023f1c0ff88adb84240c194990d291a74cb545fb28fa384b861dab5ba30` |

To check the files, in Git Bash inside `dist`: · Para conferir os arquivos, no Git Bash dentro de `dist`:

```bash
sha256sum -c --quiet VOX-0.1.0-alpha.2-win-x64.sha256
```

- - -

## Measurements · Medições

One Windows 11 x64 notebook, Intel i7-1255U, 24 December 2026. They are references, not guarantees. · Um notebook com Windows 11 x64, Intel i7-1255U, em 24/12/2026. São referências, não garantias.

| Measure · Medida | Result · Resultado |
| --- | --- |
| Start until ready, with the model · Início até ficar pronto, com o modelo | 2.0–2.4 s |
| End of the audio until understood · Fim do áudio até entender | 0.3–0.4 s per phrase · por frase |
| Peak memory · Memória máxima | 822 MB |
| Processor, 9 phrases and loading · Processador, 9 frases e carga | 38 s, spread over several cores · distribuídos em vários núcleos |

The files had been read recently; the first start after turning on the computer may be slower. Consumption while waiting for speech was not measured, because it needs the microphone. · Os arquivos tinham sido lidos havia pouco; o primeiro início após ligar o computador pode ser mais lento. O consumo enquanto espera a fala não foi medido, porque exige o microfone.

- - -

## Validation · Validação

**`VOX.exe`, without Python in the PATH, in a folder with accents** · **sem Python no PATH, em pasta com acento**

- Nine computer-generated phrases in Portuguese and English: every command, unknown command and ignored phrase had the expected result. The browser was replaced by a program that only records the address. · Nove frases geradas por computador, em português e inglês: cada comando, comando desconhecido e frase ignorada teve o resultado esperado. O navegador foi substituído por um programa que só registra o endereço.
- No network connection was open during recognition, in samples about every 0.05 s. · Nenhuma conexão de rede estava aberta durante o reconhecimento, em amostras a cada 0,05 s aproximadamente.
- Both voices produced sound, measured at the loudspeaker output. · As duas vozes produziram som, medido na saída do alto-falante.
- Every loaded module came from the VOX folder or Windows. · Todos os módulos carregados vieram da pasta do VOX ou do Windows.
- Without the model, the program explains the problem and ends with code 1. · Sem o modelo, o programa explica o problema e termina com código 1.
- No process remained after Ctrl+C or closing the window. · Nenhum processo restou após Ctrl+C ou fechar a janela.

The loudspeaker measurement was made on the previous build, from `5df7a69`; the later change does not touch the voice. · A medição no alto-falante foi feita na geração anterior, de `5df7a69`; a mudança posterior não altera a voz.

**Found and fixed during validation** · **Encontrado e corrigido durante a validação**

- The first build ended without explanation in folders with accents. · A primeira geração terminava sem explicação em pastas com acento.

**Source code** · **Código-fonte**

- 110 tests and Ruff passed on Python 3.13.5; the same tests passed on 3.12.11 in a new clone, where the model was also downloaded and verified. · 110 testes e o Ruff aprovados no Python 3.13.5; os mesmos testes aprovados no 3.12.11 em um clone novo, onde o modelo também foi baixado e verificado.

**Not validated** · **Não validado**

- The real microphone, which was not opened in this stage: see the [manual test](MANUAL_TEST.md). · O microfone real, que não foi aberto nesta etapa: veja o [teste manual](MANUAL_TEST.md).
- Speaking right after using the microphone, including Bluetooth headsets. · Falar logo após usar o microfone, inclusive com fones Bluetooth.
- The real browser opened by the executable. · O navegador real aberto pelo executável.
- A computer that never had Python, other Windows versions and long sessions. · Um computador que nunca teve Python, outras versões do Windows e sessões longas.

Accuracy is in the [voice evaluation](VOICE_EVALUATION.md) and known issues in the [backlog](BACKLOG.md). · A precisão está na [avaliação de voz](VOICE_EVALUATION.md) e os problemas conhecidos no [backlog](BACKLOG.md).

The previous build is described in this file at commit `5cc65d2`. · A geração anterior está descrita neste arquivo no commit `5cc65d2`.
