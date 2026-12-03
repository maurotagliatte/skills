# Banco de padrões (ganchos, estruturas, estilos de edição)

Atualize depois de cada referência nova (análise em `analises/`, medidas em `medicoes.md`). Padrões de roteiro e
voz da marca ficam na skill de voz do projeto (indicada no `.estudio-video/regras.md`): não duplique, referencie.
Os exemplos vêm de referências analisadas e de um projeto real de educação médica.

## Ganchos

| Padrão (id) | Origem | Como é | Quando usar | Exemplo nosso |
|---|---|---|---|---|
| `pergunta-caso` | joaoalk_, Rabdomiólise | caso real em forma de pergunta, no quadro 0 | curiosidade, fuga do medo | "Você sabe como uma menina de 24 anos morre numa maratona?" |
| `caso-real-primeiro` | joaoalk_ (anafilaxia) | imagem/som do caso com título serif enorme antes do médico aparecer | curiosidade | "triaram como AVC. Não era." (Diagnóstico R2) |
| `lista-de-dor` | Izadora | frase de dor + 3 situações concretas em 6 s | identificação | "alguns incômodos não aparecem em fotos" → 3 cenas de plantão |
| `loop` | Rodrigo | abre com a frase que fecha o vídeo | qualquer; o CTA retoma o gancho | "mentor é cuidar de pessoas…" |
| `tese` | Rodrigo, K/N/C/M | afirmação + quebra em ≤ 3 s ("todo mundo faz X, mas Y") | estudo, fomo | "Ele não baixa o potássio. Mas…" |
| `pergunta-cadeia` | Kallaway | a 1ª linha abre a pergunta que o vídeo inteiro responde | padrão de todo roteiro | — |
| `motivacao-explicita` | Chase | nomeia o público e o motivo no 1º segundo | fomo, estudo | "R1: em 40 s, a PCR por hipercalemia" |
| `inimigo-comum` | Jared/Blair | nomeia contra o que estamos | fuga do medo, identificação | "a cultura do plantão que humilha" |
| `chat-ia` | trend do roast | "pedi pra IA me zoar sem dó" + balões | bastidor, humor | Trend GPT |
| `resultado-ruim-primeiro` | reel-gravacao-2611 (G1, 25/11) | abre com a consequência do erro, tirada do fim da fala dela, e só depois a moldura/data como re-gancho; tarja "A x B" no quadro 0 carrega o gancho mudo | fuga do medo; quando a tomada tem a consequência dita com clareza | "Se você não colocar no seu prontuário, provavelmente você vai comer bola de um infarto ou uma dor muscular." + tarja INFARTO x dor muscular |

Medida do `resultado-ruim-primeiro` (QA de 26/11, sem KPI ainda): a condição "se você não colocar no prontuário"
leva 2,2 s sem objeto e a palavra forte ("infarto") só soa em 4,5 s; a tarja segura sem som. Prefira começar a
emenda mais perto da palavra forte. Confirme com retenção de 3 s quando o KPI chegar.

Regras que valem para todos: fala no quadro 0 (as 7 referências medidas começam em 0,0 s), texto legível sem som
nos 2 primeiros segundos, dois canais (título resume, legenda transcreve), tensão em uma frase.

## Estruturas
- **Cadeia de perguntas** (padrão): `estrutura-cadeia.md`.
- **Caso → mecanismo → conduta → virada** (Rabdomiólise): a cadeia aplicada a caso clínico.
- **Dor em lista → acolhimento → método** (Izadora): identificação.
- **Pergunta do público → discordância → resposta** (skill de voz do projeto).
- **Loop**: a última frase devolve ao gancho.

## Estilos de edição
Versões de forma para o mesmo roteiro (impacto direto, rádio P&B, manchete com capítulos): `tecnicas-edicao.md`.


| Estilo | Referência | Medida | Nosso uso |
|---|---|---|---|
| Legenda 2 níveis, sem caixa, palavra-chave serif gigante | Izadora | 1-3 palavras, fala 159 ppm | padrão (`design-system/references/legenda.md`) |
| Corte de podcast com punch-in, caixa-alta + serif itálico em caixa vinho | Rodrigo | 26 cortes, ~1 a cada 4,5 s, 175 ppm | punch 1,4/1,52 alternado |
| Selfie de take único, lower-third com nome e RQE | joaoalk_ | 3 cortes no vídeo todo, 131 ppm | lower-third com registro profissional quando o nicho exigir (`regras.md`) |
| Explicação como ilustração de interface, palavra-chave serif itálico vermelho | Kallaway | 13,9 cortes/min, 213 ppm | componentes acima da cabeça |
| Metade de baixo criador, metade de cima troca B-roll a cada 1,4 s | Chase | 42,6 cortes/min, 221 ppm | blocos de lista rápida; usar com moderação em conduta |
| React em tela dividida, legenda palavra a palavra com caixa | Jared | 2,5 cortes/min, 219 ppm | "Respondendo comentário" |
| Gráfico em cima / fala embaixo; troca de fundo como capítulo | K, N (ESTILO.md) | 15 cortes/min, eventos a cada 0,5-0,75 s | layout B quando o componente é grande |
| Palavra-chave vira prova visual em ≤ 1,6 s (cor muda no corte) | Doctor Mike (mLqG9piSnJc) | 1º corte 1,63 s, 221 ppm | refino do `impacto-direto` (`tecnicas-edicao.md`) |
| Abertura P&B + voz de rádio → corte seco para cor e voz cheia | WMT-TV (N4qzfS_Y2q4) + locução antiga | saturação 5 → 17 em 1 quadro, assenta em ~0,5 s | `radio-pb` (`tecnicas-edicao.md`) |
| Manchete fixa no topo, vídeo em cartão, legenda cinética | Aspire (59n_ue46wPo, F0uY-2exElA) | título 100% do vídeo, 9 cortes/min, evento a cada 2,1 s | `manchete-capitulos` com chip 1/3 (`tecnicas-edicao.md`) |

Metas derivadas: mudança estrutural a cada ≤ 3 s (25-35/min); corte ou punch 14-20/min; pausa após corte ≤ 0,25 s;
-14 LUFS; 1ª palavra em até 3 quadros.

## Não copiar
Layout, personagem, bordão, logo ou interface reconhecível de referência. Número de impacto sem fonte. Gente famosa
como prova. Densidade máxima de N/K/Chase em conduta clínica: a pessoa precisa ler.
