# Técnicas de edição (versões de um mesmo roteiro)

Uma técnica muda a *forma* do Reel sem mudar as falas. Use para gerar versões A/B de um roteiro aprovado. A
especificação completa (CSS, GSAP, cadeia de áudio, SFX, referências e medidas) fica em
`videos/_refs-edicao/TECNICAS.md`; aqui fica o resumo que decide e o que não pode faltar.

| id | Técnica | Quando usar | Valor medido | Risco |
|---|---|---|---|---|
| `impacto-direto` | frase-tese + palavra-chave gigante no quadro 0 (padrão) | sempre que houver tese numa tomada | 1º evento em 0,8-1,7 s; prova visual até 1,6 s (Doctor Mike) | nenhum novo |
| `radio-pb` | 0 → T (2-4 s) em P&B com voz de rádio; em T glitch + flash + cor + voz cheia + música | corte "erro comum" / "antes × agora": o antes é a pergunta, o depois é a tese | cor entra em corte seco e satura em ~0,5 s (WMT-TV); rádio = -12 dB < 250 Hz e -23 dB > 4 kHz vs. banda 300-3400 | voz abafada parecer defeito: cama de estática no quadro 0 e legenda legível |
| `manchete-capitulos` | título de manchete fixo no topo, vídeo em cartão, chip "1/3" por capítulo, legenda reescrita | listas ("3 coisas que...") e conteúdo de estudo para salvar | título fixo o vídeo inteiro, evento a cada ~2,1 s (Aspire) | legenda reescrita é texto nosso: vai para "Para o revisor validar" |

## Regras que valem para as três
- Só falas reais dela no áudio; técnica nenhuma justifica inventar ou reordenar o sentido clínico.
- A virada do `radio-pb` e a troca de capítulo da `manchete-capitulos` caem **em limite de tomada**, nunca no meio
  de palavra; registre o instante na EDL (`destaque` = "virada" ou "capitulo:N").
- Áudio da `radio-pb`: cadeia do ffmpeg (passa-alta 300 Hz ×2, passa-baixa 3400 Hz ×2, +6 dB em 1,7 kHz,
  `asoftclip` atan, `acrusher` 9 bits mix .3, compressor 6:1, cama "Rádio Ruim" a -26 dB). Renderize à parte em
  `assets/audio/voz_radio.wav` e silencie o clipe de abertura. Não masterize o trecho separado.
- SFX desta família: `Atmosferas/Eletricidade` (Glitch #3/#5, Estática #1) e `Objetos/Comunicação & Interferência`
  (Rádio Ruim, Sinal Ruim, Pegando Telefone). Escutar antes; nada de impacto grave.
- Medir cada versão no QA como qualquer Reel (ritmo, 1ª palavra, LUFS) e comparar no KPI de 3 s.
