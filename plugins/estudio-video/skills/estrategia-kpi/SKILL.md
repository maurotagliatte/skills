---
name: estrategia-kpi
description: Mapa de KPIs e ciclo semanal de aprendizado de vídeos curtos - registra por vídeo a motivação e o padrão de gancho com skip rate, retenção em 3 s, swipe, % assistido, salvamentos e compartilhamentos por alcance, comentários com palavra-chave, cliques e conversões, compara por motivação e gancho e decide escalar o vencedor, dar segunda chance ao promissor e introduzir uma motivação nova, alimentando o storytelling. Use sempre que chegarem números do Instagram Insights, Shorts, TikTok ou do site sobre Reels publicados, ou quando perguntarem qual vídeo funcionou, o que gravar ou cortar em seguida, mesmo sem citar "KPI".
---

# Estratégia e KPIs

Por que existe: "o que trava não é falta de polimento, é não saber o que medir" (Jared/Blair) e "escale os
vencedores, dê segunda chance aos promissores, introduza motivações novas" (Chase). Análises em
`storytelling/references/analises/`.

Arquivos: `<videos>/kpis/videos.csv` (registro), `<videos>/kpis/CICLO.md` (decisão da semana, lida pelo storytelling).
Script: `scripts/kpis.py` (stdlib). Mapa dos campos: `references/kpis.md`.

## Ao publicar um Reel
`python3 -I scripts/kpis.py novo <videos>/kpis/videos.csv id=reel-<slug> data=AAAA-MM-DD motivacao=<estudo|fomo|fuga-do-medo|curiosidade|identificacao> gancho=<padrão de storytelling/references/padroes.md> duracao=43 formato=<layout>`
Motivação e gancho vêm do cabeçalho do `roteiro/ROTEIRO.md`. Acrescente
`classificacao=<videos>/reel-<slug>/classificacao.json`: grava funil, tipos, objetivo e o **KPI principal** (o do
objetivo: compartilhar → `compart_por_mil`, comentar → `coment_chave_por_mil`, salvar → `salvos_por_mil`, curtir →
`curtidas_por_mil`, seguir → `seguidores_por_mil`, converter → `conversoes_por_mil`).

## Ao receber números (D+1, D+7)
`python3 -I scripts/kpis.py medir <videos>/kpis/videos.csv id=... janela=7d alcance=... ret3s=... skip=... fim_pct=... salvos=... compart=... coment_chave=... cliques=... conversoes=...`
Só números reais (Insights, Shorts, TikTok, site). Campo sem dado fica vazio; nunca estime. Se o aprovador mandar
print, transcreva os números e guarde o print em `<videos>/kpis/prints/`.

## Ciclo semanal
1. `python3 -I scripts/kpis.py ciclo <videos>/kpis/videos.csv --desde <7-14 dias atrás>`.
2. Leia o ranking por objetivo (cada vídeo julgado pelo KPI principal do seu objetivo: um vídeo de topo feito para
   compartilhar não perde por ter poucas conversões) e a tabela por motivação, padrão de gancho e funil. Escreva `<videos>/kpis/CICLO.md`:
   - **Escalar:** o vencedor vira novo corte do mesmo ângulo (outro bruto, mesma motivação e padrão).
   - **Segunda chance:** o promissor (meio bom, gancho fraco: retenção em 3 s baixa e % assistido ok) ganha
     gancho novo com a mesma motivação.
   - **Motivação nova:** uma por ciclo, das que ainda não têm vídeo.
   - Hipóteses que o próximo vídeo testa (uma variável por vez: gancho OU motivação OU formato).
3. Com menos de 3 vídeos por grupo, escreva "hipótese", não "conclusão".
4. O orquestrador passa o `CICLO.md` ao `video-storytelling` no próximo vídeo.

## Leitura dos números
- Gancho: retenção em 3 s / skip rate (IG e Shorts), swipe (Shorts), retenção (TikTok).
- Ritmo: tempo médio e % que chega ao fim.
- Valor: salvamentos e compartilhamentos por mil de alcance (o forte do conteúdo de estudo).
- CTA: comentários com a palavra-chave.
- Conversão: visitas ao perfil, cliques no link, conversões (site).
