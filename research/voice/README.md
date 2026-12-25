# Voice research · Pesquisa de voz

Experiments to help VOX hear better and use fewer resources. Isolated from the product: nothing here is imported by VOX. · Experimentos para ajudar o VOX a ouvir melhor e usar menos recursos. Isolados do produto: nada daqui é importado pelo VOX.

**Result: the precision goals were not met.** Start with the [recommendation](VOICE_ARCHITECTURE_RECOMMENDATION.md). · **Resultado: as metas de precisão não foram atingidas.** Comece pela [recomendação](VOICE_ARCHITECTURE_RECOMMENDATION.md).

| Document · Documento | Content · Conteúdo |
| --- | --- |
| [CODEX_RECOMMENDATION.md](CODEX_RECOMMENDATION.md) | What Codex should do next · O que o Codex deve fazer a seguir |
| [OPEN_SOURCE_COMPARISON.md](OPEN_SOURCE_COMPARISON.md) | Twelve open projects compared · Doze projetos abertos comparados |
| [VOICE_ERROR_ANALYSIS.md](VOICE_ERROR_ANALYSIS.md) | What went wrong in alpha.2 · O que deu errado na alpha.2 |
| [WAKE_WORD_EVALUATION.md](WAKE_WORD_EVALUATION.md) | Detectors of the word VOX · Detectores da palavra VOX |
| [RESOURCE_BENCHMARK.md](RESOURCE_BENCHMARK.md) | Memory, processor and time · Memória, processador e tempo |
| [VOICE_ARCHITECTURE_RECOMMENDATION.md](VOICE_ARCHITECTURE_RECOMMENDATION.md) | What to do, and why · O que fazer, e por quê |
| [LICENSES.md](LICENSES.md) | License matrix · Matriz de licenças |
| [data/PROTOCOL.md](data/PROTOCOL.md) | Rules fixed before the validation · Regras fixadas antes da validação |
| [results](results) | Raw data, one line per recording · Dados brutos, uma linha por gravação |

- - -

## Rules followed · Regras seguidas

- The microphone is never opened, no action is carried out and no sound leaves the computer. A test checks this in the code. · O microfone nunca é aberto, nenhuma ação é executada e nenhum som sai do computador. Um teste confere isso no código.
- Only `fetch.py` uses the network, to download public files. · Só o `fetch.py` usa a rede, para baixar arquivos públicos.
- Training, tuning and validation use separate recordings. Settings were committed before the validation ran. · Treino, ajuste e validação usam gravações separadas. As configurações foram registradas em um commit antes da validação.

- - -

## Reproduce · Reproduzir

Windows, Python 3.12, about 15 GB free. From the repository root: · Windows, Python 3.12, cerca de 15 GB livres. Na raiz do repositório:

```powershell
cd research/voice
$env:PYTHONUTF8 = 1
py -3.12 -m venv .local/venv
.local/venv/Scripts/python -m pip install -r requirements.txt
.local/venv/Scripts/python fetch.py
```

Parakeet is the same of the product: run `distribution/fetch_model.py` and copy `models/parakeet-tdt-0.6b-v3-int8` to `research/voice/.local/models/parakeet`. · O Parakeet é o mesmo do produto: execute `distribution/fetch_model.py` e copie `models/parakeet-tdt-0.6b-v3-int8` para `research/voice/.local/models/parakeet`.

Then, with `.local/venv/Scripts/python`: · Depois, com `.local/venv/Scripts/python`:

| Command · Comando | What it does · O que faz |
| --- | --- |
| `synthesize.py tune`, `validation` and · e `fresh` | Creates the recordings · Cria as gravações |
| `train_wake.py prepare 0` … `7`, `speech 0` … `7`, `fit` | Trains the VOX detector · Treina o detector de VOX |
| `wake.py validation trained@0.5` | Measures a detector · Mede um detector |
| `commands.py validation closed-ctc+parakeet` | Measures a pipeline · Mede um caminho |
| `false_actions.py validation alpha2` | Counts actions during real speech · Conta ações durante fala real |
| `false_actions.py noise alpha2` | Same, with silence and noise · O mesmo, com silêncio e ruído |
| `endpoint.py fresh silero-500+hybrid` | Measures where phrases are cut · Mede onde as frases são cortadas |
| `enroll.py` | Trains a detector with the user's voice, synthetic · Treina um detector com a voz do usuário, sintética |
| `resources.py` | Memory, processor and time; use an idle computer · Memória, processador e tempo; use o computador livre |
| `-m pytest tests` | Checks the experiment, without models or audio · Confere o experimento, sem modelos nem áudio |

- - -

## Limits of the reproduction · Limites da reprodução

- The voices and the training use random numbers. New recordings will be close, not identical. · As vozes e o treino usam números aleatórios. Gravações novas serão próximas, não idênticas.
- `errors.py` reads the alpha.2 evidence already in the repository, not the original recordings, which are not published. · O `errors.py` lê as evidências da alpha.2 que já estão no repositório, não as gravações originais, que não são publicadas.
- The whole sequence was run step by step during the research. It was not repeated from scratch on a clean computer. · A sequência completa foi executada passo a passo durante a pesquisa. Não foi repetida do zero em um computador limpo.
- All 47 files of `data/sources.csv` were checked against their hashes after they were downloaded. · Todos os 47 arquivos de `data/sources.csv` foram conferidos com seus hashes depois de baixados.
