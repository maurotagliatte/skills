# As 2 avaliações independentes e o roteiro consolidado

Pedido de um aprovador num projeto real: "2 avaliações de agentes com skills de copy diferentes" para chegar a ≤ 45 s.
Funcionou: as duas concordaram no essencial e cada uma trouxe algo que a outra não viu.

## Como rodar
Dispare 2 subagentes **em paralelo**, sem mostrar um ao outro. Cada um recebe: o gancho escolhido, o
`material.json` (falas com tempo), a cadeia de perguntas rascunhada, a motivação e as regras éticas.

- **Lente A, persuasão:** carregar as skills de copy, psicologia de marketing (com teste de honestidade) e criativo
  de anúncio que existirem, e a skill de voz do projeto (`regras.md`). Pergunta: o que faz a pessoa querer ver até o fim e agir? Gatilhos, promessa, CTA.
- **Lente B, retenção:** carregar as skills de vídeo, social e distribuição de conteúdo que existirem, e a skill de
  voz do projeto. Pergunta: onde a
  pessoa desliza? Ritmo, viradas a cada 8-10 s, primeira frase, loop.

Cada uma devolve `roteiro/AVALIACAO-A.md` / `AVALIACAO-B.md`: tabela da cadeia (linha, bruto, in-out, abre que
pergunta), o que cortar e por quê, 5 pontos fracos (crítico implacável), contagem de palavras e duração.

## Consolidar
1. Onde concordam: entra. Onde divergem, desempate nesta ordem: (1) a linha abre a próxima pergunta; (2) o total
   cabe na duração máxima; (3) a emenda mais natural (menos corte no meio da palavra).
2. Escreva no topo de `ROTEIRO.md` o que veio de A, o que veio de B e o que ficou fora (com motivo).
3. Duração ≤ `formato.duracao_max_s` (padrão 45 s) incluindo o CTA (3-4 s). Conte ~2,5 palavras/s; enxugue pausas na EDL, não na fala. As lentes
   medem pelas palavras do Whisper; cada emenda custa ~0,15 s de folga do `montar_edl` (12 cortes ≈ 1,8 s): meça
   as variantes com `montar_edl` + `edl.resumo` antes de decidir.
4. Liste "Para o revisor validar" (afirmações técnicas, simplificações, grafia de termos).

## Formato da EDL (`roteiro/edl.json`, lido por `edl.montar_edl` / `modelo_gerar.py`)
```json
[{"id": "01", "bruto": "R01", "frase": "Você sabe como uma menina de 24 anos morre numa maratona?",
  "punch": 0, "destaque": "24 anos / maratona", "pergunta": "Como?", "componente": "barra 42 km"}]
```
Use `frase` (texto exato da transcrição) ou `ini`/`fim` em segundos do bruto; `depois` desambigua frases
repetidas. Chaves extras (`pergunta`, `componente`, `notas`) seguem para a saída. CTA sem fala gravada entra
como cartão: `{"id": "CTA", "tipo": "cartao", "dur": 3.5, "linhas": ["Prontuário bem feito não tem desconto.", "..."]}`.
Rode `edl.montar_edl` e salve o resultado com `source_in/out` já calculados: o editor lê esse arquivo. Cortes
seguidos do mesmo bruto não se sobrepõem (a lib sobe a entrada e avisa).
A tabela legível vai no `ROTEIRO.md` (formato na skill storytelling).
