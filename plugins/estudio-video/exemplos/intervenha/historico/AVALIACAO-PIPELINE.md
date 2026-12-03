# Avaliação do pipeline de vídeo (nov/2026)

Base para o plugin `intervenha-video`. Cobre o que o Mauro pediu, o que foi executado nos Reels da rodada 1 (FilmCraft, 06/11) e da rodada 2 (HyperFrames, 18/11), o que ficou bom e o que ficou ruim.

## 1. O que o Mauro pediu (em ordem)

1. Auditar ferramentas: HyperFrames Studio, SFX, Figma MCP, ffmpeg, marketingskills e o repositório de skills dele.
2. Analisar referências do TrueNAS: dra.izadorarabelo, dr.rodrigobrandaoneto e joaoalk_. Escrever um plano de handoffs com agentes por etapa e humanos só nas decisões.
3. Reel 1 (Diagnóstico com segurança):
   - Escolheu o gancho 2 ("caso real primeiro") entre 3 opções no Figma.
   - Pediu **legenda igual à da Izadora, sem o "bg branco feio"**.
   - Resultado: "Ficou bom, está no caminho certo, faltam ajustes". Ficou em standby.
4. Rabdomiólise:
   - **Misturou falas de duas tomadas** para formar o gancho (R01 + R17).
   - Pediu **2 avaliações de agentes com skills de copy diferentes** para reestruturar em **no máximo 45 s**.
5. Rabdomiólise v2: pediu para usar a **biblioteca do servidor** e listou três problemas:
   - faltavam **elementos animados e componentes ilustrativos**;
   - o som estava **"dramático"** e devia virar **SFX em alta, mais animados**;
   - **tirar a tela de logo e fechar com CTA**.
6. Trend do GPT: "bora". Não respondeu às perguntas sobre palavrões e voz, então seguimos o padrão recomendado.
7. Preferência de revisão:
   - abrir o projeto no **app desktop do HyperFrames**, não no navegador;
   - propostas visuais **no Figma**, com notas no canvas e um resumo curto no chat.

## 2. O que funcionou (manter)

| Área | Decisão que deu certo | Onde está |
|---|---|---|
| Decisão humana | 3 opções de gancho lado a lado no Figma, com tela 9:16 real e nota de gatilho e risco. O Mauro escolheu em minutos. | Figma `2PN30HL6knDZ2JVS2eU4OJ`, página "05 · Propostas · Reels R2" |
| Roteiro | Duas avaliações independentes (persuasão: copywriting, marketing-psychology, ad-creative; retenção: video, social, conteudo-e-distribuicao), consolidadas em 1 roteiro. | `reel-rabdomiolise/ROTEIRO.md` |
| Legenda | Estilo Izadora em 2 níveis: fala comum em Literata 64 px; palavra-chave gigante (até 150 px, Literata SemiBold, itálico em viradas) com linha curta em Jakarta acima. Sem caixa, sombra suave, entrada por fade com desfoque de 0,22 s. Artigo solto vai junto da palavra grande. | `reel-*/build/gerar.py` |
| Enquadramento | Detecção de rosto (Haar) por corte e transform por corte para pôr o rosto em y≈900. Zoom 1,4/1,52 alternado no jump cut. Legenda no peito, abaixo do queixo. | `reel-rabdomiolise/build/rostos.json` |
| Marca de terceiro | Transmissor de microfone: disco rastreado (template matching) ou zoom que tira a marca da borda. Bordado do hospital: zoom mínimo ou desfoque com máscara elíptica suave (o retângulo ficou feio). | `reel-diagnostico-r2/build/emblema_r2.json`, `reel-trend-gpt/assets/img/*-orig.jpg` |
| Componentes | Cartões animados no espaço acima da cabeça (y 170-640), em Tinta translúcida, texto Papel e acentos Coral/Grifo, sincronizados à palavra: barra de progresso, monitor, cadeia de chips, ECG que se desenha (stroke-dashoffset), check/x, pílulas. | `reel-rabdomiolise/build/componentes.py` |
| CTA | Cartão Papel sobre o último quadro desfocado: frase ligada ao gancho, turma fundadora, 10 vagas, botão Coral pulsando e URL em Caneta. Sem tela de marca. | idem |
| Som | Biblioteca do servidor: Pop Up, Wooshes, Slides, Sinais Sonoros (bipe de monitor), Bass Drop e Riser curto. Cauda cortada a -50 dB e **sync = instante do ataque** medido. Música animada (110-125 bpm) começando num trecho de energia. Mix: highpass 80, acompressor e loudnorm em 2 passes para -14 LUFS. | `reel-rabdomiolise/assets/audio`, `_kit/sfx-servidor-index.json` |
| Verificação | Re-transcrever o render pegou sílaba vazada ("ão" de "então") e "D" cortado no início. `hyperframes check` mais contact sheet de snapshots em cada iteração. | — |
| Ética e clínica | Nome real de pessoa falecida fora; tomada com erro clínico fora (R15, "bicarbonato de cálcio"); tomada para leigo fora; foto de blíster fora (sugere automedicação); colegas fora sem termo de imagem. | `ROTEIRO.md`, `reel-trend-plantao/NOTAS.md` |

## 3. O que ficou ruim (não repetir)

1. **Tela final de marca** ("Tempo é vida / Mentoria…"): o Mauro chamou de logo e mandou tirar. Fechar sempre com CTA direto.
2. **Som "dramático"**: impacto grave, trilha tensa e ticks sintetizados do `_kit`. O kit sintetizado nunca foi ouvido e soa genérico. Usar a biblioteca do servidor.
3. **Vídeo só de cabeça falante e legenda**: faltou ilustração. Todo bloco técnico pede um componente visual.
4. **Legenda com caixa branca**: rejeitada. Na rodada 1 havia painéis chapados (Pele/Carvão/Rubor) na paleta antiga, que também não vale mais.
5. **Paleta errada**: a rodada 1 usava Rubor/Rubi. A vigente é a **paleta de estudo** (Papel `#fdfaf6`, Tinta `#2d2729`, Caneta `#d0303f`, Grifo `#fbd0cb`, Coral `#f4736b`).
6. **Legenda sobre a boca**: a posição fixa falhou porque o rosto muda de altura entre tomadas. Medir o rosto por corte.
7. **Rastreio de marca com template fixo**: falhou na blusa escura (placar < 0,45). Conferir sempre em folha de recortes. Se falhar, resolver por enquadramento.
8. **Preview no navegador** em vez do app desktop.
9. **Bugs que custaram iteração**:
   - CSS com `{{ }}` duplicado fora de f-string;
   - `zsh` não separa `$var` em argumentos (usar `${=var}` ou arrays);
   - `$var:l` em zsh vira modificador (usar `${var}`);
   - `opencv-python-headless` mais novo sem `CascadeClassifier` (fixar 4.10.0.84);
   - caminho NFD no volume do servidor quebra o `soundfile` (pasta "Notificação");
   - `npx hyperframes` barrado pela permissão (a CLI já vem no Studio).
10. **Cortes na palavra do Whisper**: o Whisper estica palavras sobre pausas e corta sílabas. A entrada do corte precisa de margem ou de vale de energia, conferidos re-transcrevendo.
11. **Perguntas sem resposta travam**: palavrões e voz no GPT ficaram dias sem decisão. Seguir o padrão recomendado e marcar como "decidido por padrão".
12. **Transcrição lenta**: o `openai-whisper` rodou em CPU. O modelo local é o **faster-whisper large-v3-turbo**, já em cache (`~/.cache/huggingface/hub`, `deepdml/faster-whisper-large-v3-turbo-ct2` e `mobiuslabsgmbh/...`), via `uv run --with faster-whisper`.
13. **Sons e música nunca ouvidos por humano**: escolhidos por nome e medida. O QA precisa pedir escuta explícita.

## 4. Ferramentas (estado em 25/11)

| Ferramenta | Como chamar |
|---|---|
| HyperFrames CLI | `"$HOME/Library/Application Support/HyperFrames/runtimes/cli/node" ".../cli/hyperframes.mjs" <cmd>` (lint, check --json, snapshot --at, render --quality looks, open .) |
| Transcrição | `uv run --no-project --with faster-whisper python …` com `large-v3-turbo` (CTranslate2), `word_timestamps=True`, `language="pt"` |
| Download de referência | `uvx yt-dlp <url>` (versão 2026.11.23 ok) |
| ffmpeg | `/opt/homebrew/bin/ffmpeg` 9.0.2 (scene detect, contact sheet, ebur128, loudnorm) |
| Áudio | `videos/_kit/.venv-audio` (librosa, pyloudnorm, pedalboard, soundfile) |
| Visão | `uv run --with "opencv-python-headless==4.10.0.84" --with "numpy<2.3"` (Haar, template matching); `--with pillow` (desfoque com máscara) |
| Figma | MCP do Figma, arquivo `2PN30HL6knDZ2JVS2eU4OJ` (variáveis da paleta de estudo e estilos de texto) |
| Biblioteca | `/Volumes/Khard/backupkhard/backup/Server/Project` (Audio/SFX, Audio/Musicas, Artlist Library, Fontes, PNG) |
| Voz e copy | skill `intervenha-voz`, agente `intervenha-copy` |

## 5. Pendências de publicação (valem para todo vídeo)

- Revisão clínica da Dra. Stéphanie.
- CRM-DF e RQE na peça pública (`web/docs/PENDENCIAS.md`).
- Escuta humana do mix.
