# Notas do teste do plugin · editor · reel-bf-c-estudo · 26/11/2026

## Atritos
1. **`sons.json` lido no construtor da `Pagina`.** Gerei o `index.html` antes de gravar o `sons.json`: todos os SFX
   saíram com sync 0 (o riser chegaria 1,9 s atrasado), sem aviso. Só vi ao gravar o `sons.json` depois. Sugestão: a
   `Pagina` avisar quando `som()` recebe um nome sem sync, ou ler o sync em `montar()`.
2. **`duplicate_audio_track` entre cortes colados** (lint): `data-start` + `data-duration` arredondados a 4 casas
   somavam 1e-4 a mais que o início do corte seguinte. Corrigido em `pagina.video` (arredonda início e fim antes de
   subtrair). A versão A deve ter o mesmo aviso.
3. **Faixa de componentes (y 170-640) colide com título fixo.** Com manchete + chip ocupando 260-400, os cartões
   ficam em 414-700 e encostam na testa da selfie fechada; o cartão do checklist só coube porque as linhas crescem
   (altura 0 → 58 px) em vez de reservar espaço. `marginTop` animado é erro no lint (`gsap_non_transform_motion`);
   `height` passa.
4. **Safe zone da lib x HyperFrames.** `tokens.SAFE_BASE = 1500`, mas o `check` acusa "Instagram Reels (bottom
   edge)" já em y ≈ 1385 e "top edge" na manchete em y 260 (13 avisos). A legenda abaixo do queixo (1240-1360) nunca
   passa nesse critério. Decidir qual vale e alinhar `tokens.py`.
5. **Caneta não tem contraste sobre o vídeo** (1,5:1 no teto cinza; erro, não aviso). Palavra-tese em Caneta só
   sobre Papel/Grifo. Valeria registrar no tokens.md.
6. **Texto escondido com `color: transparent`** (o "?" e o "✓" das caixas) é erro `text_not_painted` no check;
   esconder com `opacity` num `<i>`.
7. **Mix: true peak.** `masterizar(tp=-1)` mediu -0,7 dBTP depois do AAC; precisei de `tp=-2.2` para ficar em -1,3.
   Sugestão: margem padrão de 1 dB no alvo do loudnorm ou um 2º passe automático.
8. **`trecho_de_energia`** deu 6,5 s, que cai num vale da faixa (8 s) e numa janela que termina no breque (53 s):
   escolhi a batida 9,095 à mão (`hyperframes beats`). Mesmo atrito da etapa de som da A.
9. **Voz na música:** sem ferramenta na lib; usei o VAD Silero do faster-whisper (0,0 s de fala). O Whisper sozinho
   alucina "We'll be right back" em música: não serve como detector. Vale virar `sons.tem_voz()`.
10. **TECNICAS.md chegou no meio da montagem** (já tinha o componente pronto pela especificação do pedido): refiz o
    `titulo_capitulos` para o T3 (chip "n/N" + progresso). O T3 descreve o layout de cartão sobre Papel; para tela
    cheia não há px, adaptei e registrei no DECISOES.md.
11. **`contact_sheet` / tile do ffmpeg** com 25 PNG soltos: `tile` sem `-frames:v 1` tenta gravar várias folhas no
    mesmo nome; usei as `contact-sheet-*.jpg` que o `snapshot` já gera.

## O que entrou na lib (genérico, registrado)
- `componentes.titulo_capitulos` (manchete fixa + chip n/N + progresso, troca com slide + pop) e `CSS_TITULO`.
- `legenda.html_bloco/js_bloco/CSS_REESCRITA` + `Pagina.legenda_reescrita(blocos, topo_em, base=)`: legenda
  reescrita em blocos de linhas com `**destaque**`, cada linha entrando no seu instante.
- `cta.cta(..., icone="salvar")`: marcador de salvar que se preenche.
- `pagina.video`: correção do arredondamento (atrito 2).

# Notas do teste do plugin · QA · reel-bf-c-estudo · 26/11/2026

## Atritos
1. **Uso do `qa_auto.py` no SKILL.md está errado.** O passo 2 manda `qa_auto.py <reel> render qa/draft.json`, como
   se o 3º argumento fosse a saída; na verdade é a **re-transcrição** (entrada) e a saída é sempre `qa/QA-auto.json`.
   Seguindo o SKILL ao pé da letra dá `FileNotFoundError`. Corrigir o exemplo para `qa/final.json` (o que o
   `transcrever.py` grava).
2. **O `qa_auto` só pega sílaba vazada como palavra inteira inserida** ("E", "Porque"). Não diz se o corte entrou no
   meio da vogal. Precisei medir RMS de 20 ms no `material/audio/R03.wav` à mão. Vale um item automático: energia
   nos 20 ms de cada source_in/source_out (> -35 dB = corte dentro de fonema).
3. **Whisper estica a palavra para dentro do silêncio** ("Porque" 38,96-39,58; o "-que" real acaba em 39,68). A
   checagem de `gerar.py` (`TOL`) confia no tempo do Whisper e por isso deixou passar o "-que" vazado. O ROTEIRO
   tirava "Porque" e o render dizia "Porque". Sugestão: `montar_edl` ajustar a entrada com `vale_de_energia` por
   padrão, não só "conferir".
4. **Legenda reescrita sem evento de "palavra grande".** `legenda_reescrita` grava tudo como `legenda`, mesmo a
   linha com destaque Literata 96 px; o `qa_auto` não conta como mudança e acusou 3,5 s parado (9,03-12,50) onde já
   havia uma linha grande em 11,91. Gravar `legenda-grande` quando a linha tem `**`.
5. **Contraste do botão do CTA da lib** (gradiente coral, branco 2,65:1) falha no `check` em todos os Reels que
   usam `cta.cta`. Sobrescrevi localmente com Caneta; o certo é mudar no `cta.py`.
6. **Sombra da legenda reescrita** tem um brilho branco (`0 0 14px rgba(255,255,255,.2)`) que reduz contraste sobre
   pele clara. Sobrescrevi localmente com sombra curta escura; o `check` não considera sombra, então o aviso pode
   continuar mesmo legível.
7. **Safe zone:** HyperFrames acusa topo (manchete y 260) e base (legenda ≥ 1385) em Reels; `tokens.SAFE_BASE` é
   1500. Precisa de uma decisão única (ver QA.md) e de prévia no celular.
8. **`transcrever.py` pula se o JSON já existe** ("já existe qa/final.json", só no stderr). Na volta 1 o QA leu a
   transcrição velha e quase aprovou um render que não tinha sido re-transcrito. Sugestão: `--force`, ou nomear pela
   data de modificação do vídeo, ou o SKILL do QA mandar apagar antes.
9. **Mover o corte para o silêncio pode trazer palavra nova.** Na volta 2 movi a entrada do 08a para o silêncio
   (99,29) e o render ganhou um "porque" que o Whisper do bruto rotulava como "e" (99,0-99,42). Ajuste por energia
   precisa de re-transcrição obrigatória depois (fiz e reverti).
10. **`masterizar` mudou de saída entre o editor e o QA** (agora devolve `teto_limitador` e o TP saiu -2,4/-2,7 com o
    mesmo `tp=-2.2`): margem grande demais; -1,5 seria suficiente.
