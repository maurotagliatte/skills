---
name: classificacao
description: Classificador de vídeos curtos - lê o material, entende o objetivo e classifica com palavras-chave curtas em 3 eixos (funil topo/meio/fundo, tipo identificação/humor/estudo/polêmico/evento, objetivo compartilhar/comentar/salvar/curtir/seguir/converter), grava classificacao.json na pasta do Reel e devolve a direção que ela dá - CTA, formato, componentes, SFX/música, KPI principal e o conceito visual do evento (Black Friday = carimbo de promoção de TV). Use sempre que for começar um vídeo (etapa 1b, antes dos ganchos), escolher ou revisar um CTA, decidir se o vídeo pode falar da oferta, ou quando perguntarem "esse vídeo é para quê?", mesmo sem citar "classificação".
---

# Classificação do vídeo

O agente entende o objetivo do material e classifica o vídeo com palavras-chave
curtas; a classificação dirige **automaticamente** CTA, formato e elementos de edição. Matriz completa:
`references/matriz.md` (dados em `design-system/scripts/estudio_ds/classificacao.py`; mudou um, mude o outro).

## Eixos
| Eixo | Valores | Quantos |
|---|---|---|
| funil | `topo` · `meio` · `fundo` | 1 |
| tipos | `identificacao` · `humor` · `estudo` · `polemico` · `evento` | 1-2 |
| objetivo | `compartilhar` · `comentar` · `salvar` · `curtir` · `seguir` · `converter` | 1 |
| evento | `black-friday` (ou outro, se `evento` estiver nos tipos) | 0-1 |
| serie | slug de `.estudio-video/elementos/series/<serie>.json` (ex.: `black-friday-2026`) | 0-1 |

**Série:** todo vídeo que pertence a uma série a declara (`serie=black-friday-2026`). O editor puxa dela os
elementos fixos, o re-gancho repetido e o fecho (`design-system/references/central-de-elementos.md`); sem série,
só os elementos da Base.

A **motivação** do storytelling (estudo, fomo, fuga-do-medo, curiosidade, identificação) continua: é *por que*
a pessoa consome (id do KPI). A classificação diz *o que* o vídeo pede dela no fim. As duas vão no `ROTEIRO.md`.

## Quem faz (etapa 1b, antes dos ganchos)
1. O `video-curador` sugere no `INVENTARIO.md` uma classificação provável (1 linha, palavras-chave).
2. O `video-storytelling` decide e grava, lendo `material.json`, o pedido do aprovador e `<videos>/kpis/CICLO.md`
   (rode da raiz do projeto, para a lib achar o `.estudio-video/`):
   ```bash
   python3 -I <plugin>/skills/classificacao/scripts/classificar.py novo <videos>/reel-<slug> \
     funil=topo tipos=identificacao,evento objetivo=compartilhar evento=black-friday \
     palavras="<tema>,black friday" justificativa="dor reconhecível por qualquer pessoa do público; data"
   ```
   O script valida (objetivo que não combina com o funil é erro), preenche `rotulo` e `kpi_principal` e imprime a
   direção. Sem resposta do aprovador: segue a classificação proposta e registra "decidido por padrão" em `DECISOES.md`.
3. Cada corte de motivação diferente que vira vídeo próprio ganha o seu `classificacao.json`.

## Como cada agente usa
- **storytelling:** ganchos e CTA a partir de `direcao()`; topo não fala de produto nem de oferta em lugar nenhum.
- **editor:** no `gerar.py`, `D = classificacao.direcao(classificacao.carregar(RAIZ))` e
  `cta.cta(p, FIM, CTA_DUR, frase, **D["cta"], fim_fala=...)`: sub, botão, URL, ícone e carimbo saem da
  matriz. Componentes: comece por `D["elementos"]`. A `Pagina` confere o CTA ao salvar e avisa.
- **som:** `D["som"]` e, em evento, os sons do conceito (`impacto` + `pop_b` no Black Friday).
- **QA:** `qa_auto` confere o CTA com o objetivo; CTA de venda em vídeo de topo é **bloqueio**; CTA que não pede
  a ação do objetivo é achado alto. `python3 -I scripts/classificar.py conferir <reel>` faz o mesmo à mão.
- **KPI:** o objetivo define o KPI principal (`kpi_principal`), registrado com o vídeo (`kpis.py novo ...
  classificacao=<reel>/classificacao.json`).

## Conceitos sazonais
Tema de evento aplica a linguagem visual do evento. **Black Friday = promoção de TV**: a etiqueta cai com impacto
(`componentes.carimbo_promo`, ou `cta.cta(..., carimbo="BLACK FRIDAY")`), sacudida de 3 quadros, flash, impacto
curto + pop. Evento sem conceito na matriz: proponha em `DECISOES.md` e pergunte ao aprovador; não invente estilo.

## classificacao.json
```json
{"funil": "topo", "tipos": ["identificacao", "evento"], "objetivo": "compartilhar", "evento": "black-friday", "serie": "black-friday-2026",
 "palavras": ["<tema>", "black friday"], "justificativa": "...", "quem": "video-storytelling",
 "data": "2026-11-26", "kpi_principal": "compart_por_mil", "rotulo": "topo · identificacao+evento · compartilhar · black-friday"}
```
