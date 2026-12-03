# Prancha de ganchos no Figma (ponto de decisão 1)

Preferência do aprovador: proposta visual no Figma, numa página de propostas (nunca nas páginas "atuais"), com notas
no próprio canvas e um resumo curto no chat com o link do frame. Funcionou: ele escolheu o gancho em minutos.

## Onde
Arquivo `figma.pranchas` do `projeto.json` (em geral o brand guide, com variáveis da paleta e estilos de texto). Liste
as páginas primeiro. **Crie a página se não existir**, com o
nome padrão `05 · Propostas · Reel <slug>` (uma por vídeo), nunca nas páginas "atuais". Carregue a skill
`figma:figma-use` antes de qualquer `use_figma`; suba os stills com `upload_assets`. A prancha é peça de decisão,
não tela de app: use as variáveis e estilos de texto locais; busca de Code Connect/biblioteca não se aplica.
`createAutoLayout` nasce com fundo branco: zere `fills = []` nos contêineres.

## Layout (um frame por vídeo)
- Título: tema, motivação(ões) e data.
- **3 telas 9:16 (360x640) lado a lado por corte/motivação** (3 ganchos por corte; com 3-4 cortes, pode ser o
  melhor gancho de cada corte, desde que somem ≥ 3 telas), cada uma com:
  - still real do bruto no instante do gancho (`midia.quadro`), com a legenda/palavra grande do gancho por cima,
    na tipografia real (Titulo + Texto), no estilo da legenda NA TELA (2 níveis, sem caixa);
  - abaixo: a fala exata, bruto e tempo (ex.: "R01 0,00-6,14 + R17 2,36-6,68");
  - nota de **gatilho** (curiosidade, dor/medo, identificação…) e de **risco** (conteúdo, imagem, tom).
- **Matriz de decisão** (papel "arquiteto de decisões") ao lado das 3 telas:

| Critério | Gancho 1 | Gancho 2 | Gancho 3 |
|---|---|---|---|
| Prioridade (serve a motivação do ciclo de KPI?) | | | |
| Risco (conteúdo, imagem, regras do nicho, tom) | | | |
| Custo de oportunidade (que outro corte deixa de existir) | | | |
| Longo prazo (vira série? alimenta o próximo vídeo?) | | | |
| Força do gancho em 3 s (sem som) | | | |
| **Recomendação** | ★ | | |

  Notas de 1 a 3 por célula e uma linha de porquê. Marque a recomendada com ★ e diga por que em uma frase.
- Uma nota amarela "Decisão do aprovador: escreva 1, 2 ou 3 (ou comente)".

## No chat
Até 4 linhas: o link do frame, a recomendação e o padrão que será seguido se não houver resposta
("sem resposta, sigo com o gancho 2, marcado como decidido por padrão").
