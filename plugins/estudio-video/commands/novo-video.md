---
description: Começa um vídeo curto (Reel/Short) a partir de uma pasta de brutos e conduz o fluxo completo (curadoria, storytelling, edição, som, QA) até as decisões humanas, com a marca do projeto em .estudio-video/.
argument-hint: <pasta de brutos> [slug] [motivação]
---

Produza um novo vídeo a partir de: $ARGUMENTS

1. Carregue a skill `producao-de-video` deste plugin e siga-a. Se a raiz do repositório não tiver
   `.estudio-video/projeto.json`, pare e ofereça criar um a partir de `modelo-projeto/` do plugin (veja o README).
2. O primeiro argumento é a pasta de brutos (aceite caminho com espaços, entre aspas ou não). O segundo, opcional, é
   o slug; sem ele, derive um slug curto e sem acento do nome da pasta. O terceiro, opcional, é a motivação.
   Se a pasta não existir, pare e diga qual caminho tentou.
3. Crie `<pastas.videos>/reel-<slug>/` com `DECISOES.md`. Se a pasta já existir, retome de onde parou, olhando quais
   arquivos do contrato (`references/handoffs.md`) já existem.
4. Abra como parceiro de reflexão: no máximo 3 perguntas, cada uma com o padrão recomendado. Não espere a resposta
   para disparar o `video-curador` e o `video-estrategia-kpi` (leitura do ciclo), que não dependem dela.
5. Depois do curador, rode a etapa 1b (classificação: `classificacao.json`, com `serie` se o vídeo for de uma série)
   antes dos ganchos. Elementos visuais vêm da central (`design-system/references/central-de-elementos.md`):
   reutilizar antes de criar. Siga as etapas até o ponto de decisão 1 (gancho no Figma). Entregue um resumo de até
   5 linhas com o link do frame e o padrão que será seguido se não houver resposta.
