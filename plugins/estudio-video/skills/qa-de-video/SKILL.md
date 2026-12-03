---
name: qa-de-video
description: QA de vídeos curtos - nota 0-100 por rubrica (gancho em 0-3 s, ritmo sem trecho > 3 s parado, legenda fora do rosto, marcas cobertas, componentes sincronizados, CTA, -14 LUFS, duração máxima, ética e clínica), re-transcrição do render com faster-whisper para achar sílaba cortada ou vazada, conferência da cadeia de perguntas linha por linha, crítico implacável (5 pontos fracos) e lista objetiva para o editor quando a nota fica abaixo de 90. Use sempre que um render, draft ou index.html de vídeo curto do projeto precisar ser avaliado, aprovado, pontuado ou revisado antes de ir ao aprovador ou ao revisor, mesmo que o pedido seja só "ficou bom?".
---

# QA de vídeo

Entrada: pasta do Reel (`index.html`, `build/timeline.json`, `roteiro/ROTEIRO.md`, `classificacao.json`, `DECISOES.md`) e o render
(`renders/draft.mp4` ou `final.mp4`). Saída: `qa/QA.md` (nota, rubrica, lista para o editor, pendências humanas)
e `qa/QA-auto.json`.

## Passos
1. **Re-transcrever o render** (o que pegou o "ão" vazado de "então" e o "D" cortado):
   ```bash
   HF_HUB_OFFLINE=1 uv run --no-project --with faster-whisper python -I <ingestao>/scripts/transcrever.py qa/ renders/draft.mp4 --forcar
   ```
   Grava `qa/<nome do render>.json` (`qa/draft.json`, `qa/final.json`). Sem `--forcar` ele só refaz se o render for
   mais novo que o JSON; se imprimir "AVISO: pulado", a transcrição é velha.
2. **Parte automática** (inclui re-ganchos a cada 10-15 s e elementos fixos da série): `python3 -I scripts/qa_auto.py <reel> renders/draft.mp4 qa/draft.json`
   O 3º argumento é a **re-transcrição** (entrada, a do passo 1), não a saída; a saída é sempre `qa/QA-auto.json`.
   (duração, maior trecho sem mudança, gancho, legenda x rosto, som solto, loudness, fala do roteiro x render,
   CTA x `classificacao.json`: venda em vídeo de topo = bloqueio, CTA sem a ação do objetivo = alto).
3. **Olhar:** `check --json` e `snapshot --at` em cada corte e em cada componente (CLI embutida do Studio; ver a
   skill `producao-de-video`). Leia as PNG: legenda na boca? marca visível? componente sobre o rosto? CTA legível?
   O objeto na mão (transmissor de microfone) visível NÃO é achado por padrão; blur/disco nele sem pedido do aprovador
   em `DECISOES.md` é achado. Evento: o conceito visual foi aplicado (Black Friday = `carimbo_promo` no CTA)?
4. **Cadeia de perguntas, linha por linha:** para cada linha do `ROTEIRO.md`, a linha responde a anterior? abre a
   próxima? Linha que não faz nenhum dos dois é candidata a corte; diga qual e quanto tempo economiza.
5. **Crítico implacável:** os 5 maiores pontos fracos do vídeo e o que pode fazê-lo falhar (gancho que não prende
   sem som, promessa que o meio não cumpre, termo que o público não entende, CTA desligado do gancho, risco de
   CFM…). Sem elogio nesta seção.
6. **Nota** pela rubrica (`references/rubrica.md`). Bloqueio zera a aprovação independentemente da nota.
7. **Se < 90:** lista objetiva para o editor (e para o som/storytelling se for o caso): `[tempo] problema →
   correção concreta`, em ordem de impacto. Volta ao editor; no máximo 3 voltas antes de levar ao aprovador com as
   pendências explícitas.
8. **Sempre** listar no fim, mesmo com nota ≥ 90:
   - **Escuta humana:** mix, SFX e música (nunca ouvidos por humano), em fone e em alto-falante de celular.
   - **Revisão de conteúdo do revisor** (`pessoas.revisor`, se houver): cada afirmação técnica, simplificação e
     grafia de termo; registros profissionais exigidos pelo nicho (`regras.md`)
     na peça.
   - Decisões tomadas "por padrão" que o aprovador ainda pode mudar.

## QA.md (formato)
```
# QA · reel-<slug> · <data> · draft N
Nota: NN/100 (aprovado | volta ao editor | bloqueado: motivo)
| Critério | Peso | Nota | Evidência |
## Cadeia de perguntas (linha por linha)
## Crítico implacável (5 pontos fracos)
## Para o editor (se < 90)
## Pendências humanas (escuta, revisão de conteúdo, decisões por padrão)
```
