# Tokens (espelho de `scripts/estudio_ds/tokens.py` e do `PADRAO` de `projeto.py`)

Valores da marca: `.estudio-video/projeto.json` do projeto. Regra que vale para todos: mude o `PADRAO` e esta página
juntos, e registre no histórico no fim.

## Cor: paleta por papel

O código só conhece **papéis**; os valores vêm de `cores` no `.estudio-video/projeto.json` (padrão neutro em
`scripts/estudio_ds/projeto.py`). No CSS cada papel vira variável: `var(--fundo)`, `var(--destaque)`,
`var(--destaque-claro)`... (o `_` vira `-`). Em f-string Python, `T.FUNDO`, `T.DESTAQUE`...

| Papel | Uso |
|---|---|
| `fundo` | fundo do CTA e dos cartões claros, texto sobre cartão escuro, balão da IA |
| `texto` | texto sobre `fundo`; base do cartão translúcido `cartao` sobre o vídeo |
| `destaque` | 1-2 palavras-tese por vídeo, chip "quente", ✕, tarja do bipe, URL, botão do CTA. Nunca puro sobre o vídeo: só sobre `fundo` ou pílula `realce` |
| `realce` | marca-texto, rótulo (tag), pílula, itálico de destaque em fundo escuro |
| `acento` | traço de gráfico, acento em fundo escuro (branco sobre acento costuma dar < 3:1: evite no botão) |
| `branco` | legenda sobre vídeo |
| `ok` | ✓ dos componentes |
| `cartao` | cartão translúcido sobre o vídeo (ex.: `rgba(<texto>, .84)`) |
| `apoio` | linha secundária do CTA |
| `promo` | só no `carimbo_promo(paleta="promo")`, com `texto`, quando o fundo é vermelho/quente; o padrão do carimbo é `destaque` + `fundo` |
| `destaque_claro`, `destaque_suave`, `destaque_sombra` | tons do destaque sobre fundo escuro, item quente, sombra do botão |
| `linha`, `apoio_claro`, `texto_suave`, `bolha`, `costura` | traços e textos secundários dos componentes, balão do chat, costura de elementos |

Confira contraste (AA de texto grande ≥ 3:1) no `check` do HyperFrames sempre que a paleta mudar.

## Tipografia

O CSS usa duas famílias por papel: `"Titulo"` (serifada/display) e `"Texto"` (sem serifa). O `projeto.json` diz qual
fonte real faz cada papel (`fontes.titulo`, `fontes.texto`, com os arquivos `.ttf` em `.estudio-video/fontes/`);
`tokens.font_face()` registra os dois nomes (o do papel e o real, que o Figma usa nos SVGs) e
`midia.copiar_fontes()` copia os arquivos para `assets/fonts/` do vídeo. Prefira fontes variáveis (pesos 200-900).

| Uso | Família | Peso | Tamanho |
|---|---|---|---|
| Legenda comum | Titulo | 500 | 64 px, entrelinha 1,12 |
| Linha pequena acima da palavra grande | Texto | 500 | 56 px |
| Palavra grande | Titulo | 600 (itálico 500 nas viradas) | `min(150, 880 / (0,56 × caracteres))` px |
| Título de cartão | Titulo | 600 | 64-72 px |
| Texto de cartão / chip / pílula | Texto | 600-700 | 34-44 px |
| CTA título | Titulo | 600 | 76 px |

## Quadro e posições (1080 × 1920, 30 fps)

| Item | Valor |
|---|---|
| Safe zone | texto essencial fora de y < 250, y > 1500 e x > 950 |
| Rosto | centro em y ≈ 900, x = 540 |
| Punch | 1,4 / 1,52 alternado a cada jump cut (footage pequena, ex.: WhatsApp); até 1,6-1,7 para tirar marca da borda |
| Escala por rosto | original de celular: rosto em ~650 px (escala 1,0-1,5) e punch ×1,1; automático quando o punch fixo deixaria o rosto > 750 px (`escala_do_corte(..., rosto=)`) |
| Desfoque de marca | elipse, `backdrop-filter: blur(24px)`; objeto na mão NÃO se cobre por padrão (`marcas.cobrir_objeto_na_mao`) |
| Carimbo promo | 820 × 190, top 330 no CTA (cartão desce para 600), rotação -6°, raio 22, borda interna 5 px |
| Legenda | left/right 130 px; topo = queixo + 70 px, entre 1240 e 1360; bloco grande sobe 50 px |
| Componentes | faixa y 170-640 (acima da cabeça), left/right 90 px, raio 30 px |
| CTA | cartão `fundo` em top 520, left/right 80 px, raio 36 px; fundo = último quadro, blur 14 px desde o 1º quadro, brilho 1 → 0,55 em 0,3 s; botão destaque |

## Movimento

| Item | Valor |
|---|---|
| Entrada de legenda | 0,22 s, opacidade 0→1, blur 10→0 px, y 12→0, `power2.out`; sombra `0 2px 6px rgba(26,18,16,.55), 0 3px 28px rgba(26,18,16,.6)` |
| Componente no quadro 0 | sem fade: escala 1,06 → 1 em 0,35 s |
| Entrada de cartão | 0,35 s, `back.out(1.6)`, y -30→0, escala 0,94→1 |
| Item (chip, pílula) | 0,28 s, `back.out(2)`, na palavra |
| Traço (ECG, monitor) | `stroke-dashoffset` 1→0, `ease:none`, acompanhando a fala |
| Segurar | último item ≥ 0,8 s no ar |
| Carimbo promo | queda 0,16 s (escala 3 → 0,94, power3.in), assenta `back.out(4)` 0,3 s, flash .75 → 0 em 0,2 s, sacudida 3 quadros |
| Ritmo | mudança estrutural a cada ≤ 3 s; 25-35 por minuto |
| Re-gancho | `REGANCHO_INTERVALO_S` 10-15 s: além do gancho, um re-gancho visual com efeito diferente do resto (QA: nenhum = alto; > 16 s = médio) |

## Som e entrega

| Item | Valor |
|---|---|
| Loudness | -14 LUFS integrado (±1), true peak ≤ -1 dBTP |
| Música | 110-125 bpm, trecho de energia, volume 0,11 sob a voz |
| SFX | volumes 0,35-0,55; cauda cortada a -50 dBFS; sync no ataque; até 25 por minuto (a Pagina avisa) |
| Duração | ≤ `formato.duracao_max_s` (padrão 45 s: fala ~110 palavras + CTA 3-4 s) |

## Histórico
- 2026-11-25: tokens extraídos dos primeiros Reels de um projeto real (criação do plugin).
- 2026-11-26 (3 Reels de Black Friday): botão do CTA acento → destaque (contraste); fundo do
  CTA desfocado desde o 1º quadro (sem dip to black); sombra da legenda sem brilho branco; escala por rosto
  (`ROSTO_ALVO_PX` 650, `ROSTO_MAX_PX` 750, `PUNCH_ROSTO` 1,1, `ESCALA_ROSTO` 1,0-1,5); `MARCA_BLUR_PX` 16 → 24;
  `SFX_POR_MIN_MAX` 25. Todos vieram de correção feita à mão nos 3 `gerar.py` e aceita pelo QA.
- 2026-11-26 (pedidos do aprovador): `COBRIR_TRANSMISSOR = False` (hoje `marcas.cobrir_objeto_na_mao`) (o blur rastreado na mão "parece esconder a unha");
  `PROMO` #ffd23f e as medidas/tempos do `carimbo_promo` (conceito Black Friday = promoção de TV).
- 2026-11-26 (pedido do aprovador, central de elementos): `REGANCHO_INTERVALO_S` (10, 15) — "manter uma edição com efeitos
  diferentes ao longo do vídeo, pra ir mantendo os ganchos"; elementos SVG do Figma entram com `elementos.usar` (tempos de
  cair 0,42 s + quique 0,24 s, carimbo igual ao `carimbo_promo`, traço 1,0 s).
- 2026-12-03 (v2.0, plugin genérico `estudio-video`): cores e fontes passam a ser papéis (`fundo`, `texto`,
  `destaque`, `realce`, `acento`... e `"Titulo"`/`"Texto"`) com valores no `projeto.json` de cada cliente; os tons que
  estavam escritos à mão nos componentes viraram tokens derivados (`destaque_claro`, `linha`, `bolha`...).
