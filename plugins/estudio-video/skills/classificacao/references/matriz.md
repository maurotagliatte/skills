# Matriz: classificação → CTA → formato → elementos → som → KPI

Espelho de `design-system/scripts/estudio_ds/classificacao.py` (mudou aqui, mude lá). `classificar.py ver`
imprime a direção de um vídeo. Os textos abaixo são o **padrão**; cada projeto sobrescreve frases de CTA, textos de
funil e tipo, conceitos de evento e palavras de venda no bloco `classificacao` do `.estudio-video/projeto.json`, e o
CTA de conversão (sub, botão, URL) no bloco `cta`.

## Série (campo opcional `serie`)
Slug de `.estudio-video/elementos/series/<serie>.json`. `direcao()["serie"]` devolve o slug; o editor puxa os
elementos fixos, o re-gancho e o fecho com `estudio_ds.elementos` (`references/central-de-elementos.md`). Slug
inválido é erro no `validar()`; o rótulo ganha " · série <slug>".

## Funil (regra do CTA)
| Funil | Objetivos aceitos | Formato | CTA |
|---|---|---|---|
| topo | compartilhar, comentar, curtir, seguir | gancho que qualquer pessoa do público entende sem contexto; caso ou dor reconhecível; nada de produto | de audiência; **sem produto, oferta, vagas, inscrição nem URL** (venda no topo = bloqueio no QA) |
| meio | salvar, comentar, seguir, compartilhar | valor que se guarda: passo a passo em cadeia, roteiro, checklist | uma ação de valor; menção de venda = aviso |
| fundo | converter, comentar | prova + oferta real (só o que está nas fontes de verdade do projeto e vale na data) | o CTA do `projeto.json` (`cta.sub`, `cta.botao`, `cta.url`), botão `destaque` e URL |

Botão e URL só no fundo. Um CTA por vídeo.

## Objetivo → CTA → KPI principal
| Objetivo | Frase padrão (sub do cartão) e variações | Extra no cartão | KPI principal (por mil de alcance) |
|---|---|---|---|
| compartilhar | "Encaminhe para quem precisa ver isso." · "Manda para aquele amigo que vive isso." | — | `compart_por_mil` |
| comentar | "Comenta aí: você faria igual?" · "Comente a palavra-chave e eu te mando o material." | — | `coment_chave_por_mil` |
| salvar | "Salve para usar depois." | ícone salvar | `salvos_por_mil` |
| curtir | "Curta se você já passou por isso." | — | `curtidas_por_mil` |
| seguir | "Siga para ver o próximo." | — | `seguidores_por_mil` |
| converter | `cta.sub` do projeto | botão `cta.botao`, URL `cta.url` | `conversoes_por_mil` (+ cliques) |

A frase do cartão (`frase_html`) continua ligada ao gancho (loop); a linha acima é a ação. "Comenta aí…" pede a
pergunta do vídeo no lugar de "você faria igual?".

## Tipo → formato → elementos → som
| Tipo | Formato | Componentes (comece por eles) | Som |
|---|---|---|---|
| identificacao | par para par, dor em lista | `checklist`, `duas_colunas`, `tarja` (A x B), `pilula` | pop, woosh, slide; música animada 110-125 bpm |
| humor | trend / punchline; o corte seco é a piada | `chat.chat`, `efeitos.virada`, `tarja` | notif, digit, bipe de censura, pop |
| estudo | conteúdo em cadeia de perguntas, capítulos, analogia na tela | `titulo_capitulos`, `cadeia`, `ecg`, `check_x`, `pilulas`, `linha_do_tempo` | slide, pops alternados, bipe, drop só no clímax |
| polemico | afirmação forte + discordância, contraste em pares; pergunta binária no fim | `tarja` (A x B), `etiqueta_riscada`, `duas_colunas` | woosh, risco, 1 drop na discordância |
| evento | moldura da data no gancho e no CTA (envelhece em dias) | `etiqueta_riscada`, `carimbo_promo` no CTA | impacto curto + pop no carimbo |

## Exemplos
| Classificação | CTA |
|---|---|
| topo · identificacao/polemico · compartilhar | "Encaminhe para quem precisa ver isso." / "Comenta aí…"; sem produto nem oferta |
| meio · estudo · salvar | "Salve para usar depois." + ícone salvar |
| fundo · converter | o CTA do projeto, botão e URL |
| topo · identificacao+evento · compartilhar · black-friday | carimbo "BLACK FRIDAY" + "Nessa Black Friday, não economize em <o que importa>." + a frase de compartilhar |

## Conceitos sazonais
| Evento | Linguagem visual | Componente | Som |
|---|---|---|---|
| black-friday | promoção de TV: a etiqueta cai com impacto, sacudida e flash | `cta.cta(..., carimbo="BLACK FRIDAY")` ou `carimbo_promo`; `etiqueta_riscada` no gancho | `impacto` curto + `pop_b` (ou `kaching`, se a biblioteca tiver) |

Evento sem linha aqui nem em `classificacao.conceitos` do projeto: proponha em `DECISOES.md` e pergunte ao aprovador.
