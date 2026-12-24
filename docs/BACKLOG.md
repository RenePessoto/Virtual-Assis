# Backlog

Known issues after 0.1.0-alpha.2. · Problemas conhecidos após a 0.1.0-alpha.2.

| # | Issue · Problema | Effect · Efeito |
| --- | --- | --- |
| 1 | "VOX" is often heard as another word · "VOX" é ouvido com frequência como outra palavra | Commands must be repeated; saying "VOX" alone is the weakest case · Comandos precisam ser repetidos; dizer só "VOX" é o caso mais fraco |
| 2 | No test with real voices, rooms or microphones · Nenhum teste com vozes, ambientes ou microfones reais | Real accuracy is unknown · A precisão real é desconhecida |
| 3 | The model takes about 670 MB on disk and 900 MB in memory · O modelo ocupa cerca de 670 MB em disco e 900 MB em memória | Unsuitable for modest computers · Inadequado para computadores modestos |
| 4 | The Portuguese voice depends on Windows · A voz em português depende do Windows | Without it, the answer is only shown · Sem ela, a resposta só aparece na tela |
| 5 | VOX does not notice a muted computer or the wrong sound output · O VOX não percebe o computador mudo ou a saída de som errada | The log says the answer was spoken, but nobody hears it · O log diz que a resposta foi falada, mas ninguém ouve |
| 6 | Noise is measured only once, at the start · O ruído é medido só uma vez, no início | If the room becomes noisier, recordings may reach the 10 s limit · Se o ambiente ficar mais ruidoso, as gravações podem chegar ao limite de 10 s |
| 7 | Only listed phrases are accepted · Só frases listadas são aceitas | Natural variations are not understood · Variações naturais não são entendidas |
| 8 | Full license texts are not in the folder; only a summary is · Os textos completos das licenças não estão na pasta; só um resumo | Required before publishing · Necessários antes de publicar |
| 9 | The repository has no license · O repositório não tem licença | The owner must choose one before publishing or adopting Piper · O proprietário deve escolher uma antes de publicar ou adotar o Piper |
| 10 | The executable is not signed · O executável não é assinado | Windows may show a warning · O Windows pode exibir um aviso |

- - -

## Resolved in alpha.2 · Resolvidos na alpha.2

Issues of alpha.1, from the independent review of `7c87132` and from packaging. · Problemas da alpha.1, da revisão independente de `7c87132` e do empacotamento.

- Recognition depended on Google and had no time limit for the answer · O reconhecimento dependia do Google e não tinha limite de tempo para a resposta
- No time limits for waiting and recording: now 10 s each · Sem limites de espera e de gravação: agora 10 s cada
- The first installed voice was always used · Sempre usava a primeira voz instalada
- Commands were case-sensitive and matched parts of words · Comandos diferenciavam maiúsculas e correspondiam a partes de palavras
- Noon got the night greeting · O meio-dia recebia a saudação da noite
- The GPL FLAC encoder was distributed · O codificador FLAC, GPL, era distribuído

The restart of the speech engine at every answer was kept: it is short and avoids a stuck engine. · O reinício do mecanismo de voz a cada resposta foi mantido: é curto e evita um mecanismo travado.
