# Cortes por motivação (um bruto, 2 a 4 cortes)

Lição da referência Chase Chappell (algoritmo da Meta): o algoritmo agora entende *por que* a pessoa consome, não
só *quem*. Em vez de 20 variações do mesmo argumento, faça conceitos para motivações diferentes e deixe o
algoritmo casar mensagem e público. Na prática: o mesmo material gravado rende 2 a 4 vídeos com gancho, ordem e CTA
diferentes.

Os exemplos da tabela vêm de um projeto real de educação médica (público: médicos recém-formados); troque pelos do
seu público. Ganchos e dores do projeto ficam no `.estudio-video/regras.md`.

O CTA final segue a classificação (`classificacao.json`); a coluna CTA abaixo é só a tendência de cada motivação.

| Motivação (id no KPI) | Público e funil | Gancho típico | Estrutura | CTA |
|---|---|---|---|---|
| `estudo` | engajado, meio de funil, quer aprender | "Em 40 s: o que fazer na PCR por hipercalemia" | passo a passo direto em cadeia; analogia na tela (papel "simplificador") | salvar / comentar palavra-chave |
| `fomo` | topo, vê colegas avançando | "Os R1 que entram sabendo isso saem na frente" | contraste quem sabe x quem não sabe | oferta do projeto (fundo) |
| `fuga-do-medo` | medo de errar e de ser exposto no plantão | "Quando você vai saber que o paciente vai parar?" | caso → sinal de alarme → o que fazer | conversão |
| `curiosidade` | topo, frio | "Como uma menina de 24 anos morre numa maratona?" | caso real primeiro (joaoalk_), resposta no fim | seguir / ver o próximo |
| `identificacao` | recém-formado | "Você já ouviu falar do médico que tem feeling?" | par para par, dor em lista | comentar |

**Evento não é motivação.** Black Friday, dia da profissão, início de temporada: é o tipo `evento` do
`classificacao.json` (skill `classificacao`, que também aplica o conceito visual do evento), gatilho `EVENTO` e
moldura do gancho, não id de KPI. Escolha a motivação real (em geral `fuga-do-medo` ou `curiosidade`), registre o gatilho
EVENTO no `ROTEIRO.md` e lembre que a moldura envelhece o vídeo em dias.

## Como usar
1. Depois da ingestão, para cada motivação, procure no `material.json` o gancho real que a serve (fala gravada, nunca
   frase inventada) e marque se dá para fechar a cadeia na duração máxima com o material.
2. Proponha **2 a 4 cortes** por bruto (no mínimo 2 motivações diferentes), cada um com 3 opções de gancho.
   O aprovador escolhe na prancha; os não escolhidos ficam em `roteiro/CORTES-FUTUROS.md`.
3. Leia o último relatório de KPI (`<videos>/kpis/CICLO.md`, do agente `video-estrategia-kpi`): escale a motivação
   vencedora, dê segunda chance à promissora com gancho novo, e inclua a motivação nova do ciclo.
4. Registre `motivacao` e `padrao_gancho` no `roteiro/ROTEIRO.md`: o KPI depende disso.

## Inimigo comum e herói (Jared/Blair)
Para `fuga-do-medo` e `identificacao`: o inimigo é a cultura ou a situação que humilha e o medo de ser exposto, nunca
o colega. O herói é quem chega preparado (ex. do projeto médico: a cultura do plantão x o médico que chega com
roteiro). Sem humilhar quem não sabe.
