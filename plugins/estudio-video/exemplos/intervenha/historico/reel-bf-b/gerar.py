"""build/gerar.py · reel-bf-b-plantao (Black Friday, versão B: "não seja o médico do dia seguinte") · v3.

Técnica T2 de videos/_refs-edicao/TECNICAS.md: abertura em P&B com voz de rádio (linha 01, R05) e virada para
cor + voz cheia no corte da linha 02 (R09, "A semana é de Black Friday"): glitch de 3 quadros, flash Papel, cor que
chega saturada e assenta em 0,45 s, punch +0,08; música só a partir da virada.

v3 (revisão do Mauro 26/11 16h, série black-friday-2026):
- elementos da central (intervenha_ds.elementos): banner-papel no gancho, regancho-bf, rota-plantao, postit-estudo,
  etiqueta-bf + carimbo-bf no fecho;
- clímax com o efeito da abertura: a linha 03 ("Por favor, não economizar em passagem de plantão") inteira em
  P&B + grão + voz de rádio, com virada para cor (glitch, flash, punch) no corte da 04;
- re-ganchos marcados: série (Black Friday), rádio no clímax, whip pan no caso (06a), alarme na "dor persiste" (07).

    python3 -I build/gerar.py      (gera index.html e build/timeline.json; atualiza eventos do assets/audio/sons.json)
"""
import json
import re
import subprocess
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
DS = Path("/Users/mauro/code/intervenha/plugins/intervenha-video/skills/design-system/scripts")
sys.path.insert(0, str(DS))
from intervenha_ds import Pagina, edl, legenda, enquadramento as enq, componentes as comp, cta, efeitos, midia, sons, classificacao as K, elementos as EL  # noqa: E402

# ---------- dados ----------
E = json.loads((RAIZ / "roteiro/edl.json").read_text())
# O Whisper estica o "A" do R09 sobre o silêncio (0-0,78); a voz começa em ~0,64 (ROTEIRO, notas do editor).
for c in E:
    for w in c["words"]:
        if w["s"] < c["source_in"]:
            w["s"] = round(c["source_in"] + 0.02, 3)
ROSTOS = json.loads((RAIZ / "build/rostos.json").read_text())
CHAVES = {"economia": 0, "passagem": 2, "conversar": 0, "persiste,": 0, "próximo": 1, "precisa": 1, "quadro": 1}
ITALICO = {"persiste", "quadro"}
CTA_DUR = 3.5
CTA_FRASE = "Nessa Black Friday, não economize na <em>passagem de plantão</em>."

tl, FIM = edl.timeline(E)
W = edl.palavras_na_timeline(tl)
edl.conferir_cortes(tl)
wt = lambda palavra, depois=0: edl.tempo_da_palavra(W, palavra, depois)
T0 = {c["id"]: t0 for c, t0, d in tl}
TF = {c["id"]: t0 + d for c, t0, d in tl}
CORTE = {c["id"]: c for c, _, _ in tl}
VIRADA = T0["02"]
CLIMAX, VOLTA = T0["03"], T0["04"]      # rádio P&B na linha 03 inteira, virada de volta no corte da 04
PB = {"01", "03"}

# ---------- vídeo + enquadramento ----------
# Brutos originais do iPhone, selfie fechada (rosto 520-660 px): rosto em ~650 px e punch x1,1 (como na versão A).
ROSTO_TELA = 650


def escala(c):
    r = ROSTOS[c["id"]]
    base = min(1.5, max(1.0, ROSTO_TELA / r["h"]))
    return round(base * (1.1 if c.get("punch") else 1.0), 3)


p = Pagina(RAIZ)
SERIE = EL.serie_do_reel(RAIZ, p=p)
topos, enquad = [], {}
for c, t0, d in tl:
    r = ROSTOS[c["id"]]
    tr = enq.transform(r, escala(c))
    css = enq.css_transform(*tr)
    pb = c["id"] in PB
    if pb:
        css += efeitos.filtro_css()     # P&B com contraste (mesma lista de funções da virada)
    # R09 foi gravado ~5 LU acima do R05 (-16,2 x -21,0 LUFS): -4 dB para a virada não "gritar"
    p.video(f'assets/footage/{c["bruto"]}.mp4', t0, d, c["source_in"], css, id=f'v{c["id"]}', com_audio=not pb,
            volume=.63 if c["bruto"] == "R09" else None)
    topo = enq.topo_legenda(r, tr)
    assert not enq.legenda_sobre_rosto(r, tr, topo), f"legenda sobre a boca em {c['id']}"
    topos.append((t0, t0 + d, topo))
    enquad[c["id"]] = dict(tx=tr[0], ty=tr[1], sc=tr[2], rosto=r, topo=topo)
topo_em = lambda t: next((tp for a, b, tp in topos if a - 1e-3 <= t < b), 1290)
TR = lambda cid: (enquad[cid]["tx"], enquad[cid]["ty"], enquad[cid]["sc"])

# ---------- marcas: transmissor do microfone SEM desfoque (revisão do Mauro 26/11; tokens.COBRIR_TRANSMISSOR =
# False). Só a geladeira de fundo continua desfocada (elipses fixas medidas nos quadros brutos, qa/raw06a|b.png).
p.estilo(".borrao { backdrop-filter:blur(24px); -webkit-backdrop-filter:blur(24px); }")
GELADEIRA = [  # (corte, início desde o corte, duração ou None = até o fim do corte, cx, cy, largura, altura)
    ("06a", 0.55, None, 880, 1145, 250, 560),
    ("06b", 0.0, 0.62, 828, 1078, 150, 450),
]
for cid, a, dd, cx, cy, gw, gh in GELADEIRA:
    ta = T0[cid] + a
    dd = (TF[cid] - ta) if dd is None else dd
    g = p.el("", ta, dd, base=4, id=f"gel{cid}", cls="borrao", tipo="marca",
             style=f"width:{gw}px;height:{gh}px;transform:translate({cx - gw / 2}px,{cy - gh / 2}px);")
    if a > 0:
        p.anim(f'tl.fromTo("{g}",{{opacity:0}},{{opacity:1,duration:.12,immediateRender:false}},{ta:.3f});')
    else:
        p.anim(f'tl.to("{g}",{{opacity:0,duration:.12}},{ta + dd - .12:.3f});')

# ---------- P&B: grão + vinheta por cima do vídeo, no gancho e no clímax ----------
efeitos.grao(p, "grao01", 0.0, VIRADA)
efeitos.grao(p, "grao03", CLIMAX, VOLTA, semente=11)

# re-gancho 4 (alarme na "dor persiste"): moldura Caneta que pulsa 2x por cima do vídeo (efeito único no vídeo)
p.estilo(".alarme { position:absolute; inset:0; pointer-events:none; opacity:0; "
         "box-shadow: inset 0 0 160px 40px rgba(208,48,63,.85); }")
T_DOR = wt("dor", T0["07"])
al = p.el("", T_DOR - .05, TF["07"] - T_DOR + .05, base=4, id="alarme", cls="alarme", tipo="efeito")
p.anim(f'tl.fromTo("{al}",{{opacity:0}},{{opacity:1,duration:.08,immediateRender:false}},{T_DOR - .05:.3f});',
       f'tl.to("{al}",{{opacity:.25,duration:.25,ease:"sine.inOut"}},{T_DOR + .08:.3f});',
       f'tl.to("{al}",{{opacity:.9,duration:.12,ease:"sine.inOut"}},{T_DOR + .4:.3f});',
       f'tl.to("{al}",{{opacity:0,duration:.5,ease:"power1.out"}},{T_DOR + .6:.3f});')
tx7, ty7, sc7 = TR("07")
for i, (dx, dy) in enumerate(((-16, 6), (12, -8), (-6, 4), (0, 0))):    # tremor de 4 quadros no vídeo
    g = f'x:{tx7 + dx:.1f},y:{ty7 + dy:.1f},scale:{sc7}'
    p.anim(f'tl.fromTo("#v07",{{{g}}},{{{g},duration:{1 / 30:.3f},immediateRender:false}},{T_DOR + i / 30:.3f});')

# ---------- legenda Izadora, 2 níveis ----------
G = legenda.agrupar(W, CHAVES, ITALICO, fim=FIM)
p.legenda(G, topo_em)

# ---------- componentes ----------
p.estilo(comp.CSS)
p.estilo("""
.chs { position:absolute; left:40px; right:40px; display:flex; justify-content:center; gap:14px; }
.chs .chip { font-size:36px; padding:18px 18px; white-space:nowrap; }
.chs .chip em { font-style:normal; color:var(--grifo); }
.lt { position:absolute; left:60px; right:60px; height:190px; padding:26px 30px 0; border-radius:30px; background:var(--cartao);
  box-shadow:0 18px 50px rgba(0,0,0,.28); }
.lt .ln { position:absolute; left:90px; right:90px; top:62px; height:8px; border-radius:4px; background:rgba(253,250,246,.85); transform-origin:0 50%; }
.lt .nd { position:absolute; top:40px; width:0; }
.lt .nd b { position:absolute; left:-26px; top:0; width:52px; height:52px; border-radius:50%; background:var(--papel); color:var(--tinta);
  display:flex; align-items:center; justify-content:center; font:800 30px "Jakarta"; }
.lt .nd.ok b { background:var(--ok); color:#fff; } .lt .nd.x b { background:var(--caneta); color:#fff; }
.lt .nd span { position:absolute; left:-130px; width:260px; top:70px; text-align:center; font:700 32px "Jakarta"; color:var(--papel); white-space:nowrap; }
.lt .nd.x span { color:#ff8a8f; }
.recebe { position:absolute; right:60px; padding:18px 24px; border-radius:24px; border-top-right-radius:6px; background:var(--papel);
  color:var(--tinta); font:600 30px/1.3 "Jakarta"; box-shadow:0 12px 30px rgba(0,0,0,.28); text-align:left; }
.recebe em { font-style:normal; color:var(--caneta); font-weight:800; }
.okb { position:absolute; width:64px; height:64px; border-radius:50%; background:var(--ok); color:#fff; font:800 38px "Jakarta";
  display:flex; align-items:center; justify-content:center; box-shadow:0 8px 20px rgba(0,0,0,.3); }
/* rótulos em Papel da rota-plantao: contorno escuro para ler sobre a parede clara */
.elem text { paint-order:stroke; }
.rota-lbl text[id$="-origem"], .rota-lbl text[id$="-destino"] { stroke:rgba(45,39,41,.7); stroke-width:7px; stroke-linejoin:round; }
/* QA 26/11: legenda branca sobre o pescoço/queixo claros do R09 perdia contraste; sombra curta e escura */
.cap { text-shadow: 0 2px 8px rgba(26,18,16,.55), 0 3px 28px rgba(26,18,16,.65); }
""")


def som(t, nome, vol, **kw):
    """SFX preso a um evento visual (o QA confere som solto)."""
    p.som(t, nome, vol, **kw)
    p.evento(t, "item", nome)


def editar(sel, fn):
    """Ajusta o HTML de um elemento já inserido (o SVG da central é o mesmo; só o comportamento muda)."""
    i = sel.lstrip("#")
    for k, h in enumerate(p.els):
        if h.startswith(f'<div id="{i}" '):
            p.els[k] = fn(h)
            return
    raise KeyError(sel)


def rota(t0, t1, el_id, t_traco, dur_traco=1.0, avatar_esq=True, com_som=True):
    """rota-plantao (central): avatar plantonista pop → a rota DESENHA mantendo o tracejado (máscara com
    stroke-dashoffset sobre o path; o anim 'desenhar' da lib deixaria o traço contínuo, nota do manifesto) →
    pílula 'plantão' pop no meio → avatar do médico do dia seguinte pop."""
    s = EL.usar(p, "rota-plantao", t0, t1, anim="nenhuma", som=None, top=175, largura=760, el_id=el_id)
    sid = s.lstrip("#")

    def mascara(h):
        m = re.search(rf'<path id="{sid}-rota" d="([^"]+)"', h)
        d = m.group(1)
        h = h.replace(f'<path id="{sid}-rota" d="{d}"', f'<path id="{sid}-rota" mask="url(#{sid}-mrota)" d="{d}"', 1)
        mk = (f'<mask id="{sid}-mrota" maskUnits="userSpaceOnUse" x="-20" y="-20" width="940" height="430">'
              f'<path class="mrota" d="{d}" stroke="#fff" stroke-width="18" stroke-linecap="butt" fill="none" '
              f'pathLength="1" stroke-dasharray="1 1" stroke-dashoffset="1"/></mask>')
        h = h.replace("<defs>", "<defs>" + mk, 1)
        return h.replace('class="clip elem"', 'class="clip elem rota-lbl"', 1)
    editar(s, mascara)
    esq, dir_, pil = f"#{sid}-pessoa-esquerda", f"#{sid}-pessoa-direita", f"#{sid}-pilula-plantao"
    POP = 'opacity:1,scale:1,duration:.3,ease:"back.out(2.6)"'
    p.anim(f'tl.fromTo("{s}",{{opacity:0}},{{opacity:1,duration:.12}},{t0:.3f});',
           f'tl.fromTo("{s} .mrota",{{strokeDashoffset:1}},{{strokeDashoffset:0,duration:{dur_traco:.2f},ease:"none"}},{t_traco:.3f});',
           f'tl.fromTo("{pil}",{{opacity:0,scale:.4,transformOrigin:"50% 50%"}},{{{POP}}},{t_traco + dur_traco * .45:.3f});',
           f'tl.fromTo("{dir_}",{{opacity:0,scale:.4,transformOrigin:"50% 50%"}},{{{POP}}},{t_traco + dur_traco - .05:.3f});')
    if avatar_esq:
        p.anim(f'tl.fromTo("{esq}",{{opacity:0,scale:.4,transformOrigin:"50% 50%"}},{{{POP}}},{t0:.3f});')
    if com_som:      # densidade <= 25 SFX/min: só o traço tem som (slide)
        som(t_traco, "slide", .4)
    else:
        p.evento(t_traco, "item", f"{sid}-traco")
    p.evento(t_traco + dur_traco * .45, "item", f"{sid}-pilula")
    p.evento(t_traco + dur_traco - .05, "item", f"{sid}-destino")
    p.meta["elementos"][-1]["anim"] = "desenhar (máscara: tracejado mantido)"
    return s


# 1) GANCHO: banner-papel da central ("todos somos médicos, mas não seja o / médico do dia seguinte"), quadro 0 até a virada
tmed = wt("médico")
s = EL.usar(p, "banner-papel", 0.0, VIRADA, top=178, el_id="k-gancho", som=None, rotacao=0)
p.estilo("#k-gancho svg { transform:rotate(-2deg); }")
p.anim(f'tl.fromTo("{s}-sublinhado",{{scaleX:0,transformOrigin:"0% 50%"}},{{scaleX:1,duration:.55,ease:"power2.out"}},{tmed:.3f});',
       f'tl.fromTo("{s}-grupo-destaque",{{scale:1,transformOrigin:"50% 50%"}},{{scale:1.05,duration:.18,yoyo:true,repeat:1,ease:"power2.out"}},{tmed:.3f});',
       # "casaco vermelho" (TECNICAS T2): a palavra-chave vira Caneta, a única cor do quadro P&B
       f'tl.fromTo("{s}-destaque",{{fill:"#2d2729"}},{{fill:"#d0303f",duration:.25}},{tmed:.3f});',
       f'tl.to("{s}",{{x:-14,duration:.05,yoyo:true,repeat:3,ease:"none"}},{wt("criticar"):.3f});')
som(0.0, "woosh_a", .5)
p.evento(tmed, "item", "gancho-medico")
p.evento(wt("criticar"), "item", "gancho-criticar")

# 2) a voz do gancho é a faixa de rádio (vídeo 01 mudo, cama Rádio Ruim #2 a -26 dB)
CAMA = sons.SFX / "Objetos/Comunicação & Interferência/SFX - Rádio Ruim #2.wav"
p.som(0.0, "voz_radio", .40, sync=0.0)
p.evento(0.0, "voz", "voz_radio (rádio 300-3400 Hz + cama)")

# 3) VIRADA (T2): glitch de 3 quadros em T-0,10, flash Papel, cor saturada que assenta em .45 s, punch +0,08
efeitos.virada(p, VIRADA, "#v01", TR("01"), "#v02", TR("02"))
som(VIRADA - .12, "glitch", .40)
som(VIRADA - .05, "estatica", .30)

# 4) RE-GANCHO DA SÉRIE no "Black Friday": "Semana de Black Friday · Por que você não deve economizar?", sozinho na
#    faixa de cima até o corte para a explicação (linha 03). 10 palavras: >= 3,5 s no ar.
tb = wt("Black")
EL.regancho(p, SERIE, tb - .1, CLIMAX, som="impacto", vol=.55)   # sem o pop_b extra (densidade de SFX)

# 5) CLÍMAX = efeito da abertura (pedido do Mauro): a linha 03 inteira em P&B, grão e voz de rádio, e volta para cor
#    com glitch + flash + punch no corte da 04. A fala é contínua de 11,40 a 16,38 (energia sem vale): não dá para
#    entrar no rádio no meio da frase sem cortar sílaba, então o efeito ocupa o corte 03 (5,26 s).
c3 = CORTE["03"]
vr2 = RAIZ / "assets/audio/voz_radio_climax.wav"
if not vr2.exists():
    efeitos.radio(RAIZ / "assets/footage/R05.mp4", vr2, ini=c3["source_in"], dur=VOLTA - CLIMAX, cama=CAMA)
p.som(CLIMAX, "voz_radio_climax", .40, sync=0.0)
p.evento(CLIMAX, "voz", "voz_radio_climax (rádio no clímax)")
# entrada no rádio: o corte já é seco; 2 quadros de faixas + estalo de estática marcam a troca de "canal"
fx = p.el('<div class="faixas"></div>', CLIMAX, .12, base=4, id="entra-radio", tipo="efeito", style="position:absolute;inset:0;")
p.anim(f'tl.set("{fx} .faixas",{{opacity:.9,y:12}},{CLIMAX:.3f});',
       f'tl.set("{fx} .faixas",{{opacity:.5,y:41}},{CLIMAX + 1 / 30:.3f});',
       f'tl.set("{fx} .faixas",{{opacity:0}},{CLIMAX + 2 / 30:.3f});')
som(CLIMAX, "estatica", .32)
EL.marcar_regancho(p, CLIMAX, "rádio P&B no clímax: 'Por favor, não economizar em passagem de plantão' (efeito da abertura)")
# a etiqueta de preço riscada da lib responde ao re-gancho: NÃO ECONOMIZE EM / PASSAGEM DE PLANTÃO · -0%
comp.etiqueta_riscada(p, "k-etq", wt("não", CLIMAX) - .05, VOLTA, "NÃO ECONOMIZE", "PASSAGEM<br>DE PLANTÃO",
                      t_titulo=wt("passagem", CLIMAX), selo="-0%", t_selo=wt("passagem", CLIMAX) + .45, top=250,
                      largura=620, altura=230, tamanho=72, entrada="punch", som=None, selo_quente=False)
# v3b: regra da série, nada de preto de varejo: a etiqueta é Caneta como a etiqueta-bf (texto Papel, sobretítulo e selo
# -0% em Grifo). No P&B do clímax ela é o único ponto de cor.
p.estilo("#k-etq .tag { background:var(--caneta) !important; color:var(--papel) !important; }\n"
         "#k-etq .sem { color:var(--grifo) !important; }\n#k-etq .zero { right:-60px !important; top:-62px !important; }\n#k-etq .furo { background:var(--papel) !important; }")
# volta para cor no fim da frase (corte da 04), a mesma virada da abertura
efeitos.virada(p, VOLTA, "#v03", TR("03"), "#v04", TR("04"), id="virada2")
som(VOLTA - .12, "glitch", .40)
som(VOLTA - .05, "estatica", .30)

# 6) PASSAGEM DE PLANTÃO (04-05): rota-plantao da central desenha no "conversar"; os chips entram embaixo
tconv = wt("conversar")
rota(VOLTA + .05, T0["06a"], "k-rota", t_traco=tconv - .35, dur_traco=1.0)

t0, t1 = T0["05"], T0["06a"]
tt, te, tv = wt("trouxe,"), wt("é,", T0["05"]), wt("viu")
s = p.el('<div class="chip c0">o que ele <em>trouxe</em></div><div class="chip c1">o que ele <em>é</em></div>'
         '<div class="chip c2">o que você <em>viu</em></div>', t0, t1 - t0, id="k-chips", cls="chs", style="top:525px")
for i, t in enumerate((tt, te, tv)):
    p.anim(f'tl.fromTo("{s} .c{i}",{comp.ITEM},{t - .05:.3f});')
    if i == 0:   # densidade <= 25 SFX/min: só o 1º chip tem som
        som(t - .05, "pop_b", .42)
    else:
        p.evento(t - .05, "item", "chip-1")
p.anim(f'tl.to("{s}",{{opacity:0,y:-20,duration:.2}},{t1 - .2:.3f});')

# 7) RE-GANCHO 3 (06a, "se o paciente chegou"): whip pan com desfoque de movimento abre o caso
tx6, ty6, sc6 = TR("06a")
desl = max(80.0, min(240.0, -tx6 - 4))     # sem mostrar borda preta à esquerda
p.anim(f'tl.fromTo("#v06a",{{x:{tx6 + desl:.1f},y:{ty6:.1f},scale:{sc6},filter:"blur(18px)"}},'
       f'{{x:{tx6:.1f},y:{ty6:.1f},scale:{sc6},filter:"blur(0px)",duration:.24,ease:"power3.out",immediateRender:false}},{T0["06a"]:.3f});')
som(T0["06a"], "woosh_b", .45)
EL.marcar_regancho(p, T0["06a"], "whip pan com desfoque de movimento: começa o caso")

# linha do tempo do caso (06a-08): chegou -> analgesia -> reavaliou ✓ -> dor persiste ✕, sozinha na faixa de cima
tch, tan, tre, tpe = wt("chegou,"), wt("analgesia,"), wt("reavaliou"), wt("persiste,")
tpas = wt("passar")
t0, t1 = tch - .3, tpas + .5
X = (0.0, 0.31, 0.62, 0.93)
nos = [("chegou", "", ""), ("analgesia", "", ""), ("reavaliou", "✓", "ok"), ("dor persiste", "✕", "x")]
inner = '<div class="ln"></div>' + "".join(
    f'<div class="nd n{i} {cls}" style="left:calc(90px + {x:.2f} * (100% - 180px))"><b>{ic}</b><span>{txt}</span></div>'
    for i, ((txt, ic, cls), x) in enumerate(zip(nos, X)))
s = p.el(inner, t0, t1 - t0, id="k-lt", cls="lt", style="top:300px")
p.anim(f'tl.fromTo("{s}",{comp.ENTRADA},{t0:.3f});',
       f'tl.set("{s} .nd",{{opacity:0}},{t0:.3f});',
       f'tl.set("{s} .ln",{{scaleX:0}},{t0:.3f});')
for i, (t, ln) in enumerate(zip((tch, tan, tre, tpe), (.04, .35, .66, 1.0))):
    p.anim(f'tl.to("{s} .ln",{{scaleX:{ln},duration:.3,ease:"power2.out"}},{t - .25:.3f});',
           f'tl.fromTo("{s} .n{i}",{{opacity:0,scale:.5}},{{opacity:1,scale:1,duration:.25,ease:"back.out(2.5)"}},{t:.3f});')
# 08: a linha do tempo "vai" para o médico do dia seguinte (avatar direito da rota, centro em ~(793, 293))
p.anim(f'tl.to("{s}",{{x:253,y:-102,scale:.3,opacity:0,duration:.45,ease:"power2.in"}},{tpas + .05:.3f});')
p.evento(t0, "item", "lt-entra")          # o woosh do whip pan (0,3 s antes) já marca a entrada
p.evento(tan, "item", "lt-analgesia")
p.evento(tre, "item", "lt-reavaliou")
som(tpe, "risco", .45)
som(tpas + .05, "woosh_a", .4)

# 8) a rota volta no "passar isso para o próximo plantonista" e o médico do dia seguinte recebe (08-09)
tprox, tprec = wt("próximo"), wt("precisa")
s2 = rota(tpas + .3, T0["10"], "k-rota2", t_traco=tpas + .35, dur_traco=.55, com_som=False)
sid2 = s2.lstrip("#")
p.anim(f'tl.to("#{sid2}-pessoa-direita",{{scale:1.12,duration:.22,yoyo:true,repeat:1,ease:"power2.out",transformOrigin:"50% 50%"}},{tprox:.3f});')
t0r = wt("plantonista.")
s = p.el('chegou · analgesia · reavaliou<br><em>a dor persiste</em>', t0r, T0["10"] - t0r, id="k-rec", cls="recebe", style="top:525px")
p.anim(f'tl.fromTo("{s}",{{opacity:0,scale:.5,transformOrigin:"100% 0%"}},{{opacity:1,scale:1,duration:.3,ease:"back.out(2)"}},{t0r:.3f});')
p.evento(t0r, "item", "recebe")
ok = p.el("✓", tprec, T0["10"] - tprec, id="k-ok", cls="okb", style="left:872px;top:178px")
p.anim(f'tl.fromTo("{ok}",{{opacity:0,scale:0}},{{opacity:1,scale:1,duration:.28,ease:"back.out(3)"}},{tprec:.3f});')
som(tprec, "ok", .45)

# 9) RE-GANCHO 4 (07, "mas a dor persiste"): alarme (moldura Caneta pulsando + tremor do vídeo), montado lá em cima
EL.marcar_regancho(p, T_DOR - .05, "alarme: moldura Caneta pulsando + tremor na 'dor persiste'")

# 10) MOMENTO DE ESTUDO (10): postit-estudo da central cai com rotação, centralizado; itens entram e o marcador desenha
tq = wt("quadro")
s = EL.usar(p, "postit-estudo", tq - .1, FIM, anim="cair", top=120, largura=700, el_id="k-postit",
            campos={"titulo": "o quadro completo", "item-1": "o que ele trouxe e é", "item-2": "o que viu nos exames",
                    "item-3": "a dor que persiste", "item-4": "para quem te render"})
sp = s.lstrip("#")
editar(s, lambda h: re.sub(rf'(<path id="{sp}-traco(?:_\d)?")', r'\1 pathLength="1"', h))
t_it = tq - .1 + .62
for i, (txt, mk, trc) in enumerate((("item-1", "marcador", "traco"), ("item-2", "marcador_2", "traco_2"),
                                     ("item-3", "marcador_3", "traco_3"), ("item-4", "marcador_4", "traco_4"))):
    t = t_it + i * .3
    p.anim(f'tl.fromTo(["{s}-{txt}","{s}-{mk}"],{{opacity:0}},{{opacity:1,duration:.2}},{t:.3f});',
           f'tl.fromTo("{s}-{trc}",{{strokeDasharray:"1 1",strokeDashoffset:1}},{{strokeDashoffset:0,duration:.22,ease:"power1.out"}},{t:.3f});')
    p.evento(t, "item", f"postit-{txt}")
p.anim(f'tl.fromTo("{s}-ponto",{{opacity:0}},{{opacity:1,duration:.1}},{t_it + .6 + .18:.3f});')

# ---------- CTA final sobre o último quadro desfocado (sem tela de marca) ----------
ult = E[-1]
fundo = RAIZ / "assets/img/final.jpg"
if not fundo.exists():
    midia.quadro(RAIZ / f'assets/footage/{ult["bruto"]}.mp4', ult["source_out"] - 0.05, fundo)
eu = enquad[ult["id"]]
D = K.direcao(K.carregar(RAIZ))
print("classificação:", D["rotulo"], "· KPI", D["kpi"])
FIM_FALA = max(w["e"] for w in W)   # o woosh_c do cartão só começa depois da última palavra ("te render")
kc = dict(D["cta"], carimbo=None)   # fecho da série com os SVGs da central (etiqueta-bf + carimbo-bf), não o carimbo_promo
cta.cta(p, FIM, CTA_DUR, CTA_FRASE, transform=enq.css_transform(eu["tx"], eu["ty"], eu["sc"]), fim_fala=FIM_FALA, **kc)
p.estilo("#cta { top:590px; }")
# rima com a abertura: o fundo do cartão nasce em P&B e ganha cor (no contêiner, para não brigar com o filtro do cta)
p.anim(f'tl.fromTo("#cta-bg",{{filter:"grayscale(1)"}},{{filter:"grayscale(0)",duration:.5}},{FIM:.3f});')

# FECHO DA SÉRIE: a etiqueta-bf cai pendurada pelo barbante e balança; o carimbo-bf bate na quina dela
LE, TE_ = 380, -40                     # largura e topo da etiqueta na tela
k_ = LE / 643
xe = (1080 - LE) / 2
t_etq = FIM + .3
se = EL.usar(p, "etiqueta-bf", t_etq, FIM + CTA_DUR, anim="nenhuma", som=None, top=TE_, left=xe, largura=LE, el_id="k-etiqueta")
p.estilo(f"{se}-carimbo {{ opacity:0; }}")   # o carimbo da quina é o carimbo-bf da central, que bate depois
p.anim(f'tl.fromTo("{se}",{{opacity:1,y:-640,rotation:-10,transformOrigin:"47% 4%"}},'
       f'{{y:0,rotation:5,duration:.5,ease:"power2.in",immediateRender:false}},{t_etq:.3f});',
       f'tl.to("{se}",{{rotation:-3.5,duration:.32,ease:"sine.inOut"}},{t_etq + .5:.3f});',
       f'tl.to("{se}",{{rotation:2,duration:.28,ease:"sine.inOut"}},{t_etq + .82:.3f});',
       f'tl.to("{se}",{{rotation:0,duration:.24,ease:"sine.out"}},{t_etq + 1.1:.3f});')
som(t_etq + .5, "pop_a", .45)
DC = 300 * k_ * 1.2          # um pouco maior que a quina original: o texto do carimbo fica legível
cxc, cyc = xe + 448 * k_ + 14, TE_ + 830 * k_ + 12
t_car = t_etq + .95
EL.usar(p, "carimbo-bf", t_car, FIM + CTA_DUR, anim="carimbo", rotacao=12, left=cxc - DC / 2, top=cyc - DC / 2,
        largura=DC, el_id="k-carimbo", som="impacto", vol=.55)
p.anim(f'tl.to(["#cta","{se}"],{{x:-8,duration:.04,yoyo:true,repeat:3,ease:"none"}},{t_car + .16:.3f});')

# ---------- música: entra seca na virada; some no clímax (rádio sozinho) e volta seca na virada da 04 ----------
MEDIA_START = 10.22   # batida (librosa, 112 bpm); a janela 10,2-48 s fica antes do breque de 52-55 s da faixa
m = lambda t: MEDIA_START + t - VIRADA
DUCK = (m(T0["10"]) - .25, m(FIM))               # -8 dB sob a frase-síntese (receita do mix.md)
MUDO = (m(CLIMAX) - .03, m(VOLTA))               # sem música durante o rádio do clímax
mus_b = RAIZ / "assets/audio/musica_b.wav"
env = (f"(1-0.6*clip((t-{DUCK[0]:.3f})/0.25,0,1)*clip(({DUCK[1]:.3f}-t)/0.25,0,1))"
       f"*(1-clip((t-{MUDO[0]:.3f})/0.03,0,1)*clip(({MUDO[1]:.3f}-t)/0.02,0,1))")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(RAIZ / "assets/audio/musica.wav"), "-af", f"volume='{env}':eval=frame",
                str(mus_b)], check=True)
p.musica("assets/audio/musica_b.wav", media_start=MEDIA_START, volume=.11, fade_in=.01, fade_out=.8, start=VIRADA)

TOTAL = round(FIM + CTA_DUR, 3)
p.salvar(TOTAL, extra=dict(edl=[{k: v for k, v in c.items() if k != "words"} for c in E], enquadramento=enquad))

# ---------- sons.json: eventos desta versão ----------
sj = RAIZ / "assets/audio/sons.json"
reg = json.loads(sj.read_text())
for k in reg:
    reg[k].pop("eventos", None)
reg.setdefault("voz_radio_climax", dict(
    fonte=f"assets/footage/R05.mp4 {c3['source_in']:.2f} + {VOLTA - CLIMAX:.3f} s; cama: Rádio Ruim #2 (-26 dB, loop)",
    sync=0.0, dur=round(VOLTA - CLIMAX, 3), modo="faixa", cadeia="intervenha_ds.efeitos.CADEIA_RADIO (igual à voz_radio)",
    volume_na_pagina=.40))
for s_ in sorted(p.sons, key=lambda x: x["t"]):
    reg.setdefault(s_["nome"], {}).setdefault("eventos", []).append(dict(t=s_["t"], inicio=s_["inicio"], volume=s_["volume"]))
reg["musica"].update(media_start=MEDIA_START, start=round(VIRADA, 3), volume=.11,
                     mudo=[round(CLIMAX, 3), round(VOLTA, 3)])
sj.write_text(json.dumps(reg, ensure_ascii=False, indent=1))

n_sfx = len([s_ for s_ in p.sons if not s_["nome"].startswith("voz_radio")])
print("total", TOTAL, "cortes", len(tl), "legendas", len(G), "sfx", n_sfx, f"({n_sfx / TOTAL * 60:.0f}/min)")
print("reganchos", p.meta.get("reganchos"))
print("elementos", [(e["id"], e["t0"], e["t1"]) for e in p.meta.get("elementos", [])])
