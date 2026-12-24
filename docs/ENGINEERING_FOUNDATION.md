# Engineering Foundation

**English summary.** Audit and modernization of the project base, starting from commit `e3d3ce6`. The original did not start or build a package, repeated its command logic in three files and tracked compiled files. Its behavior was recorded in 33 scenarios, and the code was rebuilt as an installable package that matches them, except for the listed differences. The full report below is in Portuguese.

- - -

> Retrato da etapa 1, no commit `910fc13`. A estrutura mudou na etapa 2: veja o [estudo de caso](CASE_STUDY.md) e os [ADRs](adr/).

Auditoria e modernização da base do Virtual-Assis, a partir do commit `e3d3ce6`. Situação: aguardando revisão independente.

## Auditoria inicial

### Funcionamento

| Achado | Evidência |
| --- | --- |
| O programa não iniciava. | `loud_clear.py` e `formal.py` importavam `my_users`, removido do repositório: `ModuleNotFoundError`. |
| O pacote não era gerado. | O `pyproject.toml` da raiz apontava para uma pasta inexistente; `poetry build` falhava. |
| `body.py` e `commands.py` não funcionavam. | Usavam nomes nunca importados (`sr`, `speak`, `take_command`, entre outros). |
| `sites.py` não podia ser importado. | Importava `loud_clear`, que iniciava o laço infinito de escuta no próprio import. |
| `website_opener` e `get_it` tinham defeito. | A primeira somava texto com conjunto (`TypeError`); a segunda sempre pesquisava uma lista vazia. Nenhuma era chamada. |
| PyAudio não estava declarado. | Sem ele, `speech_recognition.Microphone` não funciona. |

### Arquitetura e redundância

- O mesmo tratamento de comandos existia em `loud_clear.py`, `commands.py`, `body.py` e, em parte, `sites.py`.
- Escuta, decisão, fala e laço principal estavam em um só arquivo, sem função de entrada.
- Havia dois `pyproject.toml` com nomes de projeto diferentes.
- Não havia testes: `tests` continha só um arquivo vazio.

### Segurança e privacidade

| Achado | Tratamento |
| --- | --- |
| Sete arquivos compilados versionados, com caminhos locais e dados de módulos já apagados. | Removidos e ignorados. Continuam no histórico. |
| Endereços de e-mail nos `pyproject.toml`. | Removidos dos metadados. |
| Texto falado inserido na URL de pesquisa sem codificação: `&` e `#` alteravam a consulta. | Codificado com `quote_plus`. |
| O áudio é enviado ao Google. | Comportamento original, mantido e agora informado no README. |

Nenhuma chave de API ou token foi encontrado nos arquivos nem no histórico.

## Preservação do comportamento

O `loud_clear.py` original foi executado sem alterações, com áudio, navegador e relógio simulados e um `my_users` mínimo. Foram registrados 33 cenários em `tests/characterization/legacy_traces.json`: falas, sites abertos, texto do terminal e encerramento. O código novo é comparado com todos eles. O script `record_legacy.py` permite repetir o registro.

Diferenças intencionais:

1. **Pesquisa:** os termos são codificados na URL.
2. **Frases com "Error" ou "None":** antes se confundiam com sinais internos; agora são tratadas como qualquer frase.
3. **Nome do usuário:** vem de `ASSIS_USER_NAME`, no lugar do módulo ausente. O padrão é `User`.
4. **Microfone:** é liberado após cada frase, e não mais mantido aberto durante a resposta.

## Alterações

| Alteração | Justificativa |
| --- | --- |
| Pacote `virtual_assis` em `src`, com o comando `virtual-assis` | Instalação padrão e import sem efeitos colaterais |
| `speech`, `phrases`, `commands` e `assistant` | Uma responsabilidade por módulo, sem camadas extras |
| `body.py`, `commands.py` antigo e `sites.py` removidos | Duplicados ou inoperantes |
| `initializing()` removida | Nunca era chamada |
| Nomes de pacotes, módulos e funções conforme PEP 8 | `Skills`, `Alpha_Prime` e `loud_clear` deixam de existir |

### Dependências

| Dependência | Decisão | Motivo |
| --- | --- | --- |
| SpeechRecognition | 3.9 → 3.18, com o extra `audio` | Suporte a Python 3.13 e PyAudio declarado |
| pyttsx3 | 2.90 → 2.99 | Versão atual, mesma API |
| gTTS | removida | Nenhum uso |
| bs4 | removida | Nenhum uso; atendia a um módulo de clima que não existe mais |
| blue e isort | substituídas por Ruff | Uma ferramenta para formato, imports e lint |
| pytest | adicionada | Execução dos testes |

O Python fica limitado a versões anteriores à 3.14 porque o PyAudio 0.2.14 não oferece pacote pronto para ela no Windows. O `poetry.lock` ainda lista muitos pacotes `pyobjc`: são exigidos pelo pyttsx3 apenas no macOS.

## Estrutura final

```text
Virtual-Assis/
├── docs/ENGINEERING_FOUNDATION.md
├── src/virtual_assis/
│   ├── __init__.py
│   ├── __main__.py
│   ├── assistant.py
│   ├── commands.py
│   ├── phrases.py
│   └── speech.py
├── tests/characterization/
│   ├── legacy_traces.json
│   ├── record_legacy.py
│   └── test_legacy_behaviour.py
├── .gitignore
├── poetry.lock
├── pyproject.toml
└── README.md
```

## Resultados

Verificado no Windows 11 em 24/12/2026.

| Verificação | Resultado |
| --- | --- |
| Testes, Python 3.12.11, clone e ambiente novos | 33 aprovados |
| Testes, Python 3.13.5 | 33 aprovados |
| `ruff check` e `ruff format --check` | sem apontamentos |
| `poetry check --lock` e `poetry build` | aprovados; sdist e wheel gerados |
| Wheel em ambiente vazio, Python 3.13.5 | instalado; `pip check` sem conflitos; comando carregado |
| Síntese de voz real, gravada em arquivo | áudio gerado |
| Reconhecimento real dessa voz sintética | "what time is it" |
| Vulnerabilidades conhecidas (PyPI), dependências de execução | nenhuma |

Os testes emitem avisos de depreciação vindos do SpeechRecognition, sobre módulos de áudio retirados do Python 3.13.

## Limitações e pendências

- **Não verificado:** conversa completa com microfone e alto-falante; Python 3.11; Linux; macOS.
- **Comportamentos antigos mantidos de propósito:**
  - ao meio-dia (12h00 a 12h59), a saudação é a da noite;
  - "sometimes" é entendido como pergunta sobre a hora, porque contém "time";
  - "Open" com inicial maiúscula não é reconhecido, e "Stop" só com maiúscula;
  - a primeira voz instalada é usada mesmo que não seja em inglês.
- **"Okay":** a documentação antiga dizia que encerrava o programa, mas o código nunca fez isso. O README foi corrigido.
- **Histórico do Git:** os arquivos removidos continuam nos commits antigos. Reescrever o histórico exige decisão do proprietário.
- **Licença:** o repositório não tem uma; a escolha cabe ao proprietário.
- **Dependências de voz:** a avaliação para uma prova de conceito está em [VOICE_DEPENDENCIES.md](VOICE_DEPENDENCIES.md).
