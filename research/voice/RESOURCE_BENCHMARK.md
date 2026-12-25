# Resource benchmark · Medição de recursos

What it costs to keep the recognizer loaded, and what is gained by loading it on demand. · Quanto custa manter o reconhecedor carregado e o que se ganha ao carregá-lo sob demanda.

**Loading on demand cuts idle memory from 768 MB to 72 MB.** The price is about 1.8 s more on the first command. It does **not** save processor: a wake word detector uses more than alpha.2 uses while idle.

**Carregar sob demanda reduz a memória em repouso de 768 MB para 72 MB.** O preço é cerca de 1,8 s a mais no primeiro comando. Isso **não** economiza processador: um detector de ativação usa mais do que a alpha.2 usa em repouso.

- - -

## Three strategies · Três estratégias

A simulated session: idle, four commands in a row, 25 seconds of pause, one more command. Median of three runs. · Uma sessão simulada: repouso, quatro comandos seguidos, 25 segundos de pausa, mais um comando. Mediana de três execuções.

| | alpha.2 today · hoje | A. Always loaded · Sempre carregado | B. Unloaded after each command · Descarregado após cada comando | C. Unloaded after 15 s unused · Descarregado após 15 s sem uso |
| --- | --- | --- | --- | --- |
| Wake word detector · Detector de ativação | No · Não | Yes · Sim | Yes · Sim | Yes · Sim |
| Idle memory · Memória em repouso | 768 MB | 800 MB | **72 MB** | **72 MB** |
| Idle processor, of one core · Processador em repouso, de um núcleo | **0.3%** | 5.4% | 5.5% | 5.0% |
| Peak memory · Pico de memória | 832 MB | 862 MB | 838 MB | 837 MB |
| First command · Primeiro comando | **0.2 s** | **0.2 s** | 2.0 s | 2.0 s |
| Next commands · Comandos seguintes | 0.2 s | 0.2 s | 2.0 s | **0.2 s** |
| Command after the pause · Comando após a pausa | 0.2 s | 0.3 s | 2.0 s | 2.0 s |
| Memory after the pause · Memória após a pausa | 801 MB | 832 MB | 102 MB | 101 MB |

- **C is the best balance.** It has B's idle memory and A's speed in a conversation. · **C é o melhor equilíbrio.** Tem a memória em repouso de B e a velocidade de A durante uma conversa.
- **Precision does not change between A, B and C**: the model and the sound are the same. · **A precisão não muda entre A, B e C**: o modelo e o som são os mesmos.
- Times count from the end of the phrase. The model could start loading while the person is still talking, which would hide part of the wait. This was not measured. · Os tempos contam do fim da frase. O modelo poderia começar a carregar enquanto a pessoa ainda fala, o que esconderia parte da espera. Isso não foi medido.
- The model files were already in the system cache. The first load after turning the computer on is slower. · Os arquivos do modelo já estavam no cache do sistema. A primeira carga depois de ligar o computador é mais lenta.

- - -

## Recognizers · Reconhecedores

24 clean commands from the tuning set, 5 for Whisper. Median of three runs, 4 threads. · 24 comandos limpos do conjunto de ajuste, 5 para o Whisper. Mediana de três execuções, 4 threads.

| | Parakeet v3 | Closed grammar, Omnilingual CTC · Gramática fechada | Vosk, closed grammar · gramática fechada | Whisper `base`, closed grammar · gramática fechada |
| --- | --- | --- | --- | --- |
| Loading · Carga | 1.8 s | 1.7 s | 0.9 s | 0.8 s |
| Time per command, median / 95th · Tempo por comando, mediana / percentil 95 | 0.25 / 0.51 s | 0.66 / 0.80 s | **0.06 / 0.09 s** | 4.7 / 4.8 s |
| Processor time per command · Tempo de processador por comando | 2.8 s | 2.6 s | **0.06 s** | 18.5 s |
| Memory added · Memória acrescentada | 732 MB | 423 MB | 221 MB, two languages · dois idiomas | 150 MB |
| Model on disk · Modelo em disco | 672 MB | 366 MB | 122 MB, two languages · dois idiomas | 145 MB |

Whisper with a closed grammar was dropped at this point: too slow for the 2 s goal. · O Whisper com gramática fechada foi descartado aqui: lento demais para a meta de 2 s.

- - -

## A measurement that had to be redone · Uma medição que precisou ser refeita

The first version showed alpha.2 using 9% of a core while idle. That was a few seconds of leftover work after loading the model, not a constant cost. The tables use a second run, which waits 15 seconds before measuring. The first numbers would have suggested a processor saving that does not exist.

A primeira versão mostrava a alpha.2 usando 9% de um núcleo em repouso. Eram alguns segundos de trabalho residual após a carga do modelo, não um custo constante. As tabelas usam uma segunda execução, que espera 15 segundos antes de medir. Os primeiros números sugeririam uma economia de processador que não existe.

- - -

## Limits · Limites

- One computer: Intel i7-1255U, 12 threads, no graphics card, plugged in, balanced power plan. · Um computador: Intel i7-1255U, 12 threads, sem placa gráfica, na tomada, plano de energia equilibrado.
- "alpha.2 today" reproduces its way of working in this benchmark, watching the volume with the model loaded. The published executable was not measured here. · "alpha.2 hoje" reproduz seu modo de funcionar nesta medição, observando o volume com o modelo carregado. O executável publicado não foi medido aqui.
- The microphone was never opened, so its own cost is not included. · O microfone nunca foi aberto, então o custo dele não está incluído.

- - -

Data · Dados: `results/resources_strategies.csv`, `results/resources_recognizers.csv`, `results/resources_detectors.csv`. Script: [`resources.py`](resources.py).
