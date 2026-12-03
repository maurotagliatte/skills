# Exemplo: Intervenha

Configuração real do `estudio-video` para a Intervenha. Para usar no repositório da Intervenha, copie esta pasta para
`<raiz do repositório>/.estudio-video/` (só `projeto.json`, `regras.md`, `ERROS.md`, `fontes/` e `elementos/` são
lidos; o resto é referência) e ponha as fontes em `fontes/`.

| Arquivo | O que é |
|---|---|
| `projeto.json` | paleta de estudo, Literata + Plus Jakarta Sans, CTA (turma fundadora), pessoas, biblioteca de som do Mac, Figma |
| `regras.md` | voz, legenda, ética médica (CFM, CRM-DF/RQE), revisão e ambiente |
| `elementos/` | a central de elementos exportada do Figma (Base e série Black Friday 2026) |
| `scripts/montar_svg_elementos.py` | o script que montou os SVGs da série Black Friday (caminhos do Mac) |
| `figma-motion/` | rota Figma Motion: `montar_base.py` e `compose.py` |
| `historico/` | avaliação do pipeline, ciclo de KPI, notas dos testes e um Reel real (`reel-bf-b/`, feito com a v1.2.0: importa `intervenha_ds`, que hoje é `estudio_ds`) |
| `referencias-originais/` | as referências da v1.2.0 que tinham a marca dentro (tokens, legenda, marcas, SFX, central, ética, matriz) |
