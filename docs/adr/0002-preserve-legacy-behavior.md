# ADR 0002 — Preserve legacy behavior · Preservar o comportamento legado

**Status:** direction set by the owner; implementation reviewed independently at `7c87132` · diretriz do proprietário; implementação revisada de forma independente em `7c87132`. Superseded by · Substituído pelo [ADR 0007](0007-retire-legacy-comparison.md)

## Context · Contexto

The original had no tests and included odd behaviors, such as saying "GOOD NIGHT." at noon.

O original não tinha testes e apresentava comportamentos estranhos, como dizer "GOOD NIGHT." ao meio-dia.

## Decision · Decisão

- Record 33 scenarios from the original and require the new code to match them. · Registrar 33 cenários do original e exigir que o novo código os reproduza.
- Keep odd behaviors during the restructuring and fix them later, each in its own change. · Manter os comportamentos estranhos durante a reestruturação e corrigi-los depois, cada um em sua própria alteração.
- List every deliberate difference in the test and in the [engineering report](../ENGINEERING_FOUNDATION.md). · Listar toda diferença intencional no teste e no [relatório de engenharia](../ENGINEERING_FOUNDATION.md).

## Consequences · Consequências

- Restructuring and behavior changes can be reviewed separately. · Reestruturação e mudanças de comportamento podem ser revisadas separadamente.
- Known defects remain for now. · Defeitos conhecidos permanecem por enquanto.
- Searches now use `open_new_tab`, like the other sites, instead of `open`. The recordings do not distinguish the two. · Pesquisas agora usam `open_new_tab`, como os outros sites, em vez de `open`. Os registros não distinguem os dois.
