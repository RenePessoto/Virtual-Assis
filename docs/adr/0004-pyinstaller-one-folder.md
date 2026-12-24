# ADR 0004 — PyInstaller, one folder · PyInstaller em pasta única

**Status:** direction set by the owner; awaiting human homologation · diretriz do proprietário; aguarda homologação humana

## Context · Contexto

VOX must run on Windows x64 without Python installed, and problems must be easy to diagnose.

O VOX deve funcionar no Windows x64 sem Python instalado, e os problemas devem ser fáceis de diagnosticar.

## Decision · Decisão

- Use PyInstaller 6.22. It is maintained, supports Python 3.13 and already knows the speech libraries used here. Its license allows distributing programs under other licenses. · Usar o PyInstaller 6.22. Ele é mantido, aceita Python 3.13 e já conhece as bibliotecas de voz usadas aqui. Sua licença permite distribuir programas sob outras licenças.
- Distribute a folder, not a single file: parts can be inspected and nothing is unpacked at each start. · Distribuir uma pasta, não um arquivo único: as partes podem ser inspecionadas e nada é extraído a cada início.
- Keep the console window: the program talks to the user through it. · Manter a janela de console: o programa conversa com o usuário por ela.
- No compression with UPX. · Sem compressão com UPX.
- Leave out encoders for other systems and an unused offline model. · Deixar de fora codificadores de outros sistemas e um modelo offline não usado.
- Never track built files in Git; publish only their hashes. · Nunca versionar os arquivos gerados; registrar somente os hashes.

No other packaging tool was tested. · Nenhuma outra ferramenta de empacotamento foi testada.

## Consequences · Consequências

- The folder must be kept whole: `VOX.exe` does not work alone. · A pasta deve ser mantida inteira: `VOX.exe` não funciona sozinho.
- Python and its security fixes are frozen at build time. · O Python e suas correções de segurança ficam fixados na geração.
