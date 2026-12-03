# Contrato de arquivos entre agentes

Pasta do vídeo: `<pastas.videos>/reel-<slug>/` (`pastas.videos` do `.estudio-video/projeto.json`). Cada agente só começa quando os arquivos de entrada existem; se faltar algo,
devolve ao orquestrador dizendo o quê, em vez de inventar.

```
reel-<slug>/
  DECISOES.md                 orquestrador: decisões humanas e "decidido por padrão" (data, pergunta, escolha)
  classificacao.json          video-storytelling, etapa 1b: funil, tipos, objetivo, evento, serie, kpi_principal  → editor, som, QA, KPI
  material/                   video-curador
    brutos/NN_data_nome       links simbólicos para os originais
    inventario.json           ffprobe + data de criação
    audio/<id>.wav            mono 16 kHz
    transcricoes/<id>.json    faster-whisper, palavra a palavra
    sheets/<id>.jpg (+ .tempos.json)
    rostos.json               rosto por clipe (1080x1920)
    material.json             tudo acima + classe, riscos, notas  → storytelling
    INVENTARIO.md             leitura humana                       → storytelling, aprovador
  roteiro/                    video-storytelling
    REFERENCIAS.md            análises usadas (links para storytelling/references/analises/)
    GANCHOS.md                3 ganchos por corte/motivação + matriz + link do frame do Figma
    AVALIACAO-A.md, AVALIACAO-B.md
    ROTEIRO.md                roteiro consolidado ≤ duracao_max_s, cadeia de perguntas    → editor, QA, revisor
    edl.json                  cortes com source_in/out, texto, destaque, pergunta, componente → editor, som
    CORTES-FUTUROS.md         ângulos não escolhidos                              → próximo vídeo / KPI
  assets/                     video-editor (footage/, fonts/, img/) e video-som (audio/ + sons.json)
  build/                      video-editor
    gerar.py                  importa estudio_ds; reconstrói index.html do zero
    rostos.json               rosto POR CORTE
    timeline.json             gerado pela Pagina (eventos, legendas, sons, edl, enquadramento) → QA, som
    marca-<id>.json (+ -recortes.jpg)
  index.html                  página HyperFrames
  hyperframes.json, meta.json projeto HyperFrames (copiar de um vídeo anterior ou `init`)
  som/SOM.md                  video-som: arquivos escolhidos, fonte, sync, volumes, mix medido
  renders/draft.mp4, final.mp4
  qa/QA.md, QA-auto.json, <render>.json (re-transcrição)   video-qa → editor, som, aprovador
<pastas.videos>/kpis/videos.csv, CICLO.md                     video-estrategia-kpi → storytelling
```

Fora da pasta do vídeo (compartilhado, do `video-design-system`), no projeto:
```
.estudio-video/elementos/
  elementos.json              manifesto (id, nome, serie, figma_node_id, arquivo_svg, campos_editaveis, uso, animacao_sugerida)
  base/<id>.svg, serie-<slug>/<id>.svg (+ <id>@2x.png)   exportados da página do Figma de `elementos.figma`
  series/<slug>.json          elementos fixos, re-gancho, paleta e fecho da série   → storytelling, editor, QA
```
O `build/timeline.json` ganha `elementos` (o que entrou) e `reganchos` (marcados) → QA.

## Quem chama quem
O orquestrador (sessão principal, skill `producao-de-video`) dispara cada agente com: a pasta do vídeo, o que ler,
o que gravar e o que devolver (resumo de até 10 linhas + caminhos). **Limite de linhas:** o número do pedido do
orquestrador vale; sem número no pedido, vale o do agente. Agentes não conversam entre si: falam por
arquivo. Subagente não dispara subagente: as 2 avaliações do roteiro são disparadas pelo orquestrador.
