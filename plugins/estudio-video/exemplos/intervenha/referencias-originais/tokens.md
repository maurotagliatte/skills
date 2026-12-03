# Tokens (espelho de `scripts/intervenha_ds/tokens.py`)

Mudou aqui, mude lá (e vice-versa), e registre no histórico no fim.

## Cor: paleta de estudo (vigente)

| Token | Hex | Uso |
|---|---|---|
| Papel | `#fdfaf6` | fundo do CTA, texto sobre cartão escuro, balão da IA |
| Tinta | `#2d2729` | texto sobre Papel; cartão translúcido `rgba(45,39,41,.84)` sobre vídeo |
| Caneta | `#d0303f` | 1-2 palavras-tese por vídeo, chip "quente" (parada), ✕, tarja do bipe, URL, botão do CTA. Nunca pura sobre o vídeo (1,5:1): só sobre Papel ou pílula Grifo |
| Grifo | `#fbd0cb` | marca-texto, rótulo (tag), pílula, itálico de destaque em fundo escuro |
| Coral | `#f4736b` | traço de ECG, acento em fundo escuro (o botão Coral com branco dava 2,65-2,8:1: saiu) |
| Branco | `#ffffff` | legenda sobre vídeo |
| OK | `#3f8f6b` | ✓ dos componentes |
| Cinza texto | `#6b5e57` | linha secundária do CTA |
| Amarelo promo | `#ffd23f` | só no `carimbo_promo(paleta="amarelo")`, com Tinta (10,1:1), quando o fundo é vermelho/quente; o padrão do carimbo é Caneta + Papel (4,83:1) |

Não valem mais: Rubor, Rubi, Pele, Carvão, Vinho (rodada 1).

## Tipografia

| Papel | Fonte | Peso | Tamanho |
|---|---|---|---|
| Legenda comum | Literata | 500 | 64 px, entrelinha 1,12 |
| Linha pequena acima da palavra grande | Plus Jakarta Sans | 500 | 56 px |
| Palavra grande | Literata | 600 (itálico 500 nas viradas) | `min(150, 880 / (0,56 × caracteres))` px |
| Título de cartão | Literata | 600 | 64-72 px |
| Texto de cartão / chip / pílula | Plus Jakarta Sans | 600-700 | 34-44 px |
| CTA título | Literata | 600 | 76 px |

Arquivos: `assets/fonts/Literata.ttf`, `Literata-Italic.ttf` (variáveis 200-900) e `PlusJakartaSans.ttf`
(variável 200-800), copiados por `midia.copiar_fontes()`. No CSS a família sans se chama `"Jakarta"`.

## Quadro e posições (1080 × 1920, 30 fps)

| Item | Valor |
|---|---|
| Safe zone | texto essencial fora de y < 250, y > 1500 e x > 950 |
| Rosto | centro em y ≈ 900, x = 540 |
| Punch | 1,4 / 1,52 alternado a cada jump cut (footage pequena, WhatsApp); até 1,6-1,7 para tirar marca da borda |
| Escala por rosto | original de iPhone: rosto em ~650 px (escala 1,0-1,5) e punch ×1,1; automático quando o punch fixo deixaria o rosto > 750 px (`escala_do_corte(..., rosto=)`) |
| Desfoque de marca | elipse, `backdrop-filter: blur(24px)`; transmissor na mão NÃO se cobre (`COBRIR_TRANSMISSOR = False`) |
| Carimbo promo | 820 × 190, top 330 no CTA (cartão desce para 600), rotação -6°, raio 22, borda interna 5 px |
| Legenda | left/right 130 px; topo = queixo + 70 px, entre 1240 e 1360; bloco grande sobe 50 px |
| Componentes | faixa y 170-640 (acima da cabeça), left/right 90 px, raio 30 px |
| CTA | cartão Papel em top 520, left/right 80 px, raio 36 px; fundo = último quadro, blur 14 px desde o 1º quadro, brilho 1 → 0,55 em 0,3 s; botão Caneta |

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
| Duração | ≤ 45 s (fala ~110 palavras + CTA 3-4 s) |

## Histórico
- 2026-11-25: tokens extraídos dos Reels Rabdomiólise, Diagnóstico R2 e Trend GPT (criação do plugin).
- 2026-11-26 (3 Reels Black Friday: reel-gravacao-2611, bf-b, bf-c): botão do CTA Coral → Caneta (contraste); fundo do
  CTA desfocado desde o 1º quadro (sem dip to black); sombra da legenda sem brilho branco; escala por rosto
  (`ROSTO_ALVO_PX` 650, `ROSTO_MAX_PX` 750, `PUNCH_ROSTO` 1,1, `ESCALA_ROSTO` 1,0-1,5); `MARCA_BLUR_PX` 16 → 24;
  `SFX_POR_MIN_MAX` 25. Todos vieram de correção feita à mão nos 3 `gerar.py` e aceita pelo QA.
- 2026-11-26 (pedidos do Mauro): `COBRIR_TRANSMISSOR = False` (o blur rastreado na mão "parece esconder a unha");
  `AMARELO_PROMO` #ffd23f e as medidas/tempos do `carimbo_promo` (conceito Black Friday = promoção de TV).
- 2026-11-26 (pedido do Mauro, central de elementos): `REGANCHO_INTERVALO_S` (10, 15) — "manter uma edição com efeitos
  diferentes ao longo do vídeo, pra ir mantendo os ganchos"; elementos SVG do Figma entram com `elementos.usar` (tempos de
  cair 0,42 s + quique 0,24 s, carimbo igual ao `carimbo_promo`, traço 1,0 s).
