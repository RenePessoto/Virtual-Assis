# Voice error analysis · Análise dos erros de voz

What went wrong in the 380 recordings used to evaluate VOX 0.1.0-alpha.2. · O que deu errado nas 380 gravações usadas para avaliar o VOX 0.1.0-alpha.2.

**The recognizer, not the grammar, is the main problem.** Of 91 errors, 82 involve the word VOX itself, and 49 of them have nothing else wrong.

**O problema principal é o reconhecedor, não a gramática.** De 91 erros, 82 envolvem a própria palavra VOX, e em 49 deles nada mais está errado.

- - -

## Where the errors are · Onde estão os erros

| Cause · Causa | Tuning · Ajuste (252) | New voices · Vozes novas (128) | Total |
| --- | --- | --- | --- |
| Only the word VOX · Só a palavra VOX | 23 | 26 | **49** |
| VOX and the command · VOX e o comando | 11 | 22 | **33** |
| Only the command · Só o comando | 4 | 3 | **7** |
| Search terms · Termos da pesquisa | 2 | 0 | **2** |
| **Total** | **40** | **51** | **91** |

An error is any text whose meaning differs from what was said, even when VOX rightly did nothing. That is why invalid commands are also counted. · Um erro é qualquer texto cujo sentido difere do que foi dito, mesmo quando o VOX, corretamente, não fez nada. Por isso os comandos inválidos também contam.

By the categories requested: · Pelas categorias pedidas:

| Category · Categoria | Result · Resultado |
| --- | --- |
| Word VOX not recognized · Palavra VOX não reconhecida | 82 |
| Command written wrong · Comando transcrito errado | 40 (33 together with VOX · 33 junto com VOX) |
| Intent misread from a correct text · Intenção mal interpretada em texto correto | 0 |
| Wrong argument · Argumento errado | 2 |
| Ambiguous commands · Comandos ambíguos | 0 in this set; see below · 0 neste conjunto; veja abaixo |
| False activations · Falsas ativações | 0 in this set; see below · 0 neste conjunto; veja abaixo |

**Whose fault:** the recognizer in 89, the recognizer and the grammar in 2, the grammar alone in 0. · **De quem é a falha:** do reconhecedor em 89, do reconhecedor e da gramática em 2, só da gramática em 0.

- - -

## The two wrong actions on record · As duas ações erradas registradas

| Said · Dito | Written · Escrito | Done · Feito |
| --- | --- | --- |
| "VOX, abra o YouTube" (noise · ruído) | "Вокс Авро ютуб." | Answered as if only called · Respondeu como se só tivesse sido chamado |
| "VOX, oi" (clean · limpo) | "Вокс Ой." | Same · Igual |

1. The recognizer covers 25 languages and has no way to be told which one to use. It took these short phrases for Russian. · O reconhecedor cobre 25 idiomas e não há como dizer a ele qual usar. Ele tomou essas frases curtas por russo.
2. The grammar accepts "Вокс" as VOX and then discards the other Cyrillic letters. Only the name is left, and it is read as a bare call. · A gramática aceita "Вокс" como VOX e depois descarta as outras letras cirílicas. Sobra só o nome, lido como um chamado simples.

Both ended in a spoken answer, not in a site being opened. The grammar could say "I did not understand" when it discards text; this is a small fix for whoever maintains the product, and it was **not** made here.

As duas terminaram em uma resposta falada, não em um site aberto. A gramática poderia dizer "não entendi" ao descartar texto; é uma correção pequena para quem mantém o produto e **não** foi feita aqui.

- - -

## Two more that the alpha.2 count hid · Mais duas que a contagem da alpha.2 escondia

The alpha.2 evaluation did not check the words searched, and said so. Checking them shows two searches for the wrong thing, so the real count is **4 wrong actions, not 2**. · A avaliação da alpha.2 não conferia as palavras pesquisadas, e avisava isso. Ao conferi-las, aparecem duas pesquisas pela coisa errada: a conta real é de **4 ações erradas, não 2**.

| Said · Dito | Searched · Pesquisado |
| --- | --- |
| "VOX, pesquise receita de bolo" | "receita de gobo" |
| "VOX, procure por previsão do tempo" | "pervisão do tempo" |

- - -

## A risk that set did not test · Um risco que aquele conjunto não testava

To make up for the misheard name, alpha.2 accepts similar words: "Fox", "Box", "Voz" and others. New recordings of real commands after those words show the price. · Para compensar o nome mal ouvido, a alpha.2 aceita palavras parecidas: "Fox", "Box", "Voz" e outras. Gravações novas de comandos reais depois dessas palavras mostram o preço.

| Validation set · Conjunto de validação | With the list · Com a lista | Only "VOX" · Só "VOX" |
| --- | --- | --- |
| Undue actions, of 468 phrases without VOX · Ações indevidas, de 468 frases sem VOX | 68 | 0 |
| Correct in Portuguese, of 440 · Certos em português, de 440 | 186 | 152 |
| Correct in English, of 704 · Certos em inglês, de 704 | 481 | 318 |

All 68 are phrases such as "Fox, what time is it?" In 6.7 hours of real people talking about other things there was no action at all. The second column was computed from the texts already written; it is not a new experiment.

As 68 são frases como "Fox, what time is it?". Em 6,7 horas de pessoas reais falando de outros assuntos, não houve nenhuma ação. A segunda coluna foi calculada a partir dos textos já escritos; não é um novo experimento.

- - -

Data · Dados: [`results/alpha2_errors.csv`](results/alpha2_errors.csv), `results/commands_validation_alpha2.csv`. Script: [`errors.py`](errors.py).
