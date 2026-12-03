# Marcas de terceiros e riscos de imagem

O que já apareceu num projeto real: transmissor de microfone com marca (na mão e na gola/peito), bordado da empresa na
manga, logo de app (ícone de um chatbot numa trend), fotos de família na geladeira (fundo), colegas sem termo de
imagem, produto/remédio (ex.: blíster, que sugere automedicação). Riscos do nicho: `regras.md` do projeto.

## Objeto na mão (transmissor de microfone): NÃO cobrir por padrão
O desfoque rastreado num transmissor que se move com a mão chamou mais atenção do que a marca ("parece que está
querendo esconder a unha dela", 26/11/2026). Regra (`marcas.cobrir_objeto_na_mao` no projeto.json):
- **Padrão:** transmissor na mão (ou preso à roupa) fica visível. Sem disco, sem desfoque. O QA não penaliza.
- `marcas.disco_rastreado` e `marcas.desfoque_rastreado` só desenham com `pedido=True`; sem isso avisam e devolvem
  None (`tokens.COBRIR_TRANSMISSOR`, do projeto.json). Use `pedido=True` só quando o aprovador pedir, registrado em `DECISOES.md`.
- Um zoom de enquadramento que já seria usado por outro motivo pode tirá-lo da borda; não aumente o zoom só por ele.
- **Desfoque de fundo continua:** fotos de família na geladeira, logo parado no cenário → `desfoque_fixo` (item 4).

## Ordem de solução (bordado, logo em roupa ou tela, marca de fundo; e o transmissor quando o aprovador pedir)
1. **Cortar a tomada** se o risco é pessoa sem autorização (colega, cliente, paciente) ou produto sensível. Não há cobertura que resolva.
2. **Enquadramento.** `enquadramento.zoom_minimo_para_tirar(y_da_marca, rosto)` devolve a menor escala que empurra
   a marca para fora da base. Acima de 1,7 a footage 576x1024 fica mole: passe para o 3. Bordado na manga: escala
   mínima 1,2-1,32 tira da borda lateral.
3. **Rastreio.** Dois modos em `scripts/rastrear_marca.py` (OpenCV fixado):
   ```bash
   UV=(uv run --no-project --with "opencv-python-headless==4.10.0.84" --with "numpy<2.3" python -I)
   # marca parada (bordado, logo na roupa), um trecho por vez, molde do 1º quadro:
   "${UV[@]}" <design-system>/scripts/rastrear_marca.py fixo assets/footage/R01.mp4 0.00 6.14 300 1500 20 build/marca-01.json
   # objeto NA MÃO (transmissor que gira), todos os cortes da EDL: cor HSV + molde adaptativo
   "${UV[@]}" <design-system>/scripts/rastrear_marca.py edl . [--hsv 18,110,140,38,255,255] [--zona 900,700]
   ```
   O modo fixo achou 3-25% dos quadros do transmissor na mão; o modo edl, 100% (reel-gravacao-2611, bf-b, bf-c).
   Desde 26/11 o modo edl só roda se o aprovador pedir a cobertura do transmissor.
   Abra a folha (`build/marca-01-recortes.jpg` ou `build/marcas-recortes.jpg`, 1 linha por corte): o objeto
   precisa estar no círculo de todos os recortes. No modo edl o ponto fica na COR (etiqueta amarela): passe
   `desloc=(-45, -30)` para o centro do corpo do transmissor.
   - **Disco** (`marcas.disco_rastreado`, cor do tecido) só com placar ≥ 0,45 no modo fixo. Sobre a mão fica estranho.
   - **Desfoque elíptico rastreado** (`marcas.desfoque_rastreado(..., largura, altura, blur=24, desloc=, pedido=True)`):
     o que cobriu o transmissor nos 3 Reels Black Friday e foi REPROVADO pelo aprovador (só com pedido dele). Tamanho ~330x300 × escala; o miolo opaco é ~73% da meia-largura, então meça.
     Corte em que a mão entra rápido: elipse maior; transmissor colado na boca: menor (não come o lábio).
4. **Desfoque elíptico fixo** (`marcas.desfoque_fixo`) para marca de FUNDO que só aparece quando o celular inclina
   (geladeira com fotos no bf-b). Meça a região nos quadros BRUTOS com o enquadramento aplicado (ffmpeg scale+crop) em
   todos os cortes vizinhos do mesmo bruto: ela some de um corte e volta no outro. Elipse do tamanho da coisa (a
   grande encostava na bochecha). Em foto: `desfocar_elipse` (Pillow), guardando `*-orig.jpg`. Retângulo nunca.
5. **Still do CTA:** o `final.jpg` não tem o desfoque rastreado. O `cta.cta` já mostra o fundo desfocado desde o 1º
   quadro; nunca ponha o still nítido por baixo (o logo apareceu na volta 2 do reel-gravacao-2611).

## Conferir
Snapshot em 3 instantes de cada corte coberto (`snapshot --at`) e olhar o recorte ampliado (`--zoom`). Registre
em `DECISOES.md` o que foi coberto e como.
