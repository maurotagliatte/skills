# Pipeline dos Reels: auditoria, referências e handoffs

Data: 2026-11-18. Escopo: os 3 Reels da rodada 2 (re-edição com as referências do TrueNAS). Nada foi produzido; isto é só o plano.

## 1. Auditoria de ferramentas

| Ferramenta | Estado | O que falta / como resolver |
|---|---|---|
| ffmpeg / ffprobe | ✅ 9.0.2 (`/opt/homebrew/bin`) | — |
| HyperFrames Studio (app) | ✅ `HyperFrames.app` 0.1.0 aberto, porta local 54165, projeto "Untitled" | — |
| HyperFrames CLI | ✅ embutido no Studio (0.9.64): `~/Library/Application Support/HyperFrames/runtimes/cli/node .../hyperframes.mjs`. `doctor` ok (ffmpeg, Chrome, Docker) | Nada a instalar. Os agentes chamam por esse caminho. Opcional: `hyperframes skills update` (5 skills desatualizadas). |
| Transcrição (Whisper) | ✅ via `uvx --from openai-whisper whisper` (CPU, lento: ~1x tempo real no `small`) | Opcional: `uv tool install mlx-whisper` para rodar na GPU do Mac. `hyperframes transcribe` também serve depois do CLI. |
| Análise de áudio | ✅ `videos/_kit/.venv-audio` com librosa 1.0.1, pyloudnorm, pedalboard, soundfile | Para beats, onsets, loudness, EQ/compressão local. |
| SFX | ⚠️ só o kit sintetizado em `videos/_kit/sfx` (18 sons + 3 trilhas), medido mas **nunca ouvido** | Para timbre "de mercado": Freesound/OpenVerse API (precisa chave gratuita) ou mais síntese local com pedalboard. Magnific fora. Decisão do Mauro: ouvir o kit e dizer se basta. |
| Figma MCP | ✅ autenticado (plano pro, seat Full). Brand guide `2PN30HL6knDZ2JVS2eU4OJ` | — |
| FilmCraft (editor da rodada 1) | ✅ `~/code/Kraft/filmcraft` | Decidir se a rodada 2 fica no FilmCraft ou migra para HyperFrames (recomendo HyperFrames: Studio visual para o Mauro revisar a timeline). |
| marketingskills | ✅ instaladas (`copywriting`, `marketing-psychology`, `social`, `video`, `ad-creative`, `content-strategy`…), mais `conteudo-e-distribuicao` e `direcao-de-arte` | — |
| Repo `maurotagliatte/skills` | ✅ clonado em `~/code/skills` (último commit há 3 semanas) | `git pull` antes de usar. |
| Skill `video-pipeline` | ✅ listada (briefing → 5 roteiros + storyboard no Figma → vídeos → QA 0-100, só >90 vai a humano) | Usar como espinha do fluxo abaixo. |
| Fontes | ✅ Literata e Plus Jakarta Sans em `~/Library/Fonts` | — |

## 2. Material de cada vídeo

| Reel | Brutos | Rodada 1 (FilmCraft, QA interno ok, nunca ouvido) |
|---|---|---|
| A. Diagnóstico com segurança ("feeling") | `Video - Diagnostico com seguranca/` 6 clipes, 118 s, vertical 576x1024 | `videos/reel-feeling-medico` (74,9 s) |
| B. Insuficiência respiratória (sulfato de magnésio) | `Video - Insuficiencia respiratória/` 4 clipes, 334 s, vertical 576x1024 | `videos/reel-sulfato-de-magnesio` (89,5 s) |
| C. Trend da IA ("roast" do ChatGPT) | `Video - Trend Chat Feedback/` 5 clipes de 6-7 s + 10 fotos | Material: 10 fotos + 5 selfies de bastidor, sem fala. `videos/reel-trend-plantao` usou outro texto ("eu x eu"). O texto novo é o roast do chat compartilhado (salvo em `videos/_refs-truenas/trend-roast.txt`). |

O roast tem 420 palavras (~3 min lido). Para a trend (15-25 s), o roteirista corta para 4-5 piadas; as mais fortes para o público são o café com critérios de inclusão, a licitação/PDF, a IA como residente e a taquicardia sem foco.

Fora do escopo, mas na pasta: `video rabdomiolise/` (19 clipes, 13/11) ainda não tem reel.

Atenção: os brutos são verticais, mas em 576x1024 (o WhatsApp comprimiu). Em 1080x1920 eles ficam ampliados ~1,9x. Se existirem os originais do celular, vale trocar antes do render final.

## 3. O que as referências ensinam (`videos/_refs-truenas/`)

| | dra.izadorarabelo (47 s) | dr.rodrigobrandaoneto (117 s) | joaoalk_ (105 s) |
|---|---|---|---|
| Formato | Estúdio, take limpo, B-roll em "cartão" arredondado sobre fundo claro | Corte de podcast | Selfie de celular, take único |
| Cortes | ~1 a cada 5 s + inserts de B-roll | 26 cortes, ~1 a cada 4,5 s, com punch-in | 3 cortes no vídeo todo; o ritmo vem só da legenda |
| Gancho (0-3 s) | Frase de dor dita para a câmera, legenda já no 1º quadro, palavra-chave gigante em serif | Frase-tese ("mentor é cuidar de pessoas") com recortes de jornal colados | B-roll de impacto (caso real) com título serif enorme "Choque Anafilático", antes de aparecer o médico |
| Legenda | 1-3 palavras por vez no peito; palavra-chave enorme em serif com brilho; resto pequeno | CAIXA ALTA sans branca, 2-3 palavras; palavra-chave em serif itálica sobre caixa vinho | Sans branca em linha única; palavra-chave com marca-texto roxo |
| Elementos | Troca de cenário via B-roll emocional | Colagem de papel rasgado + manchete no fim | Lower-third fixo com nome **e RQE**; CTA final "comente E24" (palavra-chave nos comentários) |
| Serve para | A (tom acolhedor, autoridade calma) | B (podcast/explicação longa, palavra-chave na cor Caneta) | B e A (gancho com caso real; RQE na tela; CTA por comentário) |

Medidas da fala (Whisper `small`, em `_refs-truenas/transcricoes/`): Rodrigo 175 palavras/min, Izadora 159, João 131. Nas três a fala começa no quadro 0, sem vinheta.

Padrões que valem copiar:
- **Loop:** o Rodrigo abre com a frase que fecha o vídeo ("mentor é cuidar de pessoas, e médico cuida de pessoas"). Quem chega ao fim reassiste o começo sem perceber.
- **Gancho de dor em lista:** a Izadora abre com "alguns incômodos não aparecem em fotos" e enumera 3 situações concretas em 6 s.
- **Gancho de caso real:** o João abre com o som e a imagem do caso (anafilaxia), e só depois aparece explicando. Para nós: B-roll de sala vermelha sem paciente identificável, ou a frase do caso na tela.

Tradução para a nossa paleta de estudo: legenda em Tinta sobre Papel ou branca sobre vídeo; palavra-chave em serif itálica (Literata) com **marca-texto Coral/Grifo**, que é o equivalente direto das referências 2 e 3; Caneta (#d0303f) só para 1-2 palavras-tese por vídeo.

Gatilhos mentais a manter: dor/medo de ser exposto no gancho, identificação (par para par), autoridade (caso real + RQE na tela), curiosidade (pergunta aberta até a virada), escassez só no CTA (turma de 10).

## 4. Especialistas (agentes) e handoffs

Ordem por vídeo. Cada etapa grava sua saída na pasta do reel; a próxima só lê arquivos, nunca o chat.

| # | Agente | Entrada | Saída | Skills/ferramentas |
|---|---|---|---|---|
| 1 | **Ingestão** | brutos originais | `footage/` normalizado 30 fps, `transcricao.json` palavra a palavra, `faces.json` | ffmpeg, whisper, `hyperframes transcribe` |
| 2 | **Analista de referência** | `_refs-truenas/` + este doc | `ref-spec.json` por vídeo (ritmo-alvo, estilo de legenda, regras de gancho) | ffmpeg scene detect |
| 3 | **Roteirista** | transcrição, `BRIEF.md`, wiki, ref-spec | 3 opções de gancho + 1 roteiro de corte (EDL em texto) por opção | `copywriting`, `marketing-psychology`, `social` |
| ⏸ | **Mauro escolhe o gancho/roteiro** | 3 opções lado a lado no Figma | 1 escolhida (+ comentários) | |
| 4 | **Diretor de arte** | roteiro escolhido, brand guide Figma | storyboard no Figma (página "Propostas · Reels R2"): quadro-chave por bloco, estilo de legenda, cards | Figma MCP, `direcao-de-arte` |
| ⏸ | **Mauro aprova o storyboard** | frames no Figma | ok / ajustes no canvas | |
| 5 | **Editor** | EDL, storyboard, footage | projeto HyperFrames com cortes, punch-ins, B-roll e legenda | `hyperframes-cli` (`timeline`, `check`, `snapshot`) |
| 6 | **Motion/legenda** | projeto + `palavras.json` | composições de legenda e cards na paleta de estudo | HyperFrames |
| 7 | **Sound designer** | timeline fechada | mapa de SFX + trilha, mix a -14 LUFS, `som.json` | kit `_kit/sfx`, librosa/pyloudnorm/pedalboard, `normalize-audio` |
| 8 | **QA** | render `draft` | nota 0-100 (gancho, ritmo, legibilidade, marca, áudio, compliance); <90 volta para 5-7 com lista objetiva | `hyperframes check`, snapshots, re-transcrição do render |
| ⏸ | **Mauro revisa no Studio** | preview no HyperFrames (só se ≥90) | ajustes ou aprovação | |
| ⏸ | **Dra. Stéphanie revisa conteúdo clínico** | render `looks` | ok clínico + CRM-DF/RQE | |
| 9 | **Finalização** | aprovado | `renders/final.mp4` `delivery`, capa, legenda do post + CTA | `social`, `copywriting` |

Paralelismo: A e B correm juntos da etapa 1 à 8. C depende de decisão de tom (abaixo) antes da etapa 3.

## 5. Decisões que só o Mauro (ou a Dra.) toma

1. **Editor da rodada 2:** HyperFrames (recomendo) ou continuar no FilmCraft.
2. **Brutos originais** em resolução do celular: existem? Sem eles, o recorte 9:16 fica com baixa nitidez.
3. **Trend da IA: nível de palavrão.** O roast tem "porra", "caralho", "vai tomar no cu", "vai se foder". Opções: manter (fiel à trend), bipar/riscar na tela (mantém o humor e protege a marca médica), ou suavizar o texto. Recomendo bipar com tarja Coral: mantém o gatilho de identificação e evita atrito com o CFM.
4. **Trend da IA: voz e exposição.** O material são 10 fotos e 5 selfies de bastidor do plantão, sem fala. Escolher: texto na tela em formato de chat (como a rodada 1), voz da Dra. lendo (precisa gravar) ou TTS. Confirmar que ela topa o roast publicado com o nome dela, e que colegas nas fotos de equipe autorizam (na rodada 1 já saiu uma foto por mostrar emblema do hospital).
5. **SFX:** ouvir o kit sintetizado e dizer se basta, ou criar uma chave gratuita do Freesound para o sound designer buscar sons reais.
6. **CRM-DF e RQE** na tela (lower-third como na ref. 3): pendente em `web/docs/PENDENCIAS.md`, obrigatório para publicar.
7. **CTA:** link na bio ou palavra-chave nos comentários ("comente PLANTÃO"), como a ref. 3.
