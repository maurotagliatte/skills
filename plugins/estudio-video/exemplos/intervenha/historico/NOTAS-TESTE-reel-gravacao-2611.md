# Notas do teste do plugin · video-editor (montagem HyperFrames) · 26/11/2026

Entregue: `index.html` (gerado por `build/gerar.py`), `renders/draft.mp4` (44,033 s = `data-duration`), lint 0 erro /
7 avisos, `check --json` ok (0 erro; avisos de safe zone, contraste e `line_unread`). SFX e música do `video-som`
integrados (sons.json chegou durante a montagem). App não aberto (fica para depois do QA).

## Tempo por etapa (aprox.)
| Etapa | Tempo | Obs. |
|---|---|---|
| Ler skills, ERROS.md, lib, modelo, Reel anterior | ~5 min | a lib inteira precisou ser lida: a referência não traz assinaturas |
| Normalizar R01 + R03 (iPhone 1080x1920) | 67 s | R03 normalizado = 214 MB (CRF 16, GOP 15) |
| Rosto por corte (12 trechos) | ~15 s | |
| Transmissor: 3 tentativas de rastreio | ~12 min | o maior atrito (abaixo) |
| gerar.py + 3 ciclos lint/check/snapshot | ~15 min | |
| Render draft | 27-33 s | |

## Atritos
1. **`rastrear_marca.py` não serve para objeto na mão.** Molde fixo do 1º quadro + (x, y, r) inicial à mão por
   trecho; o transmissor gira e se move com a mão em 12 cortes. Escrevi `build/rastrear_transmissor.py`: etiqueta
   amarela (HSV) quando visível + molde adaptativo (recortado do quadro anterior) quando não, folha de recortes com
   uma linha por corte. 1ª versão (só amarelo) achou 22-25% dos quadros em 2 cortes; 2ª (blob escuro) 3-20%; a 3ª
   (amarelo + molde adaptativo) 100%. Sugestão: levar esse modo "por EDL" para o plugin.
2. **`desfoque_rastreado` com blur fixo de 16 px** (no CSS da lib): deixava o vulto do logo; sobrescrevi para 24 px.
   Tornar `blur` parâmetro. O tamanho da elipse também é chute: o miolo opaco é só ~73% da meia-largura.
3. **Punch 1,4/1,52 fixo pressupõe rosto pequeno (WhatsApp).** Nos originais do iPhone o rosto mede 490-745 px;
   com 1,4 ficaria com 700-1130 px e a faixa de componentes cobriria a testa. Usei escala = 650/altura do rosto
   (1,0-1,5) e punch x1,1. Sugestão: `escala_do_corte` aceitar alvo de tamanho do rosto.
4. **O `assert` do modelo ("corte comeu sílaba") dispara em 4 cortes** porque o fim do Whisper passa 20 ms do
   `source_out` (que o próprio `montar_edl` fixou com `vizinho=0.02`). Troquei por tolerância de 30 ms. O
   storytelling e o modelo do editor discordam: alinhar.
5. **`CORRECOES` é global por palavra:** "de"→"da", "o"→"no" e "ter"→"dar" só podiam valer num corte. Fiz
   `CORRECOES_POR_CORTE`. Sugestão: `palavras_na_timeline` aceitar `{corte: {...}}`.
6. **Componentes do ROTEIRO fora do catálogo** (tarja de gancho, etiqueta riscada, pílula solta, checklist com
   itens vazios, duas colunas com silhuetas que se sobrepõem): todos escritos à mão no `gerar.py` (~120 linhas).
   Candidatos a `componentes.py`: `tarja`, `etiqueta_riscada`, `checklist`, `duas_colunas`.
7. **`Pagina.montar` quebra se o .wav não existe** (`_dur_wav`), e `cta.cta` agenda `woosh_c`/`pop_a` sempre: sem
   sons, o draft não gera. Deixei o `gerar.py` ler `sons.json` se existir e zerar `p.sons` se não; a lib deveria
   pular som ausente com aviso.
8. **Componente que deve estar no quadro 0** não tem caminho na lib (`_card` sempre entra com opacity 0).
9. **`cta.cta` tem `sub` padrão com "Mentoria de Emergência"** e o botão "Quero me candidatar", que o ROTEIRO não
   lista; mantive o botão do kit, troquei o `sub`. O QA decide.
10. **`check` acusa `line_unread` em 18 grupos de legenda** (3 palavras por < 1,05 s, fala a 2,6 palavras/s) e safe
    zone no topo para o YouTube Shorts mesmo com componentes em y ≥ 250 (a faixa 170-640 do design system é mais
    alta que a safe zone do `check`). Contraste < 3:1 em 2 legendas sobre a mão clara e no `sub` cinza do CTA.
11. **Loudness do draft: -19,5 LUFS** (sem master). A masterização a -14 está no `som/SOM.md` para depois do QA.
12. Modelo diz `material/transcricoes/{b}.json` e `build/rostos.json`, mas `rostos.py` grava pelo nome do link no
    material; com `--trechos` funcionou bem (chave = id do corte).
13. CLI 0.9.66 com 0.9.96 disponível (`_meta.updateNotice`); 5 skills do HyperFrames desatualizadas/faltando.

## Pendências para o QA
- Re-transcrever o render nas emendas 06a|06b, 07a|07b e nos 4 fins com 20 ms de folga.
- Conferir o desfoque do transmissor em movimento (folha `build/marcas-recortes.jpg`; snapshots em `build/snap1-3`).
- Escuta humana dos SFX e da música (o `video-som` não ouviu).

# Notas do teste do plugin · qa-de-video (QA da versão A, 3 voltas) · 26/11/2026

## Atritos
1. **`python3 -I -m intervenha_ds.mix` não roda** (SOM.md, mix.md, docstring do mix.py): `-I` tira o cwd do
   `sys.path` e dá `No module named 'intervenha_ds'`. Funciona sem `-I`. Corrigir o comando nos 3 lugares
   (ou `python3 -I -c "import sys; sys.path.insert(0, '<scripts>'); ..."`).
2. **`mix.masterizar` com TP -1 entrega -0,6 dBTP** (linear=true + overshoot do AAC). Precisou de `tp=-2.0`
   para medir -1,1. O alvo do loudnorm deveria ficar ~1 dB abaixo do TP exigido, ou o `mix` re-medir e repetir.
3. **`transcrever.py` pula arquivo com JSON já existente** ("já existe qa/final.json") e não avisa de forma que o
   QA perceba: na 2ª volta o `qa_auto` mediu a transcrição velha. Precisa de `--forcar` ou comparar mtime.
4. **`cta.cta` faz dip to black**: `#cta-bg` entra de opacity 0 depois que o último vídeo acaba (40,53-40,75 s
   quase preto no draft). Corrigido no gerar.py com um fundo desfocado sem escurecer por baixo; a lib deveria
   nascer com o fundo em opacity 1 e animar só o `brightness`. Cuidado: o `final.jpg` não tem o desfoque
   rastreado; usar o quadro nítido por baixo expôs o logo do transmissor (volta 2).
5. **Botão do CTA Coral + branco = 2,8:1**, e `tokens.py` diz que Caneta é a cor do botão. Alinhar a lib ao token.
6. **`check` x design system:** a safe zone de base do `check` (TikTok/IG/Shorts) acusa toda legenda em
   y 1240-1400, que é a faixa oficial do DS (`LEG_TOPO_MIN/MAX`, `SAFE_BASE 1500`). E o topo do YouTube Shorts
   acusa a faixa de componentes (y >= 250). O QA julga caso a caso; o DS deveria declarar `data-layout-allow-safe-zone`
   nas legendas ou documentar a divergência.
7. **`line_unread` é falso positivo para legenda palavra a palavra** sincronizada com a fala (2,6 palavras/s):
   18 avisos sem ação possível. O DS deveria marcar a legenda literal como exceção.
8. **Contraste do `check` ignora `text-shadow`**: "pode dar" segue 2,41:1 mesmo com sombra de contato reforçada.
9. **qa_auto:** `replace "para a" x "pra"` virou achado "alto" numa volta e sumiu na outra (só variação do Whisper).
   Normalizar pra/para, tá/está antes do diff.
10. **`drawtext` não existe no ffmpeg local**: folhas de contato sem carimbo de tempo.
11. A rubrica não diz como pontuar o que só humano mede (som nunca ouvido, dado de CTA sem fonte): fica um teto
    implícito de ~88-90 sem escuta humana.
12. Punch-in sem corte (2º `<video>` mudo por cima) precisou de código à mão; candidato a `p.punch(t, fator)` na lib.
13. Render looks: 64-69 s. `check --json`: lento (minutos) na 3ª volta.
