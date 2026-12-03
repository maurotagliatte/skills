---
name: storytelling
description: Storytelling de vídeos curtos - analisa e mede referências (yt-dlp, ritmo, gancho, legenda, edição) no formato extrator de conhecimento, mantém o banco de padrões de gancho e estrutura, propõe 2 a 4 cortes por motivação (estudo, FOMO, fuga do medo, curiosidade, identificação) com 3 ganchos de tomadas reais numa prancha do Figma com matriz de decisão, roda 2 avaliações independentes (persuasão e retenção) e consolida 1 roteiro em cadeia de perguntas (até 45 s, ou a duração do projeto) com EDL. Use sempre que for escolher gancho, ordenar falas, cortar para 45 s, analisar uma referência de Reel/TikTok/Short ou escrever ROTEIRO.md e edl.json de um vídeo, mesmo que o pedido diga só "qual o melhor começo?" ou "olha esse reel".
---

# Storytelling · do material ao roteiro

Entrada: `material/material.json` e `INVENTARIO.md` (do curador) e, se houver, `<videos>/kpis/CICLO.md`.
Saída em `<videos>/reel-<slug>/roteiro/`: `REFERENCIAS.md`, `GANCHOS.md`, `AVALIACAO-A.md`, `AVALIACAO-B.md`,
`ROTEIRO.md`, `edl.json`, `CORTES-FUTUROS.md`. Leia `.estudio-video/regras.md` e, se ele indicar uma skill de voz do projeto (regras duras de roteiro e CTA),
carregue-a; não duplique o que está nela.

## 0. Classificação (etapa 1b, antes dos ganchos)
Carregue a skill `classificacao`: entenda o objetivo do material e grave `classificacao.json` (funil · 1-2 tipos ·
1 objetivo · evento) com `classificacao/scripts/classificar.py novo`. Tudo depois obedece a ela: o CTA do roteiro
sai de `direcao()` (topo: audiência, sem produto nem oferta; meio + salvar: "Salve para usar depois."; fundo:
o CTA do `projeto.json`); tema de evento aplica o conceito visual (Black Friday = carimbo de promoção). Cada
corte que vira vídeo próprio ganha a sua classificação. Registre a classificação no cabeçalho do `ROTEIRO.md`.

## 1. Referências (quando houver referência nova)
- Baixar: `uvx yt-dlp -o "%(id)s.%(ext)s" --write-info-json <url>` numa pasta nova em `<videos>/_refs-*/`.
  Carrossel de imagem dá "No video formats found" (e `gallery-dl` dá 401): abra no navegador embutido e colete os
  `img.src` dos slides.
- Transcrever com `ingestao/scripts/transcrever.py`; medir com
  `python3 -I scripts/medir_ritmo.py VIDEO.mp4 TRANSCRICAO.json --nome rotulo` (cortes/min, eventos, intervalo,
  palavras/min, 1ª palavra, LUFS) e acrescentar a linha em `references/medicoes.md`.
- Folha de frames do gancho e do meio; descrever estrutura do gancho, estilo de legenda e de edição.
- Escrever a análise no formato `references/analises/_formato.md` (valor principal, hipóteses implícitas,
  aplicação, contraintuitivo, edição) e atualizar `references/padroes.md` se surgiu padrão novo.

## 2. Cortes por motivação
Leia `references/motivacoes.md`. Para o material, proponha 2 a 4 cortes com motivações diferentes (o bruto rende
mais de um vídeo). Siga o ciclo de KPI se existir: escalar a vencedora, segunda chance à promissora, uma nova.

## 3. Ganchos e prancha (decisão humana 1)
- Padrão: **3 ganchos por corte** com **falas reais** (pode emendar tomadas, como R01 + R17), cada um com padrão de
  `references/padroes.md`, gatilho e risco; na prancha, uma linha de 3 telas por corte. Quando o orquestrador
  pede "3 opções", são essas 3 por corte. Com 3-4 cortes, pode mostrar só o melhor gancho de cada corte, desde que a
  prancha tenha ≥ 3 telas; diga isso no frame e em `DECISOES.md` (escolher o gancho escolhe também o corte).
- Data comemorativa (Black Friday, dia da profissão) não é motivação: é gatilho EVENTO e moldura (`references/motivacoes.md`).
- Monte a prancha no Figma com stills reais e a **matriz de decisão** (`references/prancha-figma.md`).
- Resumo curto no chat (link + recomendação + padrão se não houver resposta). Sem resposta: siga a recomendada e
  registre "decidido por padrão" em `DECISOES.md` (na raiz do vídeo, `<videos>/reel-<slug>/DECISOES.md`, não em `roteiro/`).

## 4. Roteiro em cadeia de perguntas
Estrutura padrão em `references/estrutura-cadeia.md`: cada linha responde a anterior e abre a próxima pergunta.
Linha que não abre pergunta é candidata a corte. Para conteúdo de estudo, uma analogia na tela (simplificador);
para o ângulo "erro comum do iniciante", o que o experiente faz diferente.

## 5. Duas avaliações independentes e consolidação
`references/avaliacoes.md`: lente A (persuasão: copy e psicologia de marketing) e lente B
(retenção: vídeo e distribuição social), em paralelo, cada uma com 5 pontos fracos. Consolide 1
roteiro ≤ `formato.duracao_max_s` com EDL (bruto, in/out, texto, destaque visual, pergunta, componente).
Gere `edl.json` com `estudio_ds.edl.montar_edl` (design-system) e confira `edl.resumo()`.
CTA sem fala gravada (a fala padrão não existe nas tomadas): vira cartão de 3-4 s na EDL (`tipo: "cartao"`) e entra
em "Para o revisor validar" como pedido de regravação, se quiserem CTA falado. Não trava o roteiro.
"Legenda" = a legenda NA TELA (2 níveis, `design-system/references/legenda.md`); a do post é
"legenda do post" (skill de voz do projeto).
Versões de forma do mesmo roteiro (impacto direto, rádio P&B, manchete com capítulos): `references/tecnicas-edicao.md`.
**Re-ganchos:** além do gancho inicial, pelo menos 1 re-gancho visual no meio, a cada
10-15 s, com efeito diferente do resto: o card de re-gancho da série (ex.: "Semana de Black Friday · por que você
não deve economizar?"), a repetição do efeito de abertura no clímax (rádio P&B na frase mais forte) ou troca de
layout. Marque cada um na EDL (`regancho: "<efeito>"`) e no ROTEIRO; caia numa pausa entre falas ou num corte.
**Série:** vídeo de série grava `serie=<slug>` no `classificacao.json`; o texto do re-gancho e os elementos fixos
vêm de `.estudio-video/elementos/series/<slug>.json` (`design-system/references/central-de-elementos.md`).

## 6. Ética
`references/etica.md` e as regras do nicho no `.estudio-video/regras.md` antes de fechar: sem nome de pessoa real
falecida, sem tomada com erro de conteúdo, tom do público, sem número que quem gravou não disse. Itens de dúvida vão
para "Para o revisor validar" no `ROTEIRO.md`.

## ROTEIRO.md (formato)
Cabeçalho: tema, classificação (rótulo do `classificacao.json`), motivação, padrão do gancho, duração, contagem de palavras, de onde veio cada decisão (A, B, aprovador,
padrão). Tabela: `# | Bruto | In-out (s) | Fala | Dur | Responde | Abre a pergunta | Destaque na tela | Componente`.
Depois: CTA, "Fora (e por quê)", "Para o revisor validar".
