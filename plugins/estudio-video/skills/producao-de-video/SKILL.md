---
name: producao-de-video
description: Workflow ponta a ponta de produção de vídeos curtos verticais (Reels, TikTok, Shorts) para qualquer marca - da pasta de brutos ao render final, com um agente por etapa (curador, storytelling, design system, editor, som, QA, estratégia/KPI), arquivos de entrada e saída de cada um, paralelismo e só três decisões humanas (gancho no Figma, corte aprovado, revisão de conteúdo). A marca vem de .estudio-video/ na raiz do projeto. Use sempre que alguém quiser fazer, refazer, retomar ou planejar um Reel, TikTok ou Short a partir de vídeos gravados, ou perguntar "em que pé está o vídeo X", mesmo que não cite o plugin.
---

# Produção de vídeo · orquestração

Você coordena; os agentes executam. Cada agente lê e grava **arquivos** na pasta do vídeo; o seguinte lê os
arquivos, nunca o chat. Contrato completo de arquivos: `references/handoffs.md`.

## −1. O projeto (marca do cliente)
Tudo que é de um cliente fica em `.estudio-video/` na raiz do repositório dele, nunca no plugin:

| Arquivo | O que tem |
|---|---|
| `projeto.json` | nome, público, pessoas (aprovador, revisor, apresentador), pasta dos vídeos, paleta por papel, fontes, CTA padrão, ajustes da classificação, biblioteca de som, Figma da central de elementos e das pranchas, CLI do editor. Só o que muda: o resto vem do padrão (`design-system/scripts/estudio_ds/projeto.py`) |
| `regras.md` | voz, estilo de legenda, ética do nicho, o que o aprovador já decidiu (texto livre que os agentes leem) |
| `ERROS.md` | lições da marca, vídeo a vídeo |
| `fontes/`, `elementos/` | as `.ttf` das fontes e a central de elementos (SVGs + `elementos.json` + `series/`) |

Leia `projeto.json` e `regras.md` antes de qualquer coisa. Não existe? Pare e ofereça criar a partir de
`modelo-projeto/` do plugin (ou de `exemplos/<cliente>/`); com o aprovador ausente, crie com o padrão e registre.
Nomes que aparecem abaixo: **aprovador** = `pessoas.aprovador`, **revisor** = `pessoas.revisor` (etapa de revisão de
conteúdo, ex.: clínica ou jurídica; sem revisor, a decisão 3 não existe), **apresentador** = quem grava.

## 0. Abertura: parceiro de reflexão
Antes de disparar nada, identifique o problema real do vídeo (o que ele precisa provocar em quem assiste) e
faça **no máximo 3 perguntas**, cada uma com o padrão recomendado entre parênteses. Exemplo:
1. Motivação principal? (padrão: a sugerida pelo `<videos>/kpis/CICLO.md`; sem ciclo, "fuga do medo")
2. Objetivo do vídeo? (padrão: a classificação que o storytelling propõe na etapa 1b; o CTA sai dela, ex.: topo +
   compartilhar = "Encaminhe para quem precisa ver isso.", sem oferta; fundo + converter = o CTA do projeto.json)
3. Algo que não pode aparecer? (padrão: o que o curador marcar como risco)
**Pergunta sem resposta não trava o fluxo:** siga o padrão e registre em `DECISOES.md` como "decidido por padrão"
(data, pergunta, escolha, quem pode mudar).

## Pasta do vídeo
`<pastas.videos>/reel-<slug>/` (slug curto, sem acento; `pastas.videos` é relativo a `.estudio-video/`). Crie com
`DECISOES.md`. Nunca altere as pastas de brutos nem as de outros vídeos.

## Etapas

| # | Agente | Entrada | Saída | Paralelo com |
|---|---|---|---|---|
| 1 | `video-curador` | pasta de brutos | `material/INVENTARIO.md` (com classificação provável), `material/material.json` (+ transcrições, áudio, folhas, rostos) | KPI (8) |
| 1b | `video-storytelling` (fase classificação; skill `classificacao`) | `material/`, pedido do aprovador, `kpis/CICLO.md` | `classificacao.json` na raiz (funil · tipo · objetivo · evento → CTA, formato, elementos, som, KPI) | — |
| 2 | `video-storytelling` | `material/`, `classificacao.json`, `kpis/CICLO.md` | `roteiro/GANCHOS.md` + prancha no Figma | — |
| ⏸ | **Decisão 1: o aprovador escolhe o gancho no Figma** | prancha com matriz | escolha em `DECISOES.md` | o editor já normaliza footage e prepara fontes; o som já escolhe música |
| 2b | 2 avaliações independentes | gancho escolhido + material | `roteiro/AVALIACAO-A.md`, `AVALIACAO-B.md` | uma com a outra (dispare as duas juntas) |
| 2c | `video-storytelling` | as 2 avaliações | `roteiro/ROTEIRO.md`, `roteiro/edl.json` | — |
| 3 | `video-editor` | EDL + `classificacao.json` + design system | `index.html`, `build/gerar.py`, `assets/`, `renders/draft.mp4` | `video-som` |
| 4 | `video-som` | EDL, `classificacao.json`, timeline | `assets/audio/` + `sons.json`, `som/SOM.md`; depois `renders/final.mp4` masterizado | `video-editor` |
| 5 | `video-qa` | render + projeto + `classificacao.json` | `qa/QA.md`, `qa/QA-auto.json` (CTA x objetivo; venda no topo = bloqueio) | — |
| ↺ | nota < 90 | lista do QA | volta a 3/4 (máx. 3 voltas) | — |
| ⏸ | **Decisão 2: o aprovador aprova o corte** | `editor.abrir_no` (no Mac, `hyperframes open .` no app desktop; na nuvem, o MP4 + contact sheet) | ok ou ajustes | — |
| ⏸ | **Decisão 3: revisão de conteúdo do revisor** (se houver) | render + lista "Para o revisor validar" | ok de conteúdo | — |
| 6 | `video-design-system` | QA, DECISOES, pedidos da revisão | `ERROS.md` (projeto ou plugin), `projeto.json`, elementos novos na central (Figma → SVG → manifesto), séries, componentes de lógica | — |
| 7 | `video-estrategia-kpi` | publicação e números | `<videos>/kpis/videos.csv`, `CICLO.md` | contínuo |

Como disparar as 2 avaliações (2b): dois subagentes `general-purpose` na mesma mensagem, cada um com o brief da
lente (A persuasão: copy e psicologia de marketing; B retenção: vídeo e distribuição social; ambos com a skill de voz
do projeto, se o `regras.md` indicar uma), o gancho escolhido, o `material.json` e
`storytelling/references/avaliacoes.md`. Um não vê o do outro.

Etapa 1b (classificação): dispare o `video-storytelling` só com a fase classificação, logo que o curador
entregar; ele grava `classificacao.json` e devolve rótulo, KPI principal e CTA. A classificação vale como padrão
se o aprovador não responder (registre em `DECISOES.md`). Tema de evento aplica o conceito visual do evento
(Black Friday = promoção de TV: `carimbo_promo` no CTA; outros em `classificacao.conceitos` do projeto.json).

Vários cortes do mesmo material (motivações diferentes): cada corte vira um vídeo com slug próprio
(`reel-<tema>-<motivacao>`) e corre 2c→5 em paralelo, reaproveitando `material/` por link simbólico, cada um com o
seu `classificacao.json`.

## Central de elementos e séries
O design system é um **framework de onde procurar, criar e salvar elementos** (`design-system/references/central-de-elementos.md`).
Regra de ouro: reutilizar antes de criar. Ordem de busca: manifesto `.estudio-video/elementos/elementos.json`
→ Figma de `elementos.figma` (seções "Base" e "Série · <nome>") → componentes da lib. Elemento novo nasce no Figma
(componente ligado às variáveis, com descrição), vira SVG em `.estudio-video/elementos/<base|serie-...>/<id>.svg` e
entra no manifesto (`<tipo>-<variante>`); o editor usa `elementos.usar`.
- Ao disparar o storytelling na 1b, diga se o vídeo é de uma série (`serie=<slug>`).
- Ao disparar o editor, lembre: elementos da central + fixos da série + re-ganchos a cada 10-15 s.
- Elemento que falta: o editor anota em `DECISOES.md`; dispare o `video-design-system` (ou um agente com Figma) para
  criar e exportar, em paralelo com o draft (o draft sai sem ele, com aviso).

## Ferramentas
- **Motor:** HyperFrames (HTML + GSAP → MP4). CLI: `editor.cli` do projeto.json; sem ele, a do app do Mac
  (`HF=("$HOME/Library/Application Support/HyperFrames/runtimes/cli/node" "$HOME/Library/Application Support/HyperFrames/runtimes/cli/hyperframes.mjs")`),
  depois `hyperframes` no PATH, depois `npx -y hyperframes` (nuvem: `references/nuvem.md`). Comandos:
  `"${HF[@]}" lint .` / `check --json` / `snapshot --at 1.5,4` / `render --quality draft -o renders/draft.mp4` /
  `open .`. Em zsh use array (`"${HF[@]}"`), nunca `$HF` solto. Skill de apoio: `hyperframes-cli`.
- **Figma:** elementos e revisão visual (pranchas, propostas). Carregue `figma:figma-use` antes de `use_figma`.
- **Transcrição:** faster-whisper large-v3-turbo local (`ingestao/scripts/transcrever.py`; MPS no Mac, CPU na nuvem;
  `--forcar` para refazer).
- **Mix:** `python3 -I <design-system>/scripts/masterizar.py renders/draft.mp4 renders/final.mp4`.
- **Download de referência:** `uvx yt-dlp`; carrossel de imagem pelo navegador.
- **Biblioteca de som:** `som.biblioteca` do projeto.json (está acessível?).
- Design system e lib Python: skill `design-system` deste plugin. Rode os scripts da raiz do projeto (a lib acha o
  `.estudio-video/` a partir da pasta atual, ou pela variável `ESTUDIO_VIDEO`).

## Glossário (pedidos que já confundiram)
- "Legenda" = legenda NA TELA (2 níveis, sem caixa); "legenda do post" = texto da rede social.
- "3 opções de gancho" = 3 ganchos por corte (ver skill `storytelling`).
- Data comemorativa (Black Friday) não é motivação: é o tipo `evento` na classificação (e gatilho EVENTO no roteiro).
- "Classificação" = `classificacao.json` (funil · tipo · objetivo · evento); "motivação" = por que a pessoa consome
  (id do KPI). As duas convivem.
- Objeto na mão (transmissor de microfone): fica visível; só se cobre se o aprovador pedir.
- "Série" = conjunto de vídeos com os mesmos elementos fixos, o mesmo re-gancho e o mesmo fecho (`series/<slug>.json`).
- "Re-gancho" = efeito visual diferente no meio do vídeo, a cada 10-15 s, além do gancho inicial.
- Limite de linhas: o que você pedir ao agente vale sobre o padrão dele; diga sempre o número.

## Comunicação com o aprovador
- Proposta visual vai para o Figma (página de propostas, notas no canvas); no chat, resumo curto + link do frame.
- Ao fim de cada etapa com decisão humana: até 5 linhas (o que foi feito, o link, a recomendação, o padrão se ele
  não responder). Não diga que algo funciona sem ter renderizado e olhado.
- Preferências do aprovador (nomes próprios, canal de revisão, formato) ficam no `regras.md` do projeto.

## Pendências que valem para todo vídeo (o QA repete)
Revisão de conteúdo do revisor (se houver); dados obrigatórios do nicho na peça pública (ver `regras.md`); escuta
humana do mix.

## Depois de publicar
Registrar no KPI (`video-estrategia-kpi`) e rodar o `video-design-system` para guardar as lições.
