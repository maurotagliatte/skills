# Rubrica de QA (0-100)

Aprovação para o aprovador: nota ≥ 90 e nenhum bloqueio.

| # | Critério | Peso | 100% quando | Como medir |
|---|---|---|---|---|
| 1 | Gancho em 0-3 s | 15 | fala no quadro 0 (≤ 3 quadros), texto legível sem som em ≤ 2 s, tensão em 1 frase, algo além da fala comum na tela antes de 3 s | `qa_auto` (gancho) + snapshot em 0,5 / 1,5 / 2,9 s, vendo sem som |
| 2 | Cadeia de perguntas | 10 | toda linha responde a anterior e abre a próxima; o CTA abre a última | leitura linha por linha do ROTEIRO.md x render |
| 3 | Ritmo e re-ganchos | 10 | nunca > 3 s sem mudança estrutural; pausas pós-corte ≤ 0,25 s; 25-35 mudanças/min; além do gancho, ≥ 1 re-gancho visual no meio, a cada 10-15 s, com efeito diferente do resto (card da série, efeito da abertura repetido no clímax, troca de layout) | `qa_auto` (maior_sem_mudanca, reganchos, maior_sem_regancho), timeline.json + snapshots dos re-ganchos |
| 4 | Fala íntegra | 10 | re-transcrição igual ao roteiro; sem sílaba cortada ou vazada; 1ª sílaba inteira | `qa_auto` com a re-transcrição + escuta dos pontos marcados |
| 5 | Legenda | 10 | legenda em 2 níveis (sem caixa), fora do rosto em todos os cortes, grafia certa | `qa_auto` (legenda) + snapshots |
| 6 | Componentes | 10 | todo bloco técnico ilustrado; elementos da central reutilizados (nada desenhado à mão quando havia um no manifesto); série com os elementos fixos dela; nasce na palavra (±2 quadros); último item ≥ 0,8 s; nada além do que ela disse | timeline.json (eventos x palavras) + snapshots |
| 7 | Marcas e imagem | 10 | nenhuma marca de terceiro visível (exceto o objeto na mão, como o transmissor de microfone, que fica visível por padrão); fundo (fotos, logo no cenário) desfocado; sem pessoa sem autorização nem risco do nicho (`regras.md`) | snapshots ampliados nos cortes de risco do INVENTARIO |
| 8 | CTA | 5 | sobre o quadro desfocado, sem tela de marca, ligado ao gancho, só dados reais; pede a ação do objetivo do `classificacao.json`; evento com o conceito visual aplicado | snapshot do fim + `qa_auto` (cta) |
| 9 | Som | 10 | -14 ±1 LUFS, TP ≤ -1; SFX presos a evento; nada "dramático"; música animada | `qa_auto` (loudness, som solto) + lista de escuta |
| 10 | Duração | 5 | ≤ `formato.duracao_max_s` (padrão 45 s) | `qa_auto` |
| 11 | Ética e conteúdo | 5 | regras de `storytelling/references/etica.md` e do `regras.md` do projeto | leitura do roteiro e do render |

## Bloqueios (reprovam com qualquer nota)
Duração acima do máximo · erro de conteúdo ou número que quem gravou não disse · sentido alterado por corte · nome de pessoa real
falecida · pessoa identificável sem autorização · marca de terceiro visível (o objeto na mão
não conta) · CTA de venda (produto, oferta, vagas, inscrição, URL do projeto) em vídeo de topo · tela de marca/logo no fim ·
paleta antiga (Rubor/Rubi) · legenda com caixa · render que não abre ou com duração diferente da timeline.

## Penalidades típicas
- Trecho de 3-4 s parado: -3 por trecho (critério 3).
- Legenda encostando na boca em 1 corte: -4 (critério 5).
- Componente atrasado > 3 quadros: -2 cada (critério 6).
- Som solto (sem evento visual): -1 cada, até -4 (critério 9).
- LUFS fora de ±1: -5 (critério 9).
- CTA que não pede a ação do objetivo (ex.: "salvar" num vídeo de compartilhar): -3 (critério 8).
- Sem `classificacao.json`: -2 (critério 8) e pendência para o storytelling.
- Nenhum re-gancho entre o gancho e o CTA: -5 (critério 3). Intervalo > 15 s sem re-gancho: -2. Re-gancho com o
  mesmo efeito de tudo o mais (só mais um cartão igual): -2.
- Reel de série sem os elementos fixos da série (re-gancho, fecho): -3 (critério 6).
- Elemento desenhado à mão no `gerar.py` quando o manifesto tinha um que servia: -2 (critério 6).
- Momento de estudo com cartão escuro de checklist em vez de post-it/bloco de notas: -2 (critério 6).
- Blur/disco no transmissor da mão sem pedido do aprovador: -4 (critério 7). Transmissor visível: sem penalidade.
