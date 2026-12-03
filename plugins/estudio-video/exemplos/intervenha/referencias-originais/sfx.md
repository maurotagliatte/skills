# Mapa de SFX e música (biblioteca do servidor)

Biblioteca: `/Volumes/Khard/backupkhard/backup/Server/Project` (Audio/SFX, Audio/Musicas, Artlist Library).
Se o volume não estiver montado, pare a etapa de som e registre a pendência; não volte para o `_kit` sintetizado.

## Pedido do Mauro
"SFX em alta, mais animados", nada "dramático". Fora: impacto grave, trilha tensa, ticks sintetizados do `_kit`.

## Mapa (nome no projeto → pasta → quando)

| Nome | Pasta em `Audio/SFX` | Quando | Volume |
|---|---|---|---|
| `pop_a`, `pop_b` | `Interface/Pop Up` | item de lista, chip, pílula, marcador (alterne a/b) | .45 |
| `woosh_a/b/c` | `Wooshes` (os "SFX - Woosh #N") | entrada de cartão, troca de bloco, CTA (`woosh_c`) | .5-.55 |
| `slide` | `Slides` | cartão que desliza, título de conduta | .45 |
| `beep_a`, `beep_b` | `Objetos/Sinais Sonoros` | bipe de monitor (ritmo normal / alterado) | .35-.45 |
| `drop` | `Sci-Fi & Cyberpunk/Drops` | a parada, o fim da cadeia (1-2 por vídeo) | .5 |
| `riser` | `Risers` (curto, "Agudo-Curto") | antes da virada; o pico cai na virada | .4 |
| `notif`, `ok`, `erro` | `Interface/Notificação`, `Confirmação`, `Negação` | chat, ferramenta ok/erro | .3-.6 |
| `digit` | `Objetos/Teclado` | digitando no chat | .3 |
| `bipe` | tom de censura curto | palavrão com tarja | .5 |
| `impacto` | `Impactos/SFX - Impacto #42.wav` (o mais curto e brilhante: decaimento 0,93 s a -30 dB, agudo forte; os outros têm 3-5 s de cauda) | SÓ no `carimbo_promo` (etiqueta que cai); nunca o impacto grave | .55 |
| `kaching` | não existe caixa registradora na biblioteca (procurado em Impactos, Objetos, Interface e Artlist SFX) | no carimbo, use `pop_b` +0,08 s depois do impacto | .45 |

Os arquivos já cortados e aprovados do Rabdomiólise estão em `videos/reel-rabdomiolise/assets/audio/`, com o sync
medido: pop_a .128, pop_b .221, woosh_a .095, woosh_b .126, woosh_c .082, slide .010, beep_a/b .009, drop .015,
riser 2.4 (pico). Reaproveitar é válido; a origem exata de cada um não ficou registrada, por isso o `sons.json`
agora guarda a `fonte`.

## Preparar
```python
from intervenha_ds import sons
for f in sons.listar("Interface/Pop Up")[:10]: print(f.name)   # escolha por nome, depois ESCUTE (QA pede)
sons.preparar(sons.SFX / "Interface/Pop Up/SFX - Pop Up #3.wav", "pop_a", "assets/audio")      # sync = ataque
sons.preparar(sons.SFX / "Risers/SFX - Riser #3 (Agudo-Curto).wav", "riser", "assets/audio", modo="pico")
```
`preparar` corta a cauda abaixo de -50 dBFS (+20 ms e fade de 15 ms), converte para 48 kHz estéreo e grava
`assets/audio/sons.json` com `sync`. A `Pagina.som(t, nome, vol)` desconta o sync: o ataque cai em `t`.

## Por classificação
O `classificacao.json` do Reel diz o tipo e o evento; `classificacao.direcao(c)["som"]` dá a família de sons
(matriz em `skills/classificacao/references/matriz.md`). Evento black-friday: `impacto` + `pop_b` no carimbo.

## Densidade
12-25 sons por minuto, todo som preso a um evento visual (o QA acusa som solto). Nada sobre a sílaba tônica de
termo clínico: adiante o SFX ou baixe 6 dB.

## Música
Animada, 110-125 bpm, de `Audio/Musicas` ou `Artlist Library`. Confira o bpm com
`hyperframes beats` ou com librosa (`videos/_kit/.venv-audio/bin/python`). Comece num trecho de energia:
`sons.trecho_de_energia(arquivo, duracao_total)` devolve o `media_start`. Volume ~0,11 sob a voz, fade-in 0,3 s,
fade-out 0,8 s. Música comercial com letra (mp3 de YouTube) fica fora: risco de direitos no Instagram.
