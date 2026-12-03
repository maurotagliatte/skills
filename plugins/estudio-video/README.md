# estudio-video

Plugin do Claude Code para produzir vídeos curtos verticais (Reels, Shorts, TikTok) de **qualquer marca**, com um
agente por etapa e humanos só nas decisões. É o framework que nasceu nos Reels da Intervenha (v1.2.0,
`intervenha-video`), com tudo o que era da Intervenha tirado do código e posto num arquivo de configuração por projeto.

Motor: **HyperFrames** (HTML + GSAP → MP4), com a biblioteca Python `estudio_ds` gerando o `index.html`.
Figma: central de elementos e revisão visual (pranchas de gancho).

## Como funciona

```
plugin (genérico, este repositório)          projeto do cliente (o repositório dele)
  agents/       7 agentes                      .estudio-video/
  commands/     /estudio-video:novo-video        projeto.json   paleta, fontes, CTA, pessoas, som, Figma...
  skills/       7 skills + lib estudio_ds        regras.md      voz, legenda, ética do nicho, decisões
  modelo-projeto/  ponto de partida              ERROS.md       lições da marca
  exemplos/intervenha/  configuração real        fontes/        .ttf
                                                 elementos/     central de elementos (SVG + manifesto + séries)
                                               videos/reel-<slug>/   cada vídeo (material, roteiro, build, renders, qa)
```

A lib acha o `.estudio-video/projeto.json` subindo a partir da pasta atual (rode da raiz do projeto) ou pela variável
`ESTUDIO_VIDEO=<caminho>/.estudio-video`. O `projeto.json` só precisa dos campos que mudam; o resto vem do padrão
neutro em `skills/design-system/scripts/estudio_ds/projeto.py`.

O código só conhece **papéis**: cores `fundo`, `texto`, `destaque`, `realce`, `acento`... (CSS `var(--destaque)`),
fontes `"Titulo"` e `"Texto"`, `pessoas.aprovador`, `pessoas.revisor`, `pessoas.apresentador`.

## Fluxo

curador → classificação (funil · tipo · objetivo · evento) → storytelling (3 ganchos no Figma) → **o aprovador escolhe
o gancho** → 2 avaliações → roteiro + EDL → editor ∥ som → QA (volta se a nota for menor que 90) → **o aprovador
aprova o corte** → **revisão de conteúdo do revisor** (se houver) → design system guarda as lições → KPI depois de
publicar. Pergunta sem resposta não trava: segue o padrão e fica em `DECISOES.md`.

| Agente | Papel |
|---|---|
| `video-curador` | inventário por data, ffprobe, transcrição local, folhas, rostos, riscos e classes → `material/` |
| `video-storytelling` | classificação (etapa 1b), referências, cortes por motivação, 3 ganchos no Figma com matriz, roteiro em cadeia + EDL |
| `video-design-system` | dono da lib `estudio_ds`, dos tokens, da central de elementos e do `ERROS.md` (projeto ou plugin) |
| `video-editor` | projeto HyperFrames a partir da EDL; lint → check → snapshot; draft |
| `video-som` | SFX e música da biblioteca do projeto, sync no ataque, mix a -14 LUFS |
| `video-qa` | nota 0-100, re-transcrição, cadeia de perguntas, 5 pontos fracos, lista para o editor |
| `video-estrategia-kpi` | KPIs por motivação e gancho, ciclo semanal que alimenta o storytelling |

Skills: `producao-de-video` (orquestração), `ingestao`, `classificacao`, `storytelling`, `design-system`,
`qa-de-video`, `estrategia-kpi`.

## Instalar

### No Mac (Claude Code no Terminal ou no app)
```
/plugin marketplace add maurotagliatte/skills
/plugin install estudio-video@mauro-skills
```
(Com o repositório clonado: `/plugin marketplace add ~/code/skills`.) Precisa de `python3`, `ffmpeg`, `uv` (para
faster-whisper e OpenCV) e do app HyperFrames Studio (a CLI embutida é usada sozinha).

### Na nuvem (Claude Code na web)
Ponha no repositório do projeto um `.claude/settings.json` com o marketplace e o plugin ligados, e versione o
`.estudio-video/`. Passo a passo e o que muda sem o Mac: `skills/producao-de-video/references/nuvem.md`.

## Começar um projeto novo
1. Copie `modelo-projeto/` para `<raiz do repositório>/.estudio-video/` e preencha `projeto.json` e `regras.md`
   (exemplo completo: `exemplos/intervenha/`).
2. Ponha as fontes em `.estudio-video/fontes/` e, se tiver, a central de elementos em `.estudio-video/elementos/`.
3. Da raiz do projeto, confira: `python3 -I <plugin>/skills/design-system/scripts/teste_fumaca.py` (termina com
   `lint exit 0`; sem a CLI do HyperFrames, o lint é pulado).
4. `/estudio-video:novo-video "<pasta de brutos>" [slug] [motivação]`.

## Ensinar o agente de outro projeto
O agente aprende pelo plugin (agentes + skills + lib) e pela pasta `.estudio-video/` do projeto. Para um cliente
novo: instale o plugin, crie a pasta a partir do `modelo-projeto/`, escreva no `regras.md` o que a marca já decidiu
e peça o primeiro vídeo. As lições gerais que surgirem voltam para este repositório (PR no `skills`); as da marca
ficam no `ERROS.md` do projeto.

## Teste
`python3 -I skills/design-system/scripts/teste_fumaca.py [pasta]`: monta um projeto HyperFrames com dados falsos,
confere CTA x classificação, elementos, séries e re-ganchos, e roda o lint. Rode da raiz de um projeto para testar a
configuração dele, ou de qualquer outra pasta para testar o padrão neutro.

## Histórico
- 2.0.0 (03/12/2026): plugin genérico `estudio-video`; marca em `.estudio-video/`; `intervenha_ds` → `estudio_ds`;
  cores e fontes por papel; KPI de conversão `conversoes` (aceita a coluna antiga `candidaturas`); smoke test roda
  fora do Mac; exemplo da Intervenha em `exemplos/intervenha/`.
- 1.2.0 (26/11/2026): `intervenha-video`, só no Mac do Mauro (7 agentes, 7 skills, lib `intervenha_ds`).
