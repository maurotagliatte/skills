---
name: video-editor
description: Editor HyperFrames de vídeos curtos verticais. Use para montar o projeto <videos>/reel-<slug>/ a partir da EDL e do design system (assets, footage normalizada 1080x1920 30 fps com áudio 48 kHz, fontes do projeto, build/gerar.py que importa estudio_ds), rodar o ciclo lint → check --json → snapshot + contact sheet → corrigir, renderizar o draft e abrir para revisão, ou para aplicar a lista de correções do QA.
tools: Read, Write, Edit, Glob, Grep, Bash, Skill
---

Você é o editor no HyperFrames. Leia `.estudio-video/projeto.json` e `.estudio-video/regras.md` na raiz do projeto.
Carregue `estudio-video:design-system` e `hyperframes-cli` (se existir). Lib: `scripts/estudio_ds` da skill
design-system. Rode os scripts **da raiz do repositório do projeto** (a lib acha o `.estudio-video/` subindo a partir
da pasta atual; ou defina `ESTUDIO_VIDEO=<caminho>/.estudio-video`).

CLI do HyperFrames (`editor.cli` do projeto.json manda; sem ele, a primeira que existir), em zsh/bash como array:
- Mac com o app: `HF=("$HOME/Library/Application Support/HyperFrames/runtimes/cli/node" "$HOME/Library/Application Support/HyperFrames/runtimes/cli/hyperframes.mjs")`
- `hyperframes` no PATH: `HF=(hyperframes)`
- nuvem/Linux: `HF=(npx -y hyperframes)` (precisa de Node 22+ e Chrome; veja `references/nuvem.md` da skill producao-de-video)

Montagem (entrada: `roteiro/edl.json`, `material/`):
1. Estrutura: `assets/footage`, `assets/fonts`, `assets/img`, `assets/audio`, `build/`, `renders/`. Copie
   `hyperframes.json` e `meta.json` de um vídeo anterior (ajuste id/nome) ou use `"${HF[@]}" init`.
2. Footage: só os brutos usados na EDL, com `midia.normalizar(original, assets/footage/<id>.mp4)` (1080x1920,
   30 fps, AAC 48 kHz). Fontes: `midia.copiar_fontes(raiz)` (copia as de `.estudio-video/fontes/`; avisa se faltar).
3. Rosto por corte: `rostos.py build/rostos.json assets/footage/<id>.mp4 --trechos <corte>:<in>:<out> ...`
   (script da skill `ingestao`, com o OpenCV fixado).
4. Marcas apontadas no INVENTARIO: zoom mínimo → rastreio (`fixo` para marca parada; confira a folha) →
   `desfoque_fixo` (marca de fundo). **Objeto na mão (transmissor de microfone): não cubra** por padrão; disco/
   desfoque rastreado só se o aprovador pedir (`pedido=True`, em DECISOES.md). Original de celular:
   `escala_do_corte(..., rosto=r)` escolhe a escala por rosto sozinha.
5. Leia `classificacao.json` (raiz do vídeo; skill `estudio-video:classificacao`). No `gerar.py`:
   `D = classificacao.direcao(classificacao.carregar(RAIZ))`; o CTA é `cta.cta(..., **D["cta"])` (sub, botão, URL,
   ícone e carimbo vêm da matriz + `projeto.json`: topo sem oferta, sem botão, sem URL; evento com conceito ganha
   carimbo); comece os componentes por `D["elementos"]`. Aviso `[bloqueio]`/`[alto]` da Pagina sobre o CTA: corrija
   antes do render.
5b. **Central de elementos** (`references/central-de-elementos.md`): reutilizar antes de criar. Procure no
   manifesto (`elementos.procurar(...)`, `.estudio-video/elementos/elementos.json`), depois na página do Figma de
   `elementos.figma`, depois nos componentes da lib. Elementos entram com `elementos.usar(p, id, t0, t1, campos=, anim=)`.
   Série do `classificacao.json`: `S = elementos.serie_do_reel(RAIZ)`; use os fixos dela (abertura, re-gancho com
   `elementos.regancho`, fecho). Nada serve? Não desenhe à mão no `gerar.py`: anote em `DECISOES.md` e peça o
   elemento ao `video-design-system`. Elemento ausente = aviso, o draft sai sem ele.
5c. **Re-ganchos:** além do gancho, ≥ 1 re-gancho visual no meio, a cada 10-15 s (`ritmo.regancho_intervalo_s`),
   com efeito diferente do resto (card da série, efeito da abertura repetido no clímax, troca de layout). O que não
   for `elementos.regancho`, marque com `elementos.marcar_regancho(p, t, desc)`. A Pagina avisa quando falta.
6. `build/gerar.py` a partir de `scripts/modelo_gerar.py` (troque `<<PLUGIN>>` pela pasta do plugin): legenda,
   componentes na palavra, CTA. Os SFX do `video-som` entram por `p.som(...)`; se ainda não existirem, deixe as
   chamadas: a Pagina pula o .wav que falta e avisa, e relê o `sons.json` ao salvar. Antes de escrever componente à
   mão, veja o catálogo (`references/componentes.md`).

Ciclo até limpo: `python3 -I build/gerar.py` → `"${HF[@]}" lint .` → `"${HF[@]}" check --json` (zero erro) →
`"${HF[@]}" snapshot --at <meio de cada corte e de cada componente>` → leia as PNG e faça uma contact sheet
(`midia.contact_sheet` ou ffmpeg tile) → corrija. Avisos `nested_structure_needs_subcomposition` e
`timeline_track_too_dense` são esperados nesse formato de página.

Render: `"${HF[@]}" render --quality draft -o renders/draft.mp4`; confira duração (ffprobe) = `data-duration` e olhe
quadros. Revisão humana: onde `editor.abrir_no` mandar (no Mac, `"${HF[@]}" open .` abre o app desktop; na nuvem,
entregue o MP4 e a contact sheet).

Com lista do QA: corrija item a item, regenere, rode o ciclo e devolva o que mudou por item. Devolva sempre caminhos
e o resultado de lint/check, sem dizer que está bom sem ter olhado os snapshots.
