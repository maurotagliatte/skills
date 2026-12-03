---
name: design-system
description: Design system vivo de vídeos curtos verticais no HyperFrames, genérico e configurado por projeto (.estudio-video/projeto.json) - paleta por papel, fontes Titulo + Texto, legenda em 2 níveis sem caixa, enquadramento por rosto, cobertura de marcas de terceiros, componentes animados (cartão, barra, chips em cadeia, ECG, check/x, pílulas, tarja de gancho, etiqueta riscada, checklist, dor 1 x dor 2, passagem de plantão, linha do tempo, capítulos, chat com bipe, carimbo de promoção que cai com impacto), CTA final sem tela de marca e guiado pela classificação do vídeo, mapa de SFX da biblioteca de som do projeto e mix a -14 LUFS, com uma biblioteca Python (estudio_ds) que gera o index.html. Use sempre que for montar, editar, corrigir ou revisar o visual ou o som de um vídeo curto do projeto, escrever um build/gerar.py, escolher cor, fonte, posição de legenda ou componente, cobrir uma marca, preparar SFX ou masterizar o áudio, mesmo que o pedido não cite "design system".
---

# Design system de vídeo

Tudo o que funcionou nos primeiros Reels de um projeto real, em código reutilizável e sem a marca de ninguém. Quem
monta um vídeo importa a lib; quem aprende algo novo devolve a lição para cá (ou para o `ERROS.md` do projeto, se for
da marca).

## Marca do projeto
A lib lê `.estudio-video/projeto.json` subindo a partir da pasta atual (ou `ESTUDIO_VIDEO=<pasta>`): paleta por
papel, fontes, CTA, pessoas, biblioteca de som, central de elementos, classificação. Sem projeto, usa o padrão
neutro de `scripts/estudio_ds/projeto.py` e avisa. **Nada de cor, fonte, nome, URL ou caminho de cliente no código.**

## Antes de mexer em qualquer coisa
1. Leia `ERROS.md` deste plugin e o `.estudio-video/ERROS.md` do projeto (o que já custou iteração e a solução).
2. Tokens em `references/tokens.md` (papéis; valores no `projeto.json`). Regras da marca: `.estudio-video/regras.md`.
3. **Central de elementos** (`references/central-de-elementos.md`): este design system é um framework de onde
   procurar, criar e salvar elementos, não um gerador de elemento por vídeo. Regra de ouro: **reutilizar antes de
   criar**. Ordem: manifesto `.estudio-video/elementos/elementos.json` → página do Figma de `elementos.figma`
   (seções "Base" e "Série · <nome>") → componentes da lib. Elemento novo nasce no Figma
   (componente ligado às variáveis, com descrição), é exportado em SVG para `.estudio-video/elementos/<base|serie-...>/<id>.svg`,
   registrado no manifesto e usado com `elementos.usar`. Série (`.estudio-video/elementos/series/<slug>.json`): elementos
   fixos, re-gancho repetido, paleta e fecho; o vídeo declara `serie` no `classificacao.json`.

## A biblioteca (`scripts/estudio_ds/`)
Só stdlib + ffmpeg no caminho principal: roda em `python3 -I` (Python 3.9 do sistema serve).

| Módulo | Para quê |
|---|---|
| `edl` | palavras do faster-whisper → `achar_frase`, `corte` com folga, `montar_edl` (guarda pergunta/componente, aceita cartão sem bruto, não sobrepõe cortes do mesmo bruto), `timeline`, `falas`, `fim_da_fala`, `palavras_na_timeline` (grafia global ou por corte), `conferir_cortes` (30 ms), `tempo_da_palavra`, `vale_de_energia` |
| `projeto` | acha e lê o `.estudio-video/projeto.json` (mescla com o `PADRAO`), `caminho()` relativo à pasta do projeto, `pessoa("aprovador")` |
| `tokens` | papéis de cor (`FUNDO`, `DESTAQUE`...), fontes `"Titulo"`/`"Texto"` e `font_face()`, medidas, safe zones, ritmo e som, tudo vindo do projeto |
| `legenda` | `agrupar` (2 níveis, sem caixa) e o HTML/JS de cada grupo — regras em `references/legenda.md` |
| `enquadramento` | `transform` (rosto em y≈900), punch 1,4/1,52 alternado ou `escala_por_rosto` (original de celular, automático com `rosto=`), `topo_legenda` abaixo do queixo, `legenda_sobre_rosto`, `zoom_minimo_para_tirar` |
| `marcas` | `desfoque_fixo` (marca parada no fundo), `desfocar_elipse` (still, Pillow); `disco_rastreado` e `desfoque_rastreado` só com `pedido=True` (objeto na mão fica visível por padrão) — `references/marcas.md` |
| `componentes` | `barra`, `monitor`, `cadeia`, `ecg`, `check_x`, `pilulas`, `cartao`, `titulo_capitulos` (ou só o chip de capítulo), `tarja`, `tarja_papel`, `pilula`, `etiqueta_riscada`, `checklist`, `duas_colunas` (dor 1 x dor 2), `passagem` (passagem de bastão entre duas pessoas), `linha_do_tempo`, `carimbo_promo` (etiqueta de promoção que cai com impacto) — `references/componentes.md` |
| `elementos` | central de elementos: `procurar` no manifesto, `usar(p, id, t0, t1, campos=, anim=)` (SVG do Figma inline, campos por `data-campo`/`id`, anim `cair`/`desenhar`/`carimbo`/`entrar`), séries (`serie_do_reel`, `regancho`, `fecho`, `conferir_serie`), `marcar_regancho` e `conferir_reganchos` (10-15 s) — `references/central-de-elementos.md` |
| `chat` | chat animado com digitando, revelação por palavra, tarja destaque + bipe em `[[real|m@sc#r@]]` |
| `cta` | CTA sobre o último quadro desfocado (sem dip to black, botão destaque, `fim_fala` tira o woosh de cima da última palavra, `carimbo=` para evento, `sub`/`botao`/`url` = None tiram a linha) |
| `classificacao` | lê `classificacao.json` (funil · tipo · objetivo · evento), `direcao(c)` → kwargs do `cta.cta`, elementos, som, KPI; `conferir_cta` (venda no topo = bloqueio). Matriz: skill `classificacao` |
| `sons` | biblioteca de `som.biblioteca`; `preparar` (corta cauda a -50 dB, mede o ataque, grava `sons.json`), `trecho_de_energia`, `caminho_real` (NFD) — `references/sfx.md` |
| `mix` | `masterizar` (highpass 80, acompressor, loudnorm 2 passes a -14 LUFS, limitador pós-loudnorm) e `medir`; CLI `scripts/masterizar.py` — `references/mix.md` |
| `efeitos` | técnica T2 (`storytelling/references/tecnicas-edicao.md`): `radio` (voz de rádio pré-processada com ffmpeg, cama de estática), `filtro_css` (P&B com lista fixa de funções), `grao` (SVG com semente fixa), `virada` (glitch 3 quadros, flash Papel, cor saturada que assenta, punch) |
| `midia` | `normalizar` footage (1080x1920, 30 fps, AAC 48 kHz), `quadro`, `copiar_fontes` (de `.estudio-video/fontes/`), `contact_sheet` |
| `pagina.Pagina` | junta tudo: confere o CTA com o `classificacao.json` ao salvar, escolhe faixas sem sobreposição, sincroniza SFX pelo ataque (relê `sons.json` ao salvar; pula com aviso som sem .wav), avisa > 25 SFX/min, grava `index.html` e `build/timeline.json` (lido pelo QA) |

Ponto de partida de um vídeo: copie `scripts/modelo_gerar.py` para `<videos>/reel-<slug>/build/gerar.py` e troque
`<<PLUGIN>>` pela pasta do plugin. Rode da raiz do projeto.
Exemplo completo e executável: `scripts/teste_fumaca.py` (dados falsos, roda o lint no fim se achar a CLI do
HyperFrames; com o projeto da pasta atual ou o padrão neutro).
Scripts com OpenCV: `scripts/rastrear_marca.py` (modos `fixo` e `edl`, este para objeto na mão, só se o aprovador pedir; rodar com `uv run --no-project --with "opencv-python-headless==4.10.0.84" --with "numpy<2.3" python -I`).
Mix: `python3 -I scripts/masterizar.py draft.mp4 final.mp4` (`-m estudio_ds.mix` não roda com `-I`).

## Regras de direção (o porquê está no ERROS.md)
- Só a paleta do projeto. `destaque` em no máximo 1-2 palavras-tese por vídeo e no elemento "quente".
- Legenda sem caixa, nunca sobre a boca; medir o rosto por corte.
- Todo bloco técnico tem componente na faixa y 170-640; nasce na palavra; diz o que ela disse, nada além.
- Nunca mais de 3 s sem mudança estrutural. Re-gancho visual a cada 10-15 s, com efeito diferente do resto
  (card da série, repetição do efeito de abertura no clímax, troca de layout).
- Momento de estudo pede post-it/bloco de notas (elemento da central), não o cartão escuro de checklist.
- Fechar com CTA direto sobre o quadro desfocado; sem tela de marca, sem logo (padrão). O CTA segue a classificação do
  vídeo (`classificacao.direcao`): vídeo de topo não fala de produto nem de oferta; evento aplica o conceito (Black Friday =
  `carimbo_promo`).
- SFX "em alta" da biblioteca do projeto, com sync no ataque; nada "dramático".
- Objeto na mão (transmissor de microfone): NÃO cobrir por padrão (o blur rastreado chama atenção e "parece esconder"
  algo); só se o aprovador pedir (`pedido=True`).
- Outra marca de terceiro: enquadramento > disco rastreado (placar ≥ 0,45, conferido na folha) > desfoque elíptico;
  marca de fundo (fotos, logo no cenário): `desfoque_fixo`.

## Manter vivo
Depois de cada vídeo (o orquestrador chama o agente `video-design-system`):
1. Leia `qa/QA.md` e `DECISOES.md` do vídeo e o que o aprovador pediu na revisão.
2. Registre cada lição nova (data, vídeo, sintoma, causa, solução): da marca no `.estudio-video/ERROS.md`; técnica
   ou geral no `ERROS.md` deste plugin.
3. Mudou cor, fonte, tamanho, posição ou tempo da marca: `projeto.json` do projeto. Mudou o padrão de todos:
   `PADRAO` em `projeto.py` **e** `references/tokens.md` juntos, com uma linha no histórico do tokens.md.
4. Se um elemento novo nasceu no `gerar.py` do vídeo e serve para outros temas: se é forma/ilustração, desenhe no
   Figma e registre na central (`references/central-de-elementos.md`); se é lógica animada, generalize em `componentes.py`.
5. Rode `python3 -I scripts/teste_fumaca.py` (da raiz do projeto) e confirme `lint exit 0` antes de encerrar.
