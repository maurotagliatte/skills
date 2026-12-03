# Ciclo de aprendizado dos Reels

Lido pelo `storytelling` no começo de cada vídeo novo. Registro: `videos/kpis/videos.csv`.
Ainda não há nenhum número publicado. Tudo abaixo é **hipótese e previsão**, não dado.

## Semana Black Friday 2026 (26/11 a 04/12)

### Situação em 26/11
| id no CSV | Pasta | Motivação | Gancho (padrão) | Técnica de edição | Duração | Status |
|---|---|---|---|---|---|---|
| `reel-bf-a-medo` | `videos/reel-gravacao-2611` | fuga do medo | `resultado-ruim-primeiro` (G1; ainda não está em `padroes.md`) | frase de impacto: tarja "INFARTO x dor muscular" no quadro 0, legenda literal | 43,73 s | pronto, não publicado. QA 87/100 |
| `reel-bf-b-plantao` | `videos/reel-bf-b-plantao` | identificação | `inimigo-comum` (G2) | rádio P&B → cor na linha 02 | 43,77 s | pronto, não publicado. QA em curso; mix com TP -0,4 dBTP, fora do alvo |
| `reel-bf-c-estudo` | `videos/reel-bf-c-estudo` | estudo | `motivacao-explicita` (G3) | manchete fixa com capítulos 1 · 2, legenda reescrita | 44,37 s | pronto, não publicado. QA em curso; trecho parado de 3,5 s em 9,0-12,5 s |

As três saem do mesmo material. A e C tratam do mesmo tema (prontuário e descrição da dor); B trata de passagem de plantão.

**Antes de publicar qualquer uma:** revisão clínica da Dra. (as listas estão no fim de cada `ROTEIRO.md`).
Confirmar também se "turma fundadora · 10 vagas" é verdade em 27/11; se não for, a linha sai do cartão.
Fechar o QA de B e C e refazer o mix de B (TP ≤ -1). Nenhuma das três chegou a 90.

### Hipóteses: qual KPI cada versão deve ganhar
Cada versão tem n = 1. Mesmo que uma vença, o resultado continua sendo hipótese.

- **A (fuga do medo): ganha em retenção a 3 s e em skip rate.** No quadro 0 a tarja "INFARTO x dor muscular" já mostra o conflito e se lê sem som. Dor e medo de errar param o dedo do público frio.
  Risco: a linha 02 troca o medo pela moldura da Black Friday por 6,7 s. A saída entre 6 e 13 s deve subir, o % que chega ao fim fica médio e os salvamentos ficam baixos, porque a checklist termina vazia.
- **B (identificação): ganha em compartilhamentos por mil de alcance e em comentários.** "O médico do dia seguinte" é uma figura que todo plantonista conhece e manda para o colega ou para o grupo do plantão. É o inimigo comum.
  A retenção a 3 s é incerta. O P&B quebra o padrão do feed, mas a voz de rádio tira presença justamente nos 3 s e "todos somos médicos" abre fraco.
- **C (estudo): ganha em salvamentos por mil de alcance e em tempo médio assistido.** Os capítulos numerados prometem um fim, e o CTA pede "Salve para o próximo plantão".
  Deve perder na retenção a 3 s, porque o gancho é data mais abstração e "infarto" só aparece no fim. Rende mais com seguidores (meio de funil) do que com público frio.

### Plano de teste (27/11 é sexta)
**Não fazer A/B estrito entre as três.** As versões mudam motivação, gancho, técnica e parte do conteúdo ao mesmo tempo. Também miram funis diferentes: C é para seguidores, A e B para alcance.
Um teste que distribui as três para o mesmo público não isola variável nenhuma e põe C em desvantagem. O que dá para fazer é um teste de conceito por motivação, como o Chase propõe.

| Dia | O quê | Por quê |
|---|---|---|
| **Sex 27/11** (Black Friday), no horário de pico do Insights (Público → "Horários mais ativos") | **A no feed** | É a de maior alcance previsto e a única com QA fechado. A moldura da Black Friday rende mais no próprio dia. |
| **Sex 27/11**, 3-4 h depois de A | **B como "Teste" de Reels** (Trial Reels: vai só para não seguidores). Confira se a opção "Teste" aparece ao compartilhar; se não aparecer, B vai ao feed no sábado 28/11 | Testa identificação no público frio sem competir com A pelos seguidores. Também limita o risco de "tom de bronca" antes de expor B à base. |
| **Sáb 28/11**, depois da leitura de 24 h de B | Se B bater os critérios abaixo, **compartilhar B no feed** pelo próprio teste | A moldura da Black Friday ainda vale |
| **Seg 30/11** (Cyber Monday), horário de pico | **C no feed** | Volta para o seguidor três dias depois de A, com o capítulo 1 (antibiótico prévio) inédito. A moldura "desconto" ainda faz sentido. |

**Legenda do post com uma palavra-chave por versão** (decisão do Mauro): A "comente DOR", B "comente PASSAGEM", C "comente PRONTUÁRIO".
Sem isso, o campo `coment_chave` não se mede e o CTA de nenhuma das três fica comparável. **Link na bio com UTM por versão** (`?utm_content=bf-a`, `bf-b`, `bf-c`): sem isso não dá para atribuir cliques e candidaturas.

**Quando ler cada KPI e onde achar no Insights.** No app: Reel → "Ver insights". Registre com `kpis.py medir ... janela=1d|3d|7d`.
| Janela | O que ler | Onde fica no Insights | Para decidir |
|---|---|---|---|
| **Retenção a 3 s** (1ª leitura, quando o gráfico de retenção aparecer; nunca antes de algumas horas) | `ret3s` (leitura do gráfico de retenção no ponto 0:03), `skip` ("Taxa de pulo") | gráfico "Retenção" e "Taxa de pulo" | só sinal do gancho; não decide nada sozinho |
| **24 h** | `alcance` ("Contas alcançadas"), `views` ("Visualizações"), `ret3s`, `skip`, `assistido_pct` ("Tempo médio de visualização" ÷ duração), `fim_pct` (gráfico de retenção no último segundo) | seções Visão geral e Retenção | se B vai ao feed (sáb 28/11) |
| **72 h** | `salvos` ("Salvamentos"), `compart` ("Compartilhamentos"), `coment_chave` (contar à mão os comentários com a palavra), `visitas_perfil` ("Visitas ao perfil") | seção Interações | quem ganhou no próprio KPI-alvo |
| **D+7** | tudo de novo com `janela=7d`, mais `cliques` (Perfil → "Toques no link" e UTM no analytics do site) e `candidaturas` (site / Twenty, filtrando a UTM) | Insights + site | ciclo de **sex 04/12** |

Calendário de leituras: A em 27/11 (3 s), 28/11 (24 h), 30/11 (72 h) e 04/12 (D+7). B no mesmo ritmo. C em 30/11 (3 s), 01/12 (24 h), 03/12 (72 h) e 07/12 (D+7).
**Atenção:** B no Teste fala para não seguidores e A e C falam para seguidores. Comparar `ret3s` de B com A mistura públicos diferentes. Anote o público em `notas` ("teste/não seguidores" ou "feed").

**Critérios (régua relativa entre as três, porque não há histórico):**
- **Escalar:** maior nota do `kpis.py ciclo` e vitória no próprio KPI-alvo (A em ret3s/skip, B em compart/mil, C em salvos/mil). Daí sai um corte novo do mesmo ângulo e do mesmo padrão de gancho, de outro bruto e **sem moldura de Black Friday**, para não envelhecer.
- **Segunda chance:** `ret3s` 15% ou mais abaixo da melhor, com `assistido_pct` e `fim_pct` iguais ou melhores (o meio segurou, o gancho não). Mantém a motivação e troca só o gancho. Candidatos previstos:
  - C com "INFARTO x dor muscular" ou "antibiótico prévio?" no quadro 0;
  - B com o rádio só até "médicos,".
- **Descartar o corte** (a motivação fica): `ret3s` e `fim_pct` na lanterna e derrota no próprio KPI-alvo. Vale também quando os comentários viram correção clínica, o risco apontado em A e C.
  Com n = 1, nenhuma motivação é descartada.

### O que gravar depois (pedido para a próxima sessão da Dra.)
1. **CTA falado de 3 s** com palavra-chave. Faltou nas três: os cartões são mudos.
2. **Gancho com a palavra forte no primeiro segundo**, falado e não só na tarja. Exemplo: "Infarto ou dor muscular? Se não estiver escrito, você não sabe." Serve para a segunda chance de A ou de C.
3. **Ressalva clínica falada** ("nem sempre a dor do infarto é clássica"), pedida pelo QA de A e de C.
4. **Versões sem Black Friday** das aberturas (R01 e R09 envelhecem em uma semana).
5. **Motivação nova do ciclo: FOMO**, ainda sem vídeo. Padrão `motivacao-explicita`, no estilo "os R1 que entram sabendo isso saem na frente". Uma variável por vez: muda só a motivação, com formato de legenda e duração iguais aos de A.

### Pré-avaliação por rubrica (PREVISÃO, NÃO É DADO)
Nota de 0 a 5, dada por leitura do roteiro, do QA e dos quadros 0 e 1,5 s dos renders. Os KPIs reais substituem esta tabela.
| Critério | A | B | C |
|---|---|---|---|
| Gancho sem som em 3 s | **4**. Tarja "INFARTO x dor muscular" legível no quadro 0, com conflito claro. Perde 1: a fala abre com uma condição sem objeto e "infarto" só soa em 4,5 s. | **3**. O P&B quebra o padrão e a tarja "médico do dia seguinte" se lê. Mas a figura pede contexto, e "todos somos médicos" é morno. | **2**. "O que não tem desconto no plantão" é uma promessa vaga sem dor. O contador 1 · 2 só entra em 6,7 s. |
| Uma motivação clara | **3**. O medo é claro, mas a linha 02 (6,7 s de Black Friday) desvia logo depois. | **4**. Identificação do começo ao fim, e o cartão fecha o gancho. Perde 1 pela frase meta "esse vídeo é sobre". | **4**. Estudo explícito no título, nos capítulos e no "salve". O fecho em medo reforça e não desvia. |
| Prova visual cedo | **3**. A tarja vem cedo, mas a prova (cartão DOR 1 x DOR 2) só chega aos 21 s. | **2**. Quase todo o vídeo é cabeça falante. Chips e linha do tempo vêm no miolo. | **3**. O capítulo 1 acende aos 9 s, com checklist e princípio ativo na tela. |
| Ritmo | **4**. O maior trecho parado tem 2,57 s, e há punch-ins. Perde 1 pela moldura longa nos 6-13 s. | **3**. Máximo de 2,96 s parado, mas nove emendas no mesmo plano e ~9 s finais sem informação nova. | **3**. 3,5 s parado em 9-12,5 s (acima da regra de 3 s) e ~9 s de moldura antes do conteúdo. |
| CTA alinhado e salvável | **2**. Cartão mudo que responde à moldura, não ao infarto. A checklist termina vazia e há pouco para salvar. "10 vagas" sem confirmação. | **3**. "Seja o médico que passa o quadro completo" fecha o gancho. É mais compartilhável que salvável. | **4**. "Salve para o próximo plantão" mais o que o salvamento guarda. Perde 1: o capítulo 2 ficou magro e o nome comercial aparece na fala. |
| **Total (previsão)** | **16/25** | **15/25** | **16/25** |

Leitura da previsão: A e C empatam por motivos opostos. A tem o gancho mais forte e entrega pouco para guardar. C entrega o que guardar e tem o gancho mais fraco.
Se os dados confirmarem, a combinação a testar é o gancho de A sobre a estrutura de C. Isso é uma variável por vez: muda só o gancho de C.

### Números que faltam
Todos. Nenhuma das três foi publicada. Depois de cada janela, o Mauro manda o print de "Ver insights" do Reel; os prints vão para `videos/kpis/prints/`.
Ciclo desta semana: **sex 04/12**, com `python3 -I .../kpis.py ciclo videos/kpis/videos.csv --desde 2026-11-27`.
Na 1ª medição de cada vídeo, passe `data=AAAA-MM-DD`: o registro está sem data porque ainda não foi publicado, e o filtro `--desde` ignora linhas sem data.
