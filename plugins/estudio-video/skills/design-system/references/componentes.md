# Componentes ilustrativos

O aprovador pediu "elementos animados e componentes ilustrativos" no Rabdomiólise v2: vídeo só de cabeça falante e
legenda ficou fraco. Princípio igual ao da referência Kallaway: a explicação vira ilustração de interface.

## Regras
- Um componente por bloco técnico (mecanismo, sequência, conduta, lista, comparação).
- Faixa y 170-640, acima da cabeça. Nunca sobre o rosto nem sobre a legenda.
- Nasce na palavra (o `t` vem de `edl.tempo_da_palavra`), ou até 2 quadros antes. Item de lista entra na
  palavra daquele item.
- Diz o que a fala sozinha não mostra e nada que ela não disse: sem dose, sem número fora da fala.
- No máximo 3 elementos novos por tela. destaque só no item "quente".
- O último item fica ≥ 0,8 s no ar (o cartão pode atravessar o corte).
- Cada item tem um SFX (a função já agenda) e um evento para o QA.

Antes de qualquer componente, procure na **central de elementos** (`central-de-elementos.md`): manifesto →
Figma "06 · Elementos · Reels" → este catálogo. Forma/ilustração nova (post-it, rota, etiqueta, selo) nasce no
Figma e entra com `elementos.usar`; aqui ficam os componentes de lógica animada.

## Catálogo

| Função | Quando | Exemplo real | SFX |
|---|---|---|---|
| `barra(p, id, t0, t1, rotulo, valor, sub_esq, sub_dir, t_marca)` | progresso, distância, tempo que corre | "MARATONA 42 km · 24 anos" com "?" em "morre" | woosh na entrada, pop no marcador |
| `monitor(p, id, t0, t1, texto, t_texto)` | pergunta clínica aberta | monitor com traço e "quando?" em "parar" | woosh, bipe |
| `cadeia(p, id, t0, t1, [(texto, t)...])` | mecanismo causa → efeito | músculo rompe → K⁺ ↑ → coração → parada | pops alternados, drop no último |
| `ecg(p, id, t0, t1, rotulos, t_alterado, t_parada)` | ritmo que muda | sinusal → T apiculada · QRS largo → PCR | bipes de monitor, drop na parada |
| `check_x(p, id, t0, t1, titulo, t_titulo, [(ok, texto, t)...])` | o que faz / o que não faz | gluconato: ✕ não baixa o K⁺ / ✓ estabiliza a membrana | slide, pops |
| `pilulas(p, id, t0, t1, titulo, [(texto, t)...])` | lista de fármacos, sinais, passos | furosemida · salbutamol · glicoinsulina | woosh, pops |
| `cartao(p, id, t0, t1, titulo, linhas)` | definição curta, frase-síntese | — | woosh |
| `titulo_capitulos(p, id, t0, t1, titulo_html, [(nome, t)...], t_contador, piscar)` | manchete fixa + capítulos numerados (versão de estudo, TECNICAS.md T3) | "O que não tem *desconto* no plantão" + chip 1/2 · Antibiótico prévio → 2/2 · Descrição da dor (reel-bf-c-estudo) | slide em t-0,2 + pop_a em t |
| `elementos.usar(p, id, t0, t1, campos=, anim=)` | qualquer elemento da central (SVG do Figma): post-it de estudo, rota, etiqueta, carimbo da série | `postit-estudo` caindo com "Prontuário · dor · evolução" | `pop_a` (cair), `slide` (desenhar), `impacto`+`pop_b` (carimbo), `woosh_a` (entrar) |
| `elementos.regancho(p, serie, t0, t1)` | re-gancho padrão da série no meio do vídeo (≥ 0,5 s + 0,3 s/palavra) | "Semana de Black Friday · por que você não deve economizar?" | `impacto` + `pop_b` |
| `chat.chat(p, id, t0, t1, itens)` | trend "pedi pra IA" | roast com tarja no palavrão | enviado, notif, digitando, bipe |
| `tarja(p, id, 0, t1, forte, fraco, t_forte=, t_fraco=)` | gancho mudo "A x B", no quadro 0 | "INFARTO x dor muscular" (reel-gravacao-2611) | woosh; pulsos nas palavras |
| `tarja_papel(p, id, 0, t1, linha, destaque, t_destaque=, t_tremer=)` | gancho como recado em papel; destaque vira destaque | "todos somos médicos, mas não seja o / médico do dia seguinte" (bf-b) | woosh |
| `pilula(p, id, t0, t1, texto)` | a resposta curta que fecha a pergunta do gancho | "O PRONTUÁRIO" (A) | pop |
| `etiqueta_riscada(p, id, t0, t1, sobre, titulo_html, t_titulo=, t_risco=, selo=, t_selo=, verso_html=, t_verso=)` | moldura de data/oferta negada | "SEMANA DA BLACK FRIDAY" riscada em "desconto" + -0% (A, C); vira "PASSAGEM DE PLANTÃO" (B) | woosh/slide, risco, pop no selo |
| `checklist(p, id, t0, t1, titulo, [dict(txt, t, t_txt, marcas=[(ok/x/?/risco/pisca, t)])])` | o que tem que estar no prontuário, itens que se preenchem | "dor torácica" riscada, linhas vazias, "descrição da dor" ✓ (A); esqueleto + "?" em "perguntar" (C) | slide, pop, risco, ok |
| `duas_colunas(p, id, t0, t1, [col1, col2], t_col2=, t_sep=, t_juntar=)` | comparação lado a lado | DOR 1 x DOR 2 com silhuetas que se sobrepõem em "no mesmo lugar" (A, C) | woosh, slide, pops, woosh no juntar |
| `passagem(p, id, t0, t1, rotulos, t_conversa=, t_fim_conversa=, t_destaque=, t_ok=)` | passagem de plantão, quem sai x quem entra | balões em "conversar", ✓ em "precisa saber" (bf-b) | woosh, ok |
| `linha_do_tempo(p, id, t0, t1, [(texto, t, marca)], t_sai=)` | evolução do caso | chegou → analgesia → reavaliou ✓ → dor persiste ✕ (bf-b) | slide, pops, ok, risco |
| `titulo_capitulos(p, id, t0, t1, None, ...)` | só o chip de capítulo (sem manchete) | "1/2 Antibiótico prévio" | slide + pop |
| `carimbo_promo(p, id, t0, t1, selo_html, sobre=, top=, paleta="caneta"/"amarelo", sacudir=[...])` → `(sel, t_impacto)` | CTA de evento (conceito sazonal: Black Friday = promoção de TV), ou na palavra do evento | "BLACK FRIDAY" que cai sobre o cartão do CTA (`cta.cta(..., carimbo="BLACK FRIDAY")`) | `impacto` + `pop_b` (+0,08 s) |

Componente com `t0 = 0` nasce visível no quadro 0 (só assenta na escala): o gancho se lê sem som desde o 1º quadro.
SFX: as funções agendam `ok` e `risco` também; prepare-os no `video-som` (sem o .wav, a Pagina pula com aviso).

## Componente novo
Se o Reel pedir algo fora do catálogo (escala, "cartão do seu short" com
pílulas de pergunta acendendo, como na referência Kallaway), escreva-o no `gerar.py` do Reel seguindo o padrão
de `componentes.py` (função recebe `p`, `id`, tempos; usa `p.el`, `p.anim`, `_sv`). Se servir para outros temas, o
`video-design-system` o generaliza para cá depois do vídeo.

## Manchete fixa (`titulo_capitulos`)
Ocupa y 260-400 em tela cheia; os cartões descem para ~414 e precisam ser compactos (linhas que crescem com
`height`, não com `marginTop`, que o lint barra). Palavra-tese em destaque só sobre pílula realce: destaque pura sobre o
vídeo deu contraste 1,5:1 (erro no `check`).

## Lições dos 3 Reels Black Friday (26/11)
- Texto escondido com `color: transparent` é erro `text_not_painted` no `check`: esconda com `opacity` num `<i>`
  (o `checklist` já faz assim).
- Item que entra depois do cartão: cresça a linha com `height` 0→60 (o lint barra `marginTop` animado).
- Selo/carimbo nunca sobre o texto (cobria o K de BLACK e o M de PASSAGEM: `text_occluded`).
- Cartão de comparação com uma coluna vazia por 8 s fica parado: a coluna 2 entra na palavra (`t_col2`).
- Rótulo de avatar com 150 px estourava (`container_overflow`): a `passagem` usa 170 px.
- "≠" em Jakarta 800: a Titulo não tem o glifo e o fallback saía fino.
- `fromTo` que começa depois do `data-start` do clipe leva `immediateRender:false` (o flash aparecia 3 quadros antes).

## Carimbo de promoção (`carimbo_promo`, 26/11)
Pedido do aprovador: "aquelas promoções de TV que vem um impacto assim e cai uma etiqueta de promoção". Queda em 0,16 s
(escala 3 → 0,94, rotação -20° → -6°, power3.in); no impacto (t0 + 0,16): assenta em 1 com overshoot
(`back.out(4)`), flash Papel .75 → 0 em 0,2 s, sacudida de 3 quadros (16/-11, -12/9, 6/-4 px, scale 1,03) nos
seletores de `sacudir`, `impacto` + `pop_b`. Fonte encolhe para caber; `selo_html` aceita `<br>`.
- **Paleta:** `caneta` (padrão) = destaque + Papel, 4,83:1 (AA de texto grande), fica na paleta de estudo e salta do
  fundo escurecido do CTA; `amarelo` (`AMARELO_PROMO` #ffd23f + texto, 10,1:1) só quando o fundo é vermelho/quente
  e o destaque some nele.
- **Sacudir** só elemento sem transform inline (`#cta-bg`, `#cta`); nunca o `<video>` com css_transform (lint).
- **No CTA:** `cta.cta(..., carimbo="BLACK FRIDAY")` (ou dict de kwargs) põe o carimbo em top 330, desce o cartão
  para 600 e faz o carimbo cair em início + 0,55 s (depois que o cartão assenta); o botão, se houver, vem em +1,05 s.
  Conferido em snapshot no smoke test (queda, flash, sacudida, assentado).
- Sem caixa registradora na biblioteca (procurado em Impactos, Objetos, Interface e Artlist): impacto curto + pop.

## Estudo: post-it, não cartão escuro (aprovador, 26/11)
O cartão escuro de checklist (`checklist`, texto translúcida) ficou desalinhado e "frio" no momento de estudo.
Momento de estudo pede **post-it / bloco de notas** (elemento `postit-estudo` da central, `anim="cair"`), em papel
claro, levemente girado. O `checklist` continua para lista de conduta fora do "estudar".

