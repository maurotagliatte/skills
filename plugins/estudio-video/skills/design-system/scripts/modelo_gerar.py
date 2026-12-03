"""MODELO de build/gerar.py de um Reel. O editor copia para videos/reel-<slug>/build/gerar.py e preenche as
partes marcadas com >>>. Roda com:  python3 -I build/gerar.py   (gera index.html e build/timeline.json)

Entradas (todas dentro da pasta do Reel):
  roteiro/edl.json        EDL do storytelling (lista de cortes com bruto, source_in/out, texto, destaque, punch)
  material/transcricoes/  JSON do faster-whisper por bruto (R01.json...)
  build/rostos.json       rosto POR CORTE (ingestao/scripts/rostos.py --trechos), em px de 1080x1920
  assets/audio/sons.json  SFX preparados com sync (design-system/sons.preparar). Pode chegar depois: a Pagina relê
                          o sync ao salvar e pula, com aviso, som cujo .wav ainda não existe.
"""
import json
import os
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
# >>> o editor troca <<PLUGIN>> pelo caminho do plugin (${CLAUDE_PLUGIN_ROOT}); ESTUDIO_DS sobrescreve
DS = Path(os.environ.get("ESTUDIO_DS") or "<<PLUGIN>>/skills/design-system/scripts")
sys.path.insert(0, str(DS))
from estudio_ds import Pagina, edl, legenda, enquadramento as enq, componentes as comp, cta, marcas, midia, classificacao as K, elementos as EL  # noqa: E402

# ---------- dados ----------
E = json.loads((RAIZ / "roteiro/edl.json").read_text())   # pode terminar num cartão {"tipo": "cartao", "dur": 3.5}
CORR_IN, CORR_OUT = {}, {}  # >>> entrada/saída medidas no vale de energia (edl.vale_de_energia no material/audio/<bruto>.wav)
for c in E:
    c["source_in"] = CORR_IN.get(c["id"], c.get("source_in"))
    c["source_out"] = CORR_OUT.get(c["id"], c.get("source_out"))
TRANS = {b: edl.carregar_palavras(RAIZ / f"material/transcricoes/{b}.json") for b in {c["bruto"] for c in E if not edl.eh_cartao(c)}}
for c in E:  # recalcula as palavras do trecho a partir da transcrição (a EDL pode ter só in/out)
    if not edl.eh_cartao(c):
        c["words"] = [w for w in TRANS[c["bruto"]] if w["e"] > c["source_in"] + 0.08 and w["s"] < c["source_out"] - 0.05]
ROSTOS = json.loads((RAIZ / "build/rostos.json").read_text())   # chave = id do corte (rostos.py --trechos)
CORRECOES = {}            # >>> só grafia. Global {"rabidomiolice?": "rabdomiólise?"} ou por corte {"05": {"de": "da"}}
CHAVES = {}               # >>> palavra-chave -> nº de palavras seguintes no bloco grande: {"potássio": 0, "gluconato": 2}
ITALICO = set()           # >>> viradas em itálico: {"parar", "emergência"}
ESCALA_EXTRA = {}         # >>> zoom por corte para tirar marca da borda: {"01": 1.6}

tl, TOTAL_EDL = edl.timeline(E)
FALA = edl.falas(tl)
FIM = edl.fim_da_fala(tl)
CARTAO = next((c for c, t0, d in tl if edl.eh_cartao(c)), None)
CTA_DUR = CARTAO["dur"] if CARTAO else 3.5
W = edl.palavras_na_timeline(tl, CORRECOES)
edl.conferir_cortes(tl, medidos_por_energia=set(CORR_IN))   # tolerância edl.TOL_CORTE (30 ms); o QA re-transcreve
wt = lambda palavra, depois=0: edl.tempo_da_palavra(W, palavra, depois)
T0 = {c["id"]: t0 for c, t0, d in FALA}
TF = {c["id"]: t0 + d for c, t0, d in FALA}

# ---------- vídeo + enquadramento ----------
# escala_do_corte com o rosto: footage pequena (WhatsApp) usa o punch 1,4/1,52; original de iPhone (rosto grande)
# usa a escala por rosto (~650 px, punch x1,1) sozinho.
p = Pagina(RAIZ)
topos, enquad = [], {}
for n, (c, t0, d) in enumerate(FALA):
    r = ROSTOS.get(c["id"], {})
    r = r if r.get("rosto", True) and r.get("h") else None
    tr = enq.transform(r, enq.escala_do_corte(n, c.get("punch"), ESCALA_EXTRA, c["id"], rosto=r))
    p.video(f'assets/footage/{c["bruto"]}.mp4', t0, d, c["source_in"], enq.css_transform(*tr), id=f'v{c["id"]}')
    topo = enq.topo_legenda(r, tr)
    assert not enq.legenda_sobre_rosto(r, tr, topo), f"legenda sobre a boca em {c['id']}"
    topos.append((t0, t0 + d, topo))
    enquad[c["id"]] = dict(tx=tr[0], ty=tr[1], sc=tr[2], rosto=r, topo=topo)
topo_em = lambda t: next((tp for a, b, tp in topos if a - 1e-3 <= t < b), 1290)

# ---------- legenda ----------
G = legenda.agrupar(W, CHAVES, ITALICO, fim=FIM)
p.legenda(G, topo_em)

# ---------- componentes (um por bloco técnico; nasce na palavra) ----------
# Catálogo em references/componentes.md. Com t0 = 0 o componente já está no quadro 0 (gancho mudo).
# >>> exemplos (apague o que não usar):
# comp.tarja(p, "k-tarja", 0.0, TF["01"], "INFARTO", "dor muscular", t_forte=wt("infarto"), t_fraco=wt("muscular."))
# comp.etiqueta_riscada(p, "k-bf", T0["02"], TF["02"], "SEMANA DA", "BLACK<br>FRIDAY", t_titulo=wt("Black"), t_risco=wt("desconto"))
# comp.checklist(p, "k-ck", t0, t1, "Prontuário", [dict(txt="dor torácica", marcas=[("risco", wt("resumir"))]),
#                dict(txt="descrição da dor", t=wt("destrinchar."), marcas=[("ok", wt("descrição"))]), dict(t=wt("destrinchar."))])
# comp.duas_colunas(p, "k-dd", t0, t1, [dict(titulo="DOR 1", itens=[("em aperto", wt("aperto"), True)]),
#                   dict(titulo="DOR 2", itens=[("há 15 dias", wt("15"))])], t_col2=T0["07a"], t_juntar=wt("mesmo"))
# comp.cadeia(p, "k3", wt("teve"), wt("gente", 16) - .25, [("músculo rompe", wt("rabdomiólise,")), ("K⁺ ↑", wt("potássio"))])
# comp.ecg(p, "k4", t0, t1, ("sinusal", "T apiculada · QRS largo", "PCR"), wt("apiculada,"), wt("parada"))
# comp.check_x(p, "k5", t0, t1, "gluconato de cálcio", wt("gluconato"), [(False, "não baixa o K⁺", wt("não")), (True, "estabiliza a membrana", wt("estabiliza"))])
# comp.pilulas(p, "k6", t0, FIM, "para baixar o K⁺", [("furosemida", wt("furosemida,")), ("salbutamol", wt("salbutamol"))])

# ---------- central de elementos (references/central-de-elementos.md): reutilizar antes de criar ----------
# Ordem: EL.procurar("postit") no manifesto -> Figma "06 · Elementos · Reels" -> componentes acima. Nada serve: anote
# em DECISOES.md e peça o elemento no Figma; não desenhe à mão aqui. Momento de estudo = post-it, não cartão escuro.
SERIE = EL.serie_do_reel(RAIZ, p=p)          # `serie` do classificacao.json (None = só a Base)
# EL.usar(p, "postit-estudo", t0, t1, campos={"titulo": "Prontuário", "linhas": ["dor", "evolução"]}, top=250)
# EL.usar(p, "rota-exemplo", t0, t1, anim="desenhar")

# ---------- re-ganchos: além do gancho, 1 a cada 10-15 s, com efeito diferente do resto ----------
# EL.regancho(p, SERIE, T0["05"], T0["05"] + 3.6)           # card da série (texto fixo da série), sozinho na faixa de cima
# EL.marcar_regancho(p, T0["08"], "rádio P&B da abertura repetido na frase mais forte")   # outro efeito: marque para o QA

# ---------- marcas de terceiro (se o zoom não resolveu) ----------
# OBJETO NA MÃO (transmissor de microfone): fica visível por padrão. Disco/desfoque rastreado só se o aprovador pedir:
# scripts/rastrear_marca.py edl <reel> e marcas.desfoque_rastreado(..., pedido=True), com o pedido em DECISOES.md.
# marca de fundo parada: marcas.desfoque_fixo(p, "gel06a", T0["06a"] + .55, TF["06a"] - T0["06a"] - .55, 880, 1145, 250, 560, entra=True)

# ---------- som ----------
# p.som(t_virada, "riser", .4)     # o fim do crescendo cai na virada
p.musica("assets/audio/musica.wav", media_start=0.0, volume=0.11)  # >>> media_start = sons.trecho_de_energia(...)

# ---------- CTA final sobre o último quadro desfocado (sem tela de marca) ----------
ult = FALA[-1][0]
fundo = RAIZ / "assets/img/final.jpg"
if not fundo.exists():
    midia.quadro(RAIZ / f'assets/footage/{ult["bruto"]}.mp4', ult["source_out"] - 0.05, fundo)
eu = enquad[ult["id"]]
# sub, botão, URL, ícone e carimbo saem da classificação (classificacao.json, etapa 1b; matriz em skills/classificacao).
# Topo: sem botão, sem URL, sem oferta. Evento com conceito (ex.: black-friday): o carimbo cai sobre o cartão (impacto + pop).
D = K.direcao(K.carregar(RAIZ))
print("classificação:", D["rotulo"], "· KPI", D["kpi"], "· elementos:", ", ".join(D["elementos"]))
cta.cta(p, FIM, CTA_DUR, "Frase ligada ao <em>gancho</em>.",  # >>> frase do loop com o gancho (do ROTEIRO)
        transform=enq.css_transform(eu["tx"], eu["ty"], eu["sc"]),
        fim_fala=max(w["e"] for w in W),   # o woosh_c não mascara a última palavra
        **D["cta"])                        # >>> o ROTEIRO pode trocar a frase de `sub` por uma de D["cta_frases"]

TOTAL = round(FIM + CTA_DUR, 3)
p.salvar(TOTAL, extra=dict(edl=[{k: v for k, v in c.items() if k != "words"} for c in E], enquadramento=enquad))
print("total", TOTAL, "cortes", len(FALA), "legendas", len(G), "sons", len(p.sons))
print(edl.resumo(E))
