# Decisões · reel-bf-b-plantao

Derivado de reel-gravacao-2611 (mesmo material, link simbólico). Pedido do Mauro (26/11 madrugada): 3 versões, cada uma com técnica de edição diferente; sem Figma; editar, avaliar e corrigir para ele ver de manhã.

## Roteiro B (26/11)
- Gancho G2 (escolha do Mauro); sem as 2 avaliações (decisão do Mauro), passe de crítico feito pelo roteirista (5 pontos em ROTEIRO.md).
- Virada P&B/rádio → cor na linha 02 (R09 "A semana é de Black Friday"): decidido pelo roteirista (virar na 04 deixaria 16,5 s abafados).
- "a gente tem que conversar sim" no lugar de "converse entre si" (tom sem bronca): decidido pelo roteirista, pendente da Dra.
- Só R05 + R09; nada de R01/R03 (distinção da versão A). Total 43,77 s com cartão de 3,5 s.

## Edição B (26/11)
| Pergunta | Escolha | Origem |
|---|---|---|
| Especificação da técnica | `_refs-edicao/TECNICAS.md`, seção T2 (chegou no meio da montagem; refeito para segui-la) | orquestrador |
| Virada | glitch 3 quadros + flash Papel + cor saturada que assenta em 0,45 s + punch +0,08; **sem whip e sem woosh** (T2: woosh é som de troca de bloco) | TECNICAS T2 |
| T da virada | 5,93 s (T2 pede 2-4 s); mantido porque a frase do gancho não tem corte limpo antes de "anterior," | decidido por padrão (alternativa do ROTEIRO: rádio só até "médicos,") |
| Voz de rádio | `efeitos.radio` com a cadeia ffmpeg da T2 + cama Rádio Ruim #2 a -26 dB; volume .40 na página (fica ~1,7 LU abaixo da voz cheia após o master) | TECNICAS T2 |
| SFX da virada | Glitch #5 (.40, T-0,12) + Estática #1 cortada em 0,25 s (.30, T-0,05) | TECNICAS T2 |
| Música | MooveKa "Grab the Goods" (reserva da A, 112 bpm), media_start 10,22, entra seca em T | clima de identificação, mais leve que "Confidence"; Whisper só alucinou ("Se inscreva", "Tchau") = sem letra provável, falta ouvir |
| Enquadramento | rosto em ~650 px como na A (punch x1,1), não o 1,4/1,52 do DS | igual à versão A |
| Geladeira com fotos em 06a | desfoque elíptico móvel (zoom não resolveu) | editor |
| R09 mais alto que R05 | data-volume .63 no vídeo 02 | editor |

## QA (26/11, madrugada) · 2 voltas
| Pergunta | Escolha | Origem |
|---|---|---|
| Virada em 5,93 s x alternativa do ROTEIRO (rádio só até "médicos,") | **mantida em 5,93 s**: a alternativa separa a voz (1,5 s) da cor (5,93 s), vira duas viradas no mesmo plano contínuo e quebra a T2 (cor + voz + punch juntos num corte); o rádio se entende (o Whisper transcreveu a linha 01 inteira certa) e a tarja carrega o texto. Fica para o Mauro decidir se vale testar T ~1,5 s com corte real em "médicos," | QA (decidido por padrão) |
| Geladeira | elipses fixas medidas nos quadros brutos: 06a (a partir de 0,55 s) e 06b (0-0,62 s) | QA |
| "Por favor" | o "Por" estava no áudio e faltava na legenda (o Whisper do bruto colou "Por" em "favor"); edl.json e ROTEIRO corrigidos | QA |
| Riser antes do CTA | fora; woosh_c do cartão começa depois da última palavra (mascarava "render") | QA |
| Música sob a linha 10 | -8 dB (musica_b.wav pré-processada) | QA, receita do mix.md |
| Master | `mix.masterizar` com limitador pós-loudnorm (teto -2,2 dBFS) | QA |
| Legenda | sombra mais curta e escura (sem brilho branco) por contraste no R09 | QA |
| Quadro completo | "dor persiste" com "!" em Caneta (era ✓ verde) | QA |

## 26/11 · v2 (classificação + CTA de audiência)
- Classificação pedida pelo Mauro: topo · identificação + polêmico + evento (Black Friday) · compartilhar. A matriz
  (`classificacao.validar`) aceita no máximo 2 tipos: gravado `identificacao,evento` (evento liga o carimbo do CTA);
  "polêmico" registrado em `palavras`. Se o Mauro quiser 3 tipos, muda a regra da matriz, não este Reel.
- Transmissor do microfone sem desfoque (padrão novo da lib); geladeira continua com o desfoque fixo.
- CTA: carimbo BLACK FRIDAY + "Nessa Black Friday, não economize na passagem de plantão." + "Encaminhe para seus
  colegas médicos." Sem botão, sem URL, sem turma. Final anterior guardado em renders/final-v1.mp4.

## 26/11 · v3 (série black-friday-2026, revisão do Mauro 16h)
- Final anterior guardado em renders/final-v2.mp4 (gerar em build/gerar-v2.py). `serie: black-friday-2026` no classificacao.json.
- Elementos da central: banner-papel (gancho), regancho-bf (7,17-11,27, no "Black Friday", sozinho em cima, corta para a 03),
  rota-plantao (04-05 e de novo em 08-09; traço desenha por máscara, tracejado mantido), postit-estudo (10, cai e centraliza),
  etiqueta-bf pendurada + carimbo-bf (fecho; o carimbo interno da etiqueta fica oculto e o carimbo-bf bate por cima). Nenhum elemento novo.
- Clímax: linha 03 inteira em P&B + grão + voz de rádio (assets/audio/voz_radio_climax.wav), música muda, virada com glitch/flash/punch
  no corte da 04. Ficou com 5,3 s (pedido: 1,5-3 s): a fala é contínua de 11,40 a 16,38 sem vale de energia, entrar no meio cortaria sílaba (decidido por padrão).
- Re-ganchos: 7,17 série · 11,27 rádio no clímax · 24,53 whip pan (06a) · 30,18 alarme Caneta na "dor persiste". Maior intervalo 13,3 s.
- SFX reduzidos para 18 (25/min); etiqueta riscada da lib "NÃO ECONOMIZE / PASSAGEM DE PLANTÃO -0%" no clímax.
