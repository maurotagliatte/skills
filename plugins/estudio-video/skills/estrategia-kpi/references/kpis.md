# Mapa de KPIs (registro por vídeo publicado)

Fonte: `videos/_refs-plugin/REFERENCIAS-MAURO.md`, seção 5. Pode migrar para um objeto no Twenty; os campos são os
mesmos (`kpis.py` usa `<videos>/kpis/videos.csv`).

| Campo no CSV | O que é | Fonte | Mede |
|---|---|---|---|
| `id`, `data`, `motivacao`, `gancho`, `duracao`, `formato`, `plataforma` | identificação do vídeo | plugin (ROTEIRO.md) | — |
| `funil`, `tipos`, `objetivo`, `kpi_principal` | classificação do vídeo | `classificacao.json` (`classificacao=` no `novo`) | qual KPI julga o vídeo |
| `janela` | período da medição (1d, 7d, 28d) | quem registra | — |
| `alcance`, `views` | contas alcançadas, reproduções | Insights | base das taxas |
| `ret3s` | retenção em 3 s (0-1) | Insights / TikTok | gancho |
| `skip` | skip rate (0-1; ret3s = 1 - skip quando só houver este) | Insights (IG), Shorts | gancho |
| `swipe` | swipe rate (0-1) | Shorts | gancho |
| `assistido_pct` | tempo médio / duração | Insights | ritmo |
| `fim_pct` | % que chega ao fim | Insights | ritmo |
| `salvos`, `compart` | salvamentos, compartilhamentos | Insights | valor (por mil de alcance) |
| `curtidas`, `seguidores` | curtidas, seguidores ganhos pelo vídeo | Insights | KPI de curtir / seguir |
| `coment_chave` | comentários com a palavra-chave do CTA | Insights / leitura | CTA |
| `visitas_perfil`, `cliques`, `conversoes` | visitas, cliques no link, conversões no site (inscrição, compra, candidatura) | Insights + site | conversão |
| `notas` | contexto (horário, collab, impulsionado) | quem registra | — |

## Objetivo → KPI principal
| Objetivo | KPI principal |
|---|---|
| compartilhar | compartilhamentos por mil de alcance (`compart_por_mil`) |
| comentar | comentários com a palavra-chave por mil (`coment_chave_por_mil`) |
| salvar | salvamentos por mil (`salvos_por_mil`) |
| curtir | curtidas por mil (`curtidas_por_mil`) |
| seguir | seguidores ganhos por mil (`seguidores_por_mil`) |
| converter | conversões por mil (`conversoes_por_mil`), com cliques no link |

Espelho de `KPI` em `design-system/scripts/estudio_ds/classificacao.py` e de `KPI_POR_OBJETIVO` no `kpis.py`.

## Nota do ciclo (`kpis.py`)
Ranqueia dentro do ciclo: gancho (ret3s) 35%, fim 20%, valor (salvos + compart por mil, referência 30) 25%,
CTA/conversão (coment-chave + cliques por mil, referência 15) 20%. Métrica ausente sai do cálculo. É régua
relativa para comparar vídeos entre si, não meta absoluta; ajuste as referências quando houver 10+ vídeos.
