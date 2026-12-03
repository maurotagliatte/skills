---
name: ingestao
description: Ingestão dos brutos de um vídeo curto - inventário ordenado pela data de criação com links simbólicos (sem mover originais), ffprobe (rotação, resolução, fps), transcrição local com faster-whisper large-v3-turbo palavra a palavra, áudio e contact sheets, rosto por clipe (Haar), riscos de imagem e classificação das tomadas, saindo material/INVENTARIO.md e material.json. Use sempre que chegar uma pasta de vídeos/fotos gravados para um vídeo, ou quando for preciso transcrever, organizar, conferir ou medir rosto em brutos, mesmo que o pedido só diga "olha esse material" ou "transcreve".
---

# Ingestão de brutos

Saída em `<videos>/reel-<slug>/material/`. Os originais nunca são movidos nem alterados.
`S` = pasta `scripts/` desta skill (o caminho aparece ao carregar a skill: `<plugin>/skills/ingestao/scripts`).

## Passos
1. **Inventário** (stdlib): `python3 -I $S/inventario.py "<pasta de brutos>" <reel>/material`
   - data: mdls → creation_time do ffprobe → EXIF → mtime; arquivo do WhatsApp usa a data do nome (o mdls vira a
     hora do download). Links `material/brutos/NN_data_nome`; ids `R01…` (vídeo) e `F02…` (foto).
   - ffprobe: duração, resolução já girada, rotação, fps, VFR, áudio; acusa arquivo duplicado (tamanho + duração +
     hash parcial do meio e do fim; "X 2.mov" é a cópia, "X.mov" o original).
   - Pasta no iCloud: o script para e lista os arquivos ainda não baixados ("dataless" em `ls -lO`). Baixe antes com
     `brctl download "<arquivo>"` (ou Finder > Baixar Agora) e avise o orquestrador; pode levar vários minutos.
2. **Áudio e folhas** (stdlib + ffmpeg): `python3 -I $S/extrair.py <reel>/material`
   → `audio/<id>.wav` (mono 16 kHz), `sheets/<id>.jpg` + `<id>.tempos.json`, `sheets/fotos.jpg`.
3. **Transcrição** (pode rodar em paralelo com o passo 4):
   ```bash
   HF_HUB_OFFLINE=1 uv run --no-project --with faster-whisper python -I $S/transcrever.py <reel>/material/transcricoes <reel>/material/audio/*.wav
   ```
   large-v3-turbo (`deepdml/faster-whisper-large-v3-turbo-ct2`, int8); no Mac (MPS) ~27 s para 4,5 min, na nuvem (CPU)
   bem mais: transcreva só os brutos que interessam. O script passa o
   áudio como array (o PyAV quebra com caminho). `HF_HUB_OFFLINE=1` garante que usa o cache (na 1ª vez, sem ele, para baixar o modelo).
4. **Rosto por clipe**:
   ```bash
   uv run --no-project --with "opencv-python-headless==4.10.0.84" --with "numpy<2.3" python -I $S/rostos.py <reel>/material/rostos.json --material <reel>/material
   ```
   `--material` lê o inventário (vídeos sem duplicatas, .mov ou .mp4). Coordenadas no espaço 1080x1920. `desvio_cy` alto = o rosto anda: o editor mede de novo por corte (`--trechos`).
5. **Juntar**: `python3 -I $S/montar_material.py <reel>/material` → `material.json` + esqueleto do `INVENTARIO.md`.
6. **Julgamento (você)**, olhando cada folha e lendo cada fala:
   - **Riscos de imagem:** marca de terceiro (bordado da empresa, logo em roupa ou tela, marca/foto no fundo como a
     geladeira), pessoa sem termo de imagem, crachá, tela ou documento com dado pessoal, e os riscos do nicho do
     `.estudio-video/regras.md` (ex. saúde: paciente, remédio/blíster, prontuário). Diga o
     clipe, o tempo (pelo `.tempos.json`) e a solução provável (cortar, zoom, desfoque de fundo).
     **Objeto na mão (transmissor de microfone) não é risco a cobrir** por padrão (o blur rastreado "parece
     esconder" algo); anote onde aparece só para o caso de o aprovador pedir.
   - **Classificação provável** (para a etapa 1b): funil · tipo(s) · objetivo · evento em palavras-chave, uma
     linha no `INVENTARIO.md` (skill `classificacao`). O storytelling decide e grava o `classificacao.json`.
   - **Classe da tomada:** gancho, caso, mecanismo, conduta, virada, CTA, repetida (aponte a melhor versão),
     descartar (erro de conteúdo, fala para o público errado, nome de pessoa real falecida, tropeço).
   - **Falas para conferir:** termos técnicos que o Whisper errou (`palavras_duvidosas`), possível erro de conteúdo
     (ex. saúde: "bicarbonato de cálcio" no lugar de "gluconato"), afirmação que precisa do revisor.
   Preencha `classe`, `riscos` e `notas` em `material.json` e escreva o `INVENTARIO.md` final.

## INVENTARIO.md (formato)
Tabela por clipe (id, data, duração, resolução/rotação/fps, áudio, rosto, classe, riscos, início da fala), depois
"Riscos de imagem", "Tomadas por classe" (com a melhor de cada repetida), "Falas para conferir" e
"Observações para o storytelling" (os 3-5 trechos mais fortes, com bruto e tempo).

## Atenção
- Brutos do WhatsApp vêm em 576x1024 (comprimidos). Se existirem os originais do celular, diga no inventário:
  em 1080x1920 a imagem fica ~1,9x ampliada.
- Vídeo sem áudio não vai para a transcrição; foto não tem rosto medido.
