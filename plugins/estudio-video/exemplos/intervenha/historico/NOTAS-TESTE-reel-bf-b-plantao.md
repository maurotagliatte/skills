# Notas do teste do plugin · edição da versão B (rádio P&B → cor) · 2026-11-26

## O que mudou na lib (intervenha_ds)
- **Novo `efeitos.py`** (genérico, técnica T2 da `_refs-edicao/TECNICAS.md`): `radio()` (voz de rádio pré-processada
  com ffmpeg, cadeia exata da T2, cama de estática em loop), `filtro()/filtro_css()` (P&B sempre com a mesma lista de
  funções), `grao()` (SVG feTurbulence, LCG com semente fixa a 12 fps), `virada()` (glitch 3 quadros, flash Papel,
  cor saturada que assenta em .45 s, punch em torno do rosto). Registrado no `SKILL.md` e no `__init__`.
- **`Pagina.video(volume=)`**: grava `data-volume` (tomadas com nível diferente).
- 4 lições no fim do `ERROS.md`. `teste_fumaca.py`: lint exit 0.

## Atritos
1. **A especificação chegou no meio.** Montei com a especificação do pedido (whip + woosh + `radio_off`); a T2 veio
   depois e pede outra virada (glitch + flash, sem woosh) e outra cadeia. Refiz `efeitos.py`. Com o TECNICAS.md
   antes, teria sido uma passada só.
2. **A T2 pede T entre 2 e 4 s; o roteiro B vira em 5,93 s.** Mantive o roteiro (não há respiro antes de
   "anterior,"). Fica para o QA medir a retenção dos 3 s; a alternativa está no ROTEIRO (rádio só até "médicos,").
3. **`gsap_css_transform_conflict`**: qualquer `tl.set` com x/scale num `<video>` com `css_transform` inline quebra o
   lint. A `Pagina` podia emitir o enquadramento como `tl.set` GSAP em vez de CSS, e todo efeito de vídeo herdaria.
4. **`fromTo` com immediateRender** mostrou o flash 3 quadros antes do corte (o clipe do efeito nasce em T-0,10).
   Nada na lib avisa; corrigido com `immediateRender:false`.
5. **O modelo assume punch 1,4/1,52**, mas nos brutos do iPhone o rosto já tem 520-660 px: copiei da versão A a
   `escala()` por tamanho de rosto. Vale virar opção do `enquadramento` (`alvo_rosto_px`).
6. **Geladeira com fotos**: o INVENTARIO não listava R05, mas ela aparece em 06a quando o celular inclina. Zoom
   (1,45 + deslocamento) não tirou; usei desfoque elíptico com pontos medidos à mão nos snapshots. Falta um
   `marcas.desfoque_keyframes()` (pontos de tela + tl.to) e um rastreador de região de fundo.
7. **Nível entre tomadas**: R09 está ~5 LU acima do R05. Nada no pipeline mede isso; achei por acaso ao calibrar o
   rádio. Sugestão: `midia.normalizar` registrar o LUFS de cada bruto e o modelo aplicar `volume=`.
8. **Master: true peak -0,4 dBTP** (alvo -1). O `loudnorm linear=true` não segura o pico quando precisa de ganho
   (+7 dB aqui). Sugestão: `alimiter=limit=-1.5dB` antes do loudnorm no `mix.CADEIA`. Não mexi (lib compartilhada).
9. **Sons sem `eventos`**: o `gerar.py` agora regrava `sons.json` com os eventos a partir de `p.sons` (o atrito 4
   da etapa de som da A). Vale levar para a `Pagina.salvar`.
10. **Densidade de SFX**: com componentes que já agendam som, o primeiro corte deu 30/min; cortei 4 à mão. A
    `Pagina` podia avisar acima de 25/min.
11. **`python3 -I -m intervenha_ds.mix`** (como está no SOM.md da A) falha: `-I` tira o cwd do path. Use `-c` com
    `sys.path.insert`.
12. **Avisos esperados** do check: `nested_structure`, `track_too_dense`, `composition_file_too_large`, `line_unread`
    nas legendas palavra a palavra e `outside_safe_zone` dos avatares nas bordas.

## Precisa de escuta humana
Voz de rádio (fone e celular), cama Rádio Ruim #2, Glitch #5, Estática #1, música Grab the Goods (sem letra?) e o mix.

# Notas do teste do plugin · QA da versão B · 2026-11-26

## Atritos do QA
1. **`qa_auto.py`: o 3º argumento é a re-transcrição, não a saída.** O SKILL.md mostra `qa_auto.py <reel> render qa/draft.json`.
   Lendo como "saída", passei `qa/QA-auto.json` e o script quebrou (FileNotFoundError). Vale escrever
   `[RETRANSCRICAO.json]` no SKILL.md e dizer que a saída é sempre `qa/QA-auto.json`.
2. **`transcrever.py` não sobrescreve** ("já existe qa/final.json") e mesmo assim sai com código 0. Na 2ª volta o QA
   comparou o render novo com a transcrição velha sem avisar. Sugestão: `--forcar`, ou sobrescrever quando o mp4 for
   mais novo que o json.
3. **`pra`/`pro` viram achado "alto"** no `qa_auto` (diferença de fala coloquial, não corte). Vale normalizar
   para→pra, para o→pro antes do diff.
4. **Mascaramento por SFX não tem medida.** "te render" saía "remover"/"lembrar" só no render. Para achar a causa,
   re-transcrevi o trecho isolado do bruto, do draft e do bruto com o woosh_c sobreposto. Isso podia virar passo do
   `qa_auto`: re-transcrever cada corte do bruto e do render e comparar.
5. **Marca de fundo some de um corte e reaparece no vizinho** (geladeira em 06a → 06b). Nada no pipeline mede
   isso. Medi nos quadros brutos com o enquadramento aplicado (ffmpeg scale+crop). Um `marcas.quadros_enquadrados(corte)`
   que gera a folha já recortada ajudaria editor e QA.
6. **`snapshot` x ffmpeg:** extraí os quadros do `final.mp4` com ffmpeg em vez de `snapshot --at`: mais rápido e é o
   que vai ao ar. O `check --json` continuou útil (contraste do botão do CTA 2,72:1, `container_overflow`).
7. **A nota fica presa em ~85 por itens que só um humano fecha** (escuta, dados do CTA, decisão da virada, cadeia
   de roteiro). A rubrica não separa "falta do editor" de "falta de decisão". Sugestão: duas notas (execução x
   pendências), ou bloqueio explícito "aguarda humano".
8. **Lib compartilhada:** `mix.masterizar` ganhou `teto=` (limitador pós-loudnorm, padrão TP-1,2 dB). A e C pegam
   o novo padrão na próxima masterização; o resultado muda só nos picos.
9. Apaguei sem querer `qa/tmp` com o backup do `final.mp4` anterior e do `edl.json` original (só o corte 03 mudou:
   palavra "Por" 5,02-5,22 e texto). O `draft.mp4` atual é o render da volta 2.
