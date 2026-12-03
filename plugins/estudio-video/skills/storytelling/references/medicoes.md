# Medições de referências

Gerar uma linha: `python3 -I <storytelling>/scripts/medir_ritmo.py VIDEO.mp4 TRANSCRICAO.json --nome rotulo`.
Método (do `_kit/ESTILO.md`, ainda válido): cena > 0,25 = corte; cena > 0,10 = evento; o número que une as
referências é o intervalo entre eventos, quase nunca acima de 3,5 s. Jump cut no mesmo enquadramento escapa do
detector: conte também pelo roteiro de cortes. Ignore do ESTILO.md tudo que é Rubor/FilmCraft.

| Referência | Duração | Cortes/min | Eventos/min | Intervalo mediana / maior | Palavras/min | 1ª palavra | LUFS | Fonte |
|---|---|---|---|---|---|---|---|---|
| Kallaway / Mark Mastrandrea (DgJoQL2BlwV) | 43 s | 13,9 | 19,5 | 1,96 / 38,8 s* | 213 | 0,0 s | -14,1 | `_refs-plugin/` |
| Chase Chappell (DgIrZX5Sob2) | 61 s | 42,6 | 97,0 | 0,63 / 4,87 s | 221 | 0,0 s | -14,4 | `_refs-plugin/` |
| Jared Rohrer / Blair Richards (DeuVrATh5VO) | 169 s | 2,5 | — | — | 219 | 0,0 s | -14,9 | REFERENCIAS-MAURO.md |
| dr.rodrigobrandaoneto | 117 s | ~13 (26 cortes) | — | — | 175 | 0,0 s | — | PIPELINE-HANDOFFS.md |
| dra.izadorarabelo | 47 s | ~12 | — | — | 159 | 0,0 s | — | PIPELINE-HANDOFFS.md |
| joaoalk_ | 105 s | ~2 (3 cortes) | — | — | 131 | 0,0 s | — | PIPELINE-HANDOFFS.md |
| K (kallawaymarketing, `_kit`) | 136 s | 15,4 | 68 | 0,75 / 3,50 s | 229 | 0,0 s | -14,2 | ESTILO.md |
| N (nick_saraev) | 35 s | 15,4 | 82 | 0,50 / 2,47 s | 258 | 0,0 s | -14,2 | ESTILO.md |
| C (chandlerintelligence) | 85 s | 4,2 | 68 | 0,67 / 3,03 s | 250 | 0,0 s | -14,2 | ESTILO.md |
| M (mrcreates.ai) | 84 s | 0 | 32 | 1,37 / 6,53 s | 215 | 0,0 s | -14,1 | ESTILO.md |
| Doctor Mike, botfly (mLqG9piSnJc) | 100 s | 12,0 | 15,6 | 3,32 / 13,3 s | 221 | 0,0 s | -15,8 | `_refs-edicao/` (T1) |
| Doctor Mike, "He nearly died" (R1msI100qN4) | 62 s | 14,6 | 16,5 | 3,29 / 7,4 s | 227 | 0,0 s | -18,8 | `_refs-edicao/` (T1) |
| WMT-TV, troca P&B → cor (N4qzfS_Y2q4) | 58 s | 1,0 | 9,3 | 12,9 / 23,8 s | 116 | 0,0 s | -12,9 | `_refs-edicao/` (T2) |
| Locução de rádio antiga (fRB5177diII) | 39 s | 0 | 0 | — | 135 | 4,8 s | -11,8 | `_refs-edicao/` (T2, timbre) |
| Aspire, contrato (59n_ue46wPo) | 40 s | 9,0 | 14,9 | 2,11 / 11,9 s | 124 | 0,0 s | -16,0 | `_refs-edicao/` (T3) |
| Aspire, "Hundreds of employees" (F0uY-2exElA) | 20 s | 9,2 | 18,4 | 2,13 / 9,3 s | 151 | 0,0 s | -15,5 | `_refs-edicao/` (T3) |

\* No Kallaway a tela de interface muda por animação suave, que o detector de cena não pega: o "maior intervalo"
de 38 s é limite do método, não um plano parado.

Leitura: fala no quadro 0 em 100% delas (exceto a locução de rádio, que não é Reel); -14 LUFS nas de criador de
conteúdo, mas clipes de podcast ficam em -16/-19 (26/11); ritmo vem de cortes OU de eventos (legenda, gráfico).
