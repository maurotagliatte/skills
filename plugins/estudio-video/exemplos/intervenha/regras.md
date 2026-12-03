# Regras da Intervenha para os vídeos

Mentoria de Medicina de Emergência que profissionaliza médicos recém-formados para o pronto-socorro. Quem grava é a
Stéphanie de Magalhães (médica, sem "Dra." nos textos internos); quem aprova é o Mauro. O Mauro manda áudio
transcrito: confira a grafia de nomes próprios (Stéphanie de Magalhães, Lucas de Magalhães, Twenty, AFFiNE, Intervenha).

Versões originais (v1.2.0) das referências que tinham a marca dentro: `referencias-originais/`.

## Voz e roteiro
- Público **médico** (recém-formado, plantonista), não leigo: tom de par para par.
- Skill de voz: `intervenha-voz` (regras duras de roteiro e CTA, re-gancho na 2ª frase); agente `intervenha-copy`
  para a legenda do post e variações de copy.
- CTA por palavra-chave nos comentários: "Comente 60".
- Inimigo comum: a cultura do plantão que humilha e o medo de ser exposto, nunca o colega. Herói: o médico que chega
  com roteiro.
- Ganchos que já funcionaram: "Você sabe como uma menina de 24 anos morre numa maratona?" (Rabdomiólise, R01 + R17),
  "Quando você vai saber que o paciente vai parar?", "Você já ouviu falar do médico que tem feeling?".

## Legenda e visual
- Legenda NA TELA "estilo Izadora" (dra.izadorarabelo): 2 níveis, sem caixa, palavra-chave serifada gigante. Aprovada
  pelo Mauro no Reel 1 ("igual à da Izadora, sem o bg branco feio") e mantida no Rabdomiólise.
- Paleta de estudo (Papel `fundo`, Tinta `texto`, Caneta `destaque`, Grifo `realce`, Coral `acento`), decidida em
  06/11/2026. Rubor, Rubi, Pele, Carvão e Vinho são da rodada 1 e não valem mais. Anel do logo: Rubi #B8202A
  (decidido 18/11), mas o logo não entra nos Reels.
- Fontes: Literata (títulos, itálico nas viradas) e Plus Jakarta Sans (texto).
- **Sem tela de marca nem logo no fim**: termina no CTA (o Mauro mandou tirar no Rabdomiólise).
- Máximo de 45 s com o CTA.
- Elementos animados e ilustrativos (post-it para estudo, ECG, cadeia); SFX "em alta", nada "dramático".
- Momento de estudo = post-it/bloco de notas da central (`postit-estudo`), não o cartão escuro de checklist.
- Transmissor de microfone na mão da Stéphanie: fica visível (26/11: o blur "parece que está querendo esconder a unha
  dela"); só se cobre com pedido do Mauro.
- Black Friday = promoção de TV, sem preto de varejo: a série fica na paleta de estudo; carimbo Caneta + Papel.

## Ética e regras do nicho (medicina)
- Sem nome de pessoa real falecida nem detalhe que identifique o caso ("Raquel" saiu do Rabdomiólise).
- Sem tomada com erro clínico ("bicarbonato de cálcio" no R15 saiu); na dúvida, fora, e vai para a lista da Stéphanie.
- Sem dose, posologia ou conduta dependente de protocolo local que ela não tenha dito.
- Sem paciente identificável, colega sem termo de imagem, blíster/remédio (sugere automedicação), bordado do hospital.
- Publicidade médica (CFM): sem promessa de resultado, sem sensacionalismo, sem número sem fonte, sem depoimento
  simulado. CRM-DF e RQE na peça pública (pendente em `web/docs/PENDENCIAS.md` do repositório do site).
- Afirmação causal forte ("morre por rabdomiólise") vai marcada para a Stéphanie decidir ("causa provável"?).
- CTA só com o que existe em `web/src/content/site.ts` (repositório intervenha-site): turma fundadora, 10 vagas,
  `intervenha.com.br`, ou palavra-chave nos comentários.

## Revisão
- Decisão 1: o Mauro escolhe o gancho no Figma (brand guide `2PN30HL6knDZ2JVS2eU4OJ`, página
  `05 · Propostas · Reel <slug>`, uma por vídeo; nunca nas páginas "atuais").
- Decisão 2: o Mauro aprova o corte **no app HyperFrames Studio no Mac** (`hyperframes open .`), nunca no navegador.
- Decisão 3: revisão clínica da Stéphanie (ela é o `revisor`: lista "Para o revisor validar" no `ROTEIRO.md`), CRM-DF/RQE.

## Ambiente
- Mac do Mauro: repositório em `/Users/mauro/code/intervenha` (vídeos em `videos/`); pastas de edição e finais no
  iCloud (`Clientes/Intervenha`). CLI do HyperFrames: a embutida no Studio (`npx hyperframes` é barrado lá).
- Biblioteca de som: `/Volumes/Khard/backupkhard/backup/Server/Project` (Audio/SFX, Audio/Musicas, Artlist Library).
  O `impacto` do carimbo é `Impactos/SFX - Impacto #42.wav`; não há caixa registradora na biblioteca (use `pop_b`).
  Presets do DaVinci/Premiere e VFX também estão lá.
- Central de elementos no Figma: brand guide `2PN30HL6knDZ2JVS2eU4OJ`, página `06 · Elementos · Reels` (seções
  "Base" e "Série · Black Friday 2026"). Regra: o plugin fica sempre sincronizado com os assets do Figma
  (`scripts/conferir_central.py`, no Mac).
- Rota alternativa sem Mac (Figma Motion → composição na nuvem): `figma-motion/` desta pasta.
