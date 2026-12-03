# Matriz: classificação → CTA → formato → elementos → som → KPI

Espelho de `design-system/scripts/intervenha_ds/classificacao.py` (mudou aqui, mude lá). `classificar.py ver`
imprime a direção de um Reel.

## Série (campo opcional `serie`)
Slug de `design-system/assets/elementos/series/<serie>.json`. `direcao()["serie"]` devolve o slug; o editor puxa os
elementos fixos, o re-gancho e o fecho com `intervenha_ds.elementos` (`references/central-de-elementos.md`). Slug
inválido é erro no `validar()`; o rótulo ganha " · série <slug>".

## Funil (regra do CTA)
| Funil | Objetivos aceitos | Formato | CTA |
|---|---|---|---|
| topo | compartilhar, comentar, curtir, seguir | gancho que qualquer médico entende sem contexto; caso ou dor reconhecível; nada de produto | de audiência; **sem curso, turma, vagas, candidatura nem URL** (venda no topo = bloqueio no QA) |
| meio | salvar, comentar, seguir, compartilhar | valor que se guarda: conduta em cadeia, roteiro, checklist | uma ação de valor; menção de venda = aviso |
| fundo | converter, comentar | prova + oferta real (só o que está em `web/src/content/site.ts` e vale na data) | turma fundadora / candidatura, botão Caneta e URL |

Botão e URL só no fundo. Um CTA por vídeo.

## Objetivo → CTA → KPI principal
| Objetivo | Frase padrão (sub do cartão) e variações | Extra no cartão | KPI principal (por mil de alcance) |
|---|---|---|---|
| compartilhar | "Encaminhe para seus colegas médicos." · "Manda para o colega que dá plantão amanhã." | — | `compart_por_mil` |
| comentar | "Comenta aí: você faria igual?" · "Comente 60 e eu te mando o checklist." | — | `coment_chave_por_mil` |
| salvar | "Salve para o próximo plantão." | ícone salvar | `salvos_por_mil` |
| curtir | "Curta se você já passou por isso." | — | `curtidas_por_mil` |
| seguir | "Siga para ver o próximo caso." | — | `seguidores_por_mil` |
| converter | "turma fundadora · 10 vagas" | botão "Quero me candidatar", URL | `candidaturas_por_mil` (+ cliques) |

A frase do cartão (`frase_html`) continua ligada ao gancho (loop); a linha acima é a ação. "Comenta aí…" pede a
pergunta do vídeo no lugar de "você faria igual?".

## Tipo → formato → elementos → som
| Tipo | Formato | Componentes (comece por eles) | Som |
|---|---|---|---|
| identificacao | par para par, dor em lista (Izadora) | `checklist`, `duas_colunas`, `tarja` (A x B), `pilula` | pop, woosh, slide; música animada 110-125 bpm |
| humor | trend / punchline; o corte seco é a piada | `chat.chat`, `efeitos.virada`, `tarja` | notif, digit, bipe de censura, pop |
| estudo | conduta em cadeia, capítulos, analogia na tela | `titulo_capitulos`, `cadeia`, `ecg`, `check_x`, `pilulas`, `linha_do_tempo` | slide, pops alternados, bipe de monitor, drop só na parada |
| polemico | afirmação forte + discordância, contraste em pares; pergunta binária no fim | `tarja` (A x B), `etiqueta_riscada`, `duas_colunas` | woosh, risco, 1 drop na discordância |
| evento | moldura da data no gancho e no CTA (envelhece em dias) | `etiqueta_riscada`, `carimbo_promo` no CTA | impacto curto + pop no carimbo |

## Exemplos
| Classificação | CTA |
|---|---|
| topo · identificacao/polemico · compartilhar | "Encaminhe para seus colegas médicos." / "Comenta aí…"; sem curso nem turma |
| meio · estudo · salvar | "Salve para o próximo plantão." + ícone salvar |
| fundo · converter | turma fundadora / candidatura, botão e URL |
| topo · identificacao+evento · compartilhar · black-friday | carimbo "BLACK FRIDAY" + "Nessa Black Friday, não economize na passagem de plantão." + "Encaminhe para seus colegas médicos." |

## Conceitos sazonais
| Evento | Linguagem visual | Componente | Som |
|---|---|---|---|
| black-friday | promoção de TV: a etiqueta cai com impacto, sacudida e flash | `cta.cta(..., carimbo="BLACK FRIDAY")` ou `carimbo_promo`; `etiqueta_riscada` no gancho | `impacto` (Impactos/SFX - Impacto #42) + `pop_b` (não há caixa registradora na biblioteca) |

Evento sem linha aqui: proponha em `DECISOES.md` e pergunte ao Mauro.
