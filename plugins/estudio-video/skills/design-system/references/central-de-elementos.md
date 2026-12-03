# Central de elementos (Figma → SVG → Reel)

O design system "não tem que ficar muito preocupado com o elemento em si". Ele é um
framework que diz **onde procurar, onde criar e como salvar** os elementos, para reutilizar em vez de gerar um
novo a cada vídeo, e para padronizar os elementos de uma série, de modo que quem assiste reconheça a série.

**Regra de ouro: reutilizar antes de criar.** Elemento novo só nasce quando nada do manifesto, da página do Figma
ou da lib serve, e nasce no Figma, nunca à mão no `gerar.py`.

## Onde fica cada coisa

| O quê | Onde |
|---|---|
| Central (fonte da verdade) | o arquivo e a página do Figma em `elementos.figma` do `projeto.json`, seções **"Base"** (servem a qualquer vídeo) e **"Série · <nome>"** (fixos de uma série) |
| Cópia local (o que a lib lê) | `.estudio-video/elementos/<base\|serie-<slug>>/<id>.svg` do projeto (+ `<id>@2x.png` de revisão); `elementos.pasta` muda o lugar |
| Manifesto | `.estudio-video/elementos/elementos.json` |
| Séries | `.estudio-video/elementos/series/<slug>.json` (modelo: `assets/elementos/series/exemplo-evento.json` do plugin) |
| Componentes de código | `scripts/estudio_ds/componentes.py` (`references/componentes.md`): o que é dado/animação de lógica (ECG, cadeia, checklist) continua lá |
| Lib | `estudio_ds.elementos`: `procurar`, `usar`, `serie`, `serie_do_reel`, `regancho`, `marcar_regancho`, `fecho`, `conferir_serie`, `conferir_reganchos` |

## 1. Onde procurar (nesta ordem)
1. **Manifesto local:** `EL.procurar("postit")`, `EL.procurar(serie="black-friday-2026")` (traz a série e a Base).
   Se a série do Reel tem elemento fixo para aquele papel (abertura, re-gancho, fecho), ele é obrigatório.
2. **Página do Figma** da central: pode haver componente desenhado ainda não exportado. Se servir,
   exporte e registre (passos 4-5) em vez de redesenhar.
3. **Componentes da lib** (`references/componentes.md`): barra, cadeia, ecg, check_x, checklist, linha do tempo,
   carimbo_promo... Ilustração de lógica (gráfico, processo) continua em código.

Só se nada servir: crie (passo 3). Anote em `DECISOES.md` do vídeo "elemento novo: <id> (por quê nada servia)".

## 2. Nomear
`<tipo>-<variante>`, minúsculo, sem acento, hífen: `postit-estudo`, `rota-caminho`, `etiqueta-bf`, `regancho-bf`,
`carimbo-bf`. O tipo diz a forma (postit, rota, etiqueta, carimbo, regancho, bloco, seta, selo); a variante, o uso
ou a série. O mesmo id vale para a camada/componente no Figma, o arquivo SVG e a entrada do manifesto.
Campos editáveis: camadas de texto com o nome do campo (`titulo`, `linhas`, `pergunta`, `sobre`, `destino`).

## 3. Como criar (no Figma)
Carregue `figma:figma-use` (e `figma:figma-generate-library` para variáveis) antes de qualquer `use_figma`.
- **Componente** (não frame solto), na seção certa: "Base" ou "Série · <nome>". Crie a seção da série se faltar.
- **Ligado às variáveis** da paleta do projeto (fundo, texto, destaque, realce, acento; `promo` só no carimbo sobre
  fundo quente) e às fontes Titulo / Texto. Nada de cor solta.
- Tamanho em px da tela 1080 × 1920 (largura ≤ 960; a lib usa o tamanho do Figma como padrão).
- Texto editável como **texto** (não contorno), uma camada por campo, nome da camada = nome do campo; texto de
  várias linhas = uma linha por `tspan` (quebras manuais no Figma).
- Traço que vai "se desenhar": **stroke** (não fill), contínuo.
- **Descrição do componente** com o uso: quando usar, quando não, campos, animação sugerida, vídeo de origem.
- Não invente estilo: a forma nova segue o que o aprovador aprovou (ex.: post-it/bloco de notas para estudo, papel,
  etiqueta de promoção de TV para Black Friday). Estilo novo de verdade → proposta na página de propostas, com
  nota no canvas, e pergunta ao aprovador.

## 4. Como exportar (via `use_figma`)
```js
const n = await figma.getNodeByIdAsync(ID);
const svg = await n.exportAsync({ format: "SVG_STRING", svgOutlineText: false, svgIdAttribute: true, svgSimplifyStroke: true });
const png = await n.exportAsync({ format: "PNG", constraint: { type: "SCALE", value: 2 } });   // revisão humana
```
- `svgOutlineText: false` mantém `<text>` (senão o campo não é editável); `svgIdAttribute: true` grava o nome da
  camada como `id` (é por ele que a lib acha o campo). Se preferir, ponha `data-campo="<campo>"` no `<text>`.
- Grave `assets/elementos/<base|serie-<slug>>/<id>.svg` e `<id>@2x.png`. Nunca sobrescreva o SVG de outro id; um
  elemento alterado no Figma é reexportado com o mesmo id e anotado no manifesto (`atualizado`).

## 5. Como registrar (manifesto)
Uma entrada por elemento em `assets/elementos/elementos.json` (`{"elementos": [...]}`):
```json
{"id": "postit-estudo", "nome": "Post-it de estudo", "serie": "base", "figma_node_id": "123:456",
 "arquivo_svg": "base/postit-estudo.svg", "campos_editaveis": ["titulo", "linhas"],
 "uso": "momento de estudo: o que anotar (substitui o cartão escuro de checklist)", "animacao_sugerida": "cair"}
```
`serie`: `base` ou o slug da série. `campos_editaveis`: lista de nomes (ou `{id, padrao}`). `animacao_sugerida`:
`cair`, `desenhar`, `carimbo`, `entrar` ou `nenhuma` (texto livre também é entendido: "cair com rotação").
`arquivo_svg` relativo a `assets/elementos/`.

## 6. Como usar no Reel (`build/gerar.py`)
```python
from estudio_ds import elementos as EL
EL.usar(p, "postit-estudo", t0, t1, campos={"titulo": "Prontuário", "linhas": ["dor", "evolução"]}, top=250)
EL.usar(p, "rota-caminho", t0, t1, anim="desenhar", dur_traco=1.2)
S = EL.serie_do_reel(RAIZ)                 # série do classificacao.json
EL.regancho(p, S, t_meio, t_meio + 3.6)    # re-gancho padrão da série
```
- **Animações:** `cair` (cai girando de -420 px em 0,42 s e quica, `pop_a` no pouso), `desenhar` (todo traço com
  `stroke-dashoffset` 1 → 0, 1,0 s, `slide`), `carimbo` (escala 3 → 1 com rotação, flash Papel, `impacto` + `pop_b`,
  como o `carimbo_promo`), `entrar` (entrada padrão dos cartões). No quadro 0 tudo nasce visível.
- **Campos:** `str` = 1ª linha (as outras `tspan` ficam vazias); lista = uma `tspan` por linha. Texto bem maior que
  o do Figma gera aviso: confira no snapshot.
- **Ausência:** id fora do manifesto ou SVG faltando = aviso da Pagina e o elemento fica fora do draft (não quebra).
  O re-gancho da série cai na `tarja_papel` provisória com o mesmo texto.
- Ids internos do SVG ganham prefixo (o mesmo elemento pode entrar 2 vezes); o `<svg>` leva
  `data-layout-allow-overlap` (girado, as caixas de texto se cruzam e o `check` acusava `content_overlap`).
- Tudo que entra fica em `build/timeline.json` → `elementos` (o QA confere a série).

## 7. Séries
Uma série é um conjunto de Reels que o público deve reconhecer como série: mesmos elementos fixos, mesmo gancho
repetido, mesma paleta e mesmo fecho. Arquivo `assets/elementos/series/<slug>.json`:

| Campo | O quê |
|---|---|
| `id`, `nome`, `tese`, `periodo` | identificação |
| `figma` | arquivo, página e seção "Série · <nome>" |
| `classificacao` | tipos/evento esperados no `classificacao.json` |
| `paleta` | base (sempre a de estudo) + cores de assinatura e regras |
| `elementos_fixos` | `[{id, papel, onde}]`: aparecem em todo vídeo da série |
| `abertura` | elemento do gancho (e a alternativa da lib enquanto o SVG não existe) |
| `regancho` | `elemento`, `campos` (o texto que se repete), `anim`, `quando`, `top`, `fallback_linha/destaque` |
| `fecho` | carimbo/etiqueta de fecho; `"via": "cta.carimbo"` = o carimbo do `cta.cta` faz o papel |
| `som`, `videos`, `historico` | o que soa, quais Reels já são da série, mudanças |

- **Todo Reel declara a série** no `classificacao.json` (`serie=<slug>` no `classificar.py novo`); sem série, o
  Reel usa só a Base. O editor puxa `EL.serie_do_reel(RAIZ)` e usa os fixos; a Pagina avisa se nenhum fixo entrou.
- Mudar a série (texto do re-gancho, elemento fixo) é decisão do aprovador: registre no `historico` do JSON.
- Primeira série: `black-friday-2026` (re-gancho "Semana de Black Friday · por que você não deve economizar?").

## 8. Re-ganchos ao longo do vídeo
Regra do aprovador (26/11): "manter uma edição com efeitos diferentes ao longo do vídeo, pra ir mantendo os ganchos".
Além do gancho inicial, **pelo menos 1 re-gancho visual no meio, a cada 10-15 s** (`tokens.REGANCHO_INTERVALO_S`),
com efeito **diferente do resto** do vídeo:
- o card de re-gancho da série (`EL.regancho`), ≥ 0,5 s + 0,3 s por palavra no ar e sozinho na faixa de cima;
- a repetição do efeito de abertura no clímax (rádio P&B na frase mais forte, `efeitos.radio`/`filtro_css`);
- troca de layout (tela dividida, manchete fixa que entra, virada `efeitos.virada`).
Re-gancho feito com outro recurso: `EL.marcar_regancho(p, t, "rádio P&B no clímax")` (o QA só conta o que é marcado).
A Pagina e o `qa_auto` medem: nenhum re-gancho entre o gancho e o CTA = alto; intervalo > 16 s = médio.

## Depois do vídeo (video-design-system)
Elemento feito à mão no `gerar.py` que serve para outros vídeos: desenhe no Figma, exporte e registre (passos 3-5)
em vez de levar o HTML para `componentes.py`; só lógica animada (ECG, cadeia) vira componente de código.
