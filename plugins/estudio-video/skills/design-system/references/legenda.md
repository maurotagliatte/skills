# Legenda em 2 níveis (sem caixa, palavra-chave gigante)

O estilo de criadores de Reels educativos: sem caixa, palavra-chave serifada gigante. Aprovada num projeto real
("sem o bg branco feio") e mantida em todos os vídeos dele. Tamanhos em `legenda` do `projeto.json`; o projeto pode
chamar o estilo pelo nome da referência no `regras.md`.

## Regras
1. **Sem caixa, sem fundo.** Branco com sombra suave (`0 3px 28px rgba(26,18,16,.6)` + brilho leve).
2. **Nível 1, fala comum:** Titulo 500, 64 px, até 3 palavras por grupo; quebra em pontuação; nunca junta
   palavras de cortes diferentes.
3. **Nível 2, palavra-chave:** Titulo 600 gigante (até 150 px; o tamanho cai com o número de letras), com a
   linha curta anterior em Texto 500 56 px acima dela. A palavra grande entra no instante em que é dita.
4. **Itálico** (Titulo 500 itálico) só nas viradas (ex.: "parar?", "nunca").
5. **Artigo solto** (até 3 letras: "o", "um", "de") vai junto da palavra grande, não fica sozinho em cima.
6. **Palavra-chave** é a que carrega o argumento: termo técnico, número dito por quem fala, a virada. Uma a cada 2-3
   grupos, no máximo. `CHAVES = {"gluconato": 2}` faz o bloco "gluconato de cálcio".
7. **Tempo:** o grupo fica até o próximo começar; se houver pausa > 0,6 s, sai 0,35 s depois da última palavra.
8. **Posição:** no peito, abaixo do queixo, recalculada por corte (`enquadramento.topo_legenda`).
9. **Grafia** corrigida só por `CORRECOES` (ex.: "rabidomiolice?" → "rabdomiólise?"). Nunca mude o sentido;
   termo em dúvida vai para a revisão do revisor.
10. **Entrada:** fade + desfoque em 0,22 s. Sem animação de saída (corte seco).

## Exemplo (Reel de saúde)
```python
CHAVES = {"24": 1, "maratona": 0, "parar": 0, "potássio": 0, "apiculada": 0, "qrs": 1, "parada": 0,
          "emergência": 0, "gluconato": 2, "membranas": 1, "furosemida": 0, "salbutamol": 0, "glicoinsulina": 0}
ITALICO = {"parar", "emergência"}
G = legenda.agrupar(W, CHAVES, ITALICO, fim=FIM)
p.legenda(G, topo_em)
```

## Legenda reescrita (versão de estudo, T3)
`p.legenda_reescrita(blocos, topo_em, base=1470)`, blocos = `[dict(s, e, linhas=[dict(txt="se for **pneumonia**", t)])]`.
Texto 700 52 px + destaque Titulo 600 itálico até 96 px com marca-texto realce na faixa baixa (80-91%: mais alto
parece risco). Cada linha entra inteira no seu instante; ≤ 6 palavras; condensa, não acrescenta. `base` ancora o
bloco por baixo para 2-3 linhas não passarem de y 1500. Legendas automáticas do Instagram ficam ligadas.

## Glossário
"Legenda" = a legenda NA TELA (2 níveis, sem caixa, esta página). A legenda do post do Instagram é
"legenda do post" e fica com a skill de voz/copy do projeto. Na dúvida num pedido, é a da tela.

## Lições de 26/11 (3 Reels de Black Friday)
- Sombra de contato curta e escura (`0 2px 6px` + `0 3px 28px`), sem o brilho branco antigo: o brilho derrubava o
  contraste sobre pele, pescoço e mão claros. Os 3 editores trocaram à mão; agora é o padrão da lib.
- Grafia por corte: `edl.palavras_na_timeline(tl, {"02": {"o": "no"}, "05": {"de": "da"}})`. Só grafia; a fala fica
  e a mudança vai para "Para o revisor validar".
- Legenda reescrita (`Pagina.legenda_reescrita`): a linha com `**destaque**` conta como palavra grande para o ritmo.
- `check`: `line_unread` em legenda palavra a palavra presa à fala é esperado (2,6 palavras/s); não segure a
  legenda além da fala. A régua de safe zone do `check` (base ~1385) é mais alta que a da casa (`SAFE_BASE` 1500):
  decisão aberta do aprovador; até lá vale 1500 e a prévia no celular.
