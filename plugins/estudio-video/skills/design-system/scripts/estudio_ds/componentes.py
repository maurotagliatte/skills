"""Componentes ilustrativos animados (HTML/SVG + GSAP), generalizados do Reel Rabdomiólise.

Faixa de uso: y 170-640 (acima da cabeça). Cartão em texto translúcida, texto fundo, acentos acento/realce,
destaque só no elemento "quente". Regra: o componente nasce na palavra (t da palavra, ou até 2 quadros antes),
diz algo que a fala sozinha não mostra e nada que ela não disse. Todo bloco técnico pede um componente.

Todas as funções recebem `p` (Pagina), o intervalo [t0, t1) em que o cartão fica no ar e os instantes das
palavras que disparam cada item (use edl.tempo_da_palavra). Cada uma agenda o próprio SFX.
"""
from __future__ import annotations

import html as _h
import math
import re

from . import tokens as T

E = _h.escape

CSS = """
.card { position:absolute; left:90px; right:90px; padding:30px 36px; border-radius:30px; background:var(--cartao); color:var(--fundo);
  box-shadow:0 18px 50px rgba(0,0,0,.28); font-family:"Texto"; display:flex; flex-direction:column; gap:18px; }
.card .row { display:flex; justify-content:space-between; align-items:baseline; }
.card .tag { font-weight:700; font-size:34px; letter-spacing:.12em; color:var(--realce); }
.card .big { font-family:"Titulo"; font-weight:600; font-size:72px; letter-spacing:-.02em; }
.card .small { font-size:34px; color:var(--apoio-claro); }
.bar { position:relative; height:26px; border-radius:13px; background:color-mix(in srgb, var(--fundo) 18%, transparent); }
.bar .fill { position:absolute; left:0; top:0; bottom:0; width:0; border-radius:13px; background:linear-gradient(90deg,var(--acento),var(--destaque)); }
.bar .mark { position:absolute; top:-24px; width:72px; height:72px; border-radius:50%; background:var(--destaque); color:#fff; font:700 48px "Texto"; display:flex; align-items:center; justify-content:center; }
.mon { align-items:center; flex-direction:row; justify-content:center; gap:28px; left:150px; right:150px; }
.mon .q { font-family:"Titulo"; font-style:italic; font-weight:500; font-size:70px; color:var(--realce); }
.chain { position:absolute; left:50px; right:50px; display:flex; align-items:center; justify-content:center; gap:10px; flex-wrap:nowrap; }
.chip { padding:20px 22px; border-radius:22px; background:color-mix(in srgb, var(--texto) 86%, transparent); color:var(--fundo); font:700 34px "Texto"; white-space:nowrap; box-shadow:0 12px 30px rgba(0,0,0,.25); }
.chip.hot { background:var(--destaque); }
.arr { color:#fff; font:700 40px "Texto"; text-shadow:0 2px 12px rgba(0,0,0,.5); }
.ecg { left:60px; right:60px; padding:26px 30px 22px; }
.ecg .lbls { display:flex; justify-content:space-between; font-size:32px; font-weight:700; }
.ecg .l0 { color:var(--linha); } .ecg .l1 { color:var(--acento); } .ecg .l2 { color:var(--destaque-claro); }
.ttl { font-family:"Titulo"; font-weight:600; font-size:64px; letter-spacing:-.02em; }
.li { font-size:44px; font-weight:600; display:flex; gap:18px; align-items:center; }
.li b { width:58px; height:58px; border-radius:50%; display:inline-flex; align-items:center; justify-content:center; font-size:34px; flex:none; }
.li.x b { background:var(--destaque); } .li.ok b { background:var(--ok); }
.pills { display:flex; flex-wrap:wrap; gap:14px; }
.pill { align-self:flex-start; padding:16px 30px; border-radius:40px; background:var(--realce); color:var(--texto); font:700 40px "Texto"; }
"""

ENTRADA = '{opacity:0,y:-30,scale:.94},{opacity:1,y:0,scale:1,duration:.35,ease:"back.out(1.6)"}'
ITEM = '{opacity:0,y:20,scale:.85},{opacity:1,y:0,scale:1,duration:.28,ease:"back.out(2)"}'


SEGURAR_S = 0.8  # o último item precisa ficar >= 0,8 s no ar (o `check` acusa line_unread abaixo de 0,4 s)


def _sv(p, id, t, nome, vol):
    """SFX + evento visual do item (o QA confere se todo som tem evento a até 0,2 s)."""
    p.som(t, nome, vol)
    p.evento(t, "item", id)


def _segurar(id, t_ultimo, t1):
    if t1 - t_ultimo < SEGURAR_S:
        print(f"AVISO {id}: último item fica só {t1 - t_ultimo:.2f} s no ar; estenda t1 até {t_ultimo + SEGURAR_S:.2f} "
              f"(o cartão pode atravessar o corte) ou adiante o item")


QUADRO0 = '{scale:1.06},{scale:1,duration:.35,ease:"power2.out"}'


def _entrada(p, sel, t0, entrada=ENTRADA):
    """Componente que nasce no quadro 0 (tarja de gancho) já está visível: só assenta na escala. Entrar com
    opacity 0 no quadro 0 deixava o gancho mudo sem texto no 1º quadro (reel-gravacao-2611, bf-b)."""
    if t0 < 1.5 / T.FPS:
        p.anim(f'tl.fromTo("{sel}",{QUADRO0},0);')
    else:
        p.anim(f'tl.fromTo("{sel}",{entrada},{t0:.3f});')


def _card(p, id, t0, t1, inner, top, cls="card", som="woosh_a", vol=.5, style=""):
    p.estilo(CSS)
    sel = p.el(inner, t0, t1 - t0, id=id, cls=cls, style=f"top:{top}px;{style}")
    _entrada(p, sel, t0)
    if som:
        _sv(p, id, t0, som, vol)
    return sel


def barra(p, id, t0, t1, rotulo, valor, sub_esq="", sub_dir="", t_marca=None, ate=0.9, top=210, marca="?"):
    """Cartão com barra de progresso que enche até `ate` e um marcador (pop) em t_marca. Ex.: maratona 42 km."""
    left = f"calc({ate * 100:.0f}% - 34px)"
    inner = (f'<div class="row"><span class="tag">{E(rotulo)}</span><span class="big">{E(valor)}</span></div>'
             f'<div class="bar"><div class="fill"></div><div class="mark" style="left:{left}">{E(marca)}</div></div>'
             + (f'<div class="row small"><span>{E(sub_esq)}</span><span>{E(sub_dir)}</span></div>' if sub_esq or sub_dir else ""))
    sel = _card(p, id, t0, t1, inner, top)
    tm = t_marca if t_marca is not None else t1 - 0.6
    p.anim(f'tl.fromTo("{sel} .fill",{{width:"0%"}},{{width:"{ate * 100:.0f}%",duration:{max(tm - t0 - 0.3, .3):.2f},ease:"none"}},{t0 + 0.3:.2f});',
           f'tl.fromTo("{sel} .mark",{{opacity:0,scale:0}},{{opacity:1,scale:1,duration:.3,ease:"back.out(3)"}},{tm:.2f});')
    _sv(p, id, tm, "pop_b", .55)
    _segurar(id, tm, t1)
    return sel


def monitor(p, id, t0, t1, texto, t_texto, top=230):
    """Monitor com traço que se desenha e uma pergunta que salta (bipe)."""
    inner = ('<svg viewBox="0 0 300 110" width="420" height="154"><rect x="4" y="4" width="292" height="102" rx="16" fill="none" style="stroke:var(--realce)" stroke-width="5"/>'
             '<path class="ln" pathLength="1" d="M20,60 L80,60 L95,40 L105,80 L118,22 L130,92 L142,60 L280,60" fill="none" style="stroke:var(--acento)" stroke-width="6" stroke-linejoin="round"/></svg>'
             f'<div class="q">{E(texto)}</div>')
    sel = _card(p, id, t0, t1, inner, top, cls="card mon", som="woosh_b")
    p.anim(f'tl.fromTo("{sel} .ln",{{strokeDasharray:1,strokeDashoffset:1}},{{strokeDashoffset:0,duration:1.1,ease:"none"}},{t0 + 0.1:.3f});',
           f'tl.fromTo("{sel} .q",{{opacity:0,scale:.6}},{{opacity:1,scale:1,duration:.3,ease:"back.out(2.5)"}},{t_texto:.3f});')
    _sv(p, id, t_texto, "beep_b", .45)
    _segurar(id, t_texto, t1)
    return sel


def cadeia(p, id, t0, t1, itens: list[tuple[str, float]], top=260, quente_ultimo=True):
    """Chips em cadeia com setas (mecanismo): [(texto, t_palavra), ...]. Até 4 itens curtos cabem em 1080 px."""
    p.estilo(CSS)
    n = len(itens)
    inner = "".join(f'<div class="chip c{i}{" hot" if quente_ultimo and i == n - 1 else ""}">{E(t)}</div>'
                    + (f'<div class="arr a{i}">→</div>' if i < n - 1 else "") for i, (t, _) in enumerate(itens))
    sel = p.el(inner, t0, t1 - t0, id=id, cls="chain", style=f"top:{top}px")
    for i, (_, t) in enumerate(itens):
        p.anim(f'tl.fromTo("{sel} .c{i}",{ITEM},{t:.3f});')
        if i:
            p.anim(f'tl.fromTo("{sel} .a{i - 1}",{{opacity:0,x:-14}},{{opacity:1,x:0,duration:.2}},{t - 0.12:.3f});')
        ultimo = i == n - 1 and quente_ultimo
        _sv(p, id, t, "drop" if ultimo else ("pop_a" if i % 2 else "pop_b"), .5 if ultimo else .45)
    _segurar(id, itens[-1][1], t1)
    return sel


def _ecg_paths():
    def beat(x, t_amp=28, qrs_w=10, base=130):
        return [(x, base), (x + 20, base - 8), (x + 30, base), (x + 44, base), (x + 48, base + 12), (x + 48 + qrs_w / 2, base - 90),
                (x + 52 + qrs_w, base + 22), (x + 56 + qrs_w, base), (x + 80, base), (x + 100, base - t_amp), (x + 120, base), (x + 140, base)]
    seg1 = beat(0) + beat(140)[1:]
    seg2 = beat(280, t_amp=70)[1:] + beat(420, t_amp=80, qrs_w=34)[1:]
    seg3 = [(560 + i * 6, 130 + 26 * math.sin(i * 1.3) * (1 - i / 60) + 8 * math.sin(i * 3.1)) for i in range(0, 61)]
    f = lambda pts: "M" + " L".join(f"{x:.0f},{y:.0f}" for x, y in pts)
    return f(seg1), f(seg2), f(seg3)


def ecg(p, id, t0, t1, rotulos: tuple[str, str, str], t1_trecho: float, t2_trecho: float, bipes: int = 3, top=200):
    """ECG em 3 trechos que se desenham (stroke-dashoffset): normal -> alterado (t1_trecho) -> parada (t2_trecho).
    Os rótulos são o que ELA disse (ex.: "sinusal", "T apiculada · QRS largo", "PCR")."""
    p1, p2, p3 = _ecg_paths()
    inner = (f'<svg viewBox="0 0 930 200" width="900" height="194"><g fill="none" stroke-width="6" stroke-linejoin="round" stroke-linecap="round">'
             f'<path class="e0" pathLength="1" d="{p1}" style="stroke:var(--fundo)"/><path class="e1" pathLength="1" d="{p2}" style="stroke:var(--acento)"/>'
             f'<path class="e2" pathLength="1" d="{p3}" style="stroke:var(--destaque)"/></g></svg>'
             '<div class="lbls">' + "".join(f'<span class="l{i}">{E(r)}</span>' for i, r in enumerate(rotulos)) + '</div>')
    sel = _card(p, id, t0, t1, inner, top, cls="card ecg", som=None)
    dash = '{strokeDasharray:1,strokeDashoffset:1}'
    p.anim(f'tl.fromTo("{sel} .e0",{dash},{{strokeDashoffset:0,duration:{max(t1_trecho - t0 - 0.3, .3):.2f},ease:"none"}},{t0 + 0.1:.3f});',
           f'tl.fromTo("{sel} .e1",{dash},{{strokeDashoffset:0,duration:{max(t2_trecho - t1_trecho - 0.2, .3):.2f},ease:"none"}},{t1_trecho - 0.2:.3f});',
           f'tl.fromTo("{sel} .e2",{dash},{{strokeDashoffset:0,duration:1.3,ease:"none"}},{t2_trecho:.3f});')
    for c, t in (("l0", t0 + 0.4), ("l1", t1_trecho), ("l2", t2_trecho)):
        p.anim(f'tl.fromTo("{sel} .{c}",{{opacity:0,y:10}},{{opacity:1,y:0,duration:.25}},{t:.3f});')
    for k in range(bipes):  # bipe de monitor no ritmo normal
        _sv(p, id, t0 + 0.4 + k * (t1_trecho - t0 - 0.4) / max(bipes, 1), "beep_a", .35)
    _sv(p, id, t1_trecho, "beep_b", .45)
    _sv(p, id, t2_trecho, "drop", .5)
    _segurar(id, t2_trecho, t1)
    return sel


def check_x(p, id, t0, t1, titulo, t_titulo, itens: list[tuple[bool, str, float]], top=210):
    """Título + linhas com ✓/✕ que entram na palavra: [(certo?, texto, t), ...]. Ex.: gluconato não baixa K⁺ / estabiliza."""
    inner = f'<div class="ttl">{E(titulo)}</div>' + "".join(
        f'<div class="li {"ok" if ok else "x"} i{i}"><b>{"✓" if ok else "✕"}</b> {E(txt)}</div>' for i, (ok, txt, _) in enumerate(itens))
    p.estilo(CSS)
    sel = p.el(inner, t0, t1 - t0, id=id, cls="card", style=f"top:{top}px")
    p.anim(f'tl.fromTo("{sel}",{ENTRADA},{t_titulo:.3f});')
    _sv(p, id, t_titulo, "slide", .45)
    for i, (ok, _, t) in enumerate(itens):
        p.anim(f'tl.fromTo("{sel} .i{i}",{{opacity:0,x:-30}},{{opacity:1,x:0,duration:.25}},{t:.3f});')
        _sv(p, id, t, "pop_a" if ok else "pop_b", .45)
    _segurar(id, itens[-1][2] if itens else t_titulo, t1)
    return sel


def pilulas(p, id, t0, t1, titulo, itens: list[tuple[str, float]], top=190):
    """Título + pílulas realce que entram uma a uma na palavra (lista de fármacos, sinais, passos)."""
    inner = f'<div class="ttl">{E(titulo)}</div><div class="pills">' + "".join(
        f'<div class="pill p{i}">{E(t)}</div>' for i, (t, _) in enumerate(itens)) + "</div>"
    sel = _card(p, id, t0, t1, inner, top, som="woosh_a", vol=.45)
    for i, (_, t) in enumerate(itens):
        p.anim(f'tl.fromTo("{sel} .p{i}",{ITEM},{t:.3f});')
        _sv(p, id, t, "pop_a" if i % 2 else "pop_b", .45)
    _segurar(id, itens[-1][1] if itens else t0, t1)
    return sel


def cartao(p, id, t0, t1, titulo, linhas: list[str] = (), top=210, som="woosh_a"):
    """Cartão simples: título serif + linhas curtas. Para frase-síntese ou definição."""
    inner = f'<div class="ttl">{E(titulo)}</div>' + "".join(f'<div class="li">{E(l)}</div>' for l in linhas)
    return _card(p, id, t0, t1, inner, top, som=som)



CSS_TITULO = """
.tcap { position:absolute; left:80px; right:80px; display:flex; flex-direction:column; align-items:center; gap:18px; color:var(--branco);
  pointer-events:none; }
.tcap .tt { font-family:"Titulo"; font-weight:600; font-size:var(--tt-px,60px); line-height:1.08; letter-spacing:-.02em; text-align:center;
  text-shadow:0 3px 22px rgba(26,18,16,.6), 0 0 10px rgba(26,18,16,.3); }
.tcap .tt em { font-style:italic; font-weight:600; color:var(--destaque); text-shadow:none; padding:0 .16em .02em .12em; border-radius:12px;
  background:var(--realce); box-shadow:0 6px 18px rgba(0,0,0,.22); }
.tcap .row { position:relative; display:flex; align-items:center; gap:18px; height:64px; }
.tcap .chip { position:relative; height:56px; min-width:104px; padding:0 22px; border-radius:28px; background:var(--destaque); color:var(--fundo);
  font:700 34px "Texto"; display:flex; align-items:center; justify-content:center; box-shadow:0 8px 22px rgba(0,0,0,.25); overflow:hidden; }
.tcap .chip .k { position:absolute; inset:0; display:flex; align-items:center; justify-content:center; }
.tcap .slot { position:relative; height:64px; overflow:hidden; }
.tcap .nome { position:absolute; left:0; top:0; height:64px; display:flex; align-items:center; white-space:nowrap;
  font:600 40px "Texto"; letter-spacing:-.01em; color:var(--fundo); text-shadow:0 2px 16px rgba(26,18,16,.65); }
.tcap .prog { display:flex; gap:8px; }
.tcap .prog i { display:block; width:64px; height:6px; border-radius:3px; background:var(--realce); box-shadow:0 1px 6px rgba(0,0,0,.25); }
"""


def titulo_capitulos(p, id, t0, t1, titulo_html, capitulos: list[tuple[str, float]], t_contador: float | None = None,
                     piscar: tuple[float, ...] = (), top: int = 260, tamanho: int = 60, som: str | None = "slide",
                     som_item: str | None = "pop_a", vol: float = .45):
    """Manchete fixa no topo + chip de capítulo "n/N" com barra de progresso (TECNICAS.md, T3, versão tela cheia).

    - `titulo_html`: a manchete (fica de t0 a t1, sem animação de entrada: é o gancho mudo). `None` ou "" = só o
      chip de capítulo (n/N + nome + progresso), sem manchete. Aceita <br> e uma
      palavra-tese em <em> (destaque itálico sobre pílula realce: destaque pura sobre o vídeo dá contraste 1,5:1).
    - `t_contador`: o chip "1/N" e os traços de progresso entram nessa palavra (ex.: "Primeiro ponto"); nunca antes
      de ela dizer a numeração. Sem ele, entram no 1º capítulo.
    - `capitulos`: [(nome, t)]. Em t (1ª palavra do capítulo) o nome entra (x 40→0, back.out) e o anterior sai
      (x -40, .2 s antes); o chip troca o número e o traço atual vira destaque (os outros ficam realce).
      SFX: `som` em t - .2 e `som_item` em t.
    - `piscar`: pulsos da manchete (fecho do argumento)."""
    p.estilo(CSS_TITULO)
    n = len(capitulos)
    largura = max((len(nm) for nm, _ in capitulos), default=8) * 24 + 16
    nums = "".join(f'<span class="k k{i}">{i + 1}/{n}</span>' for i in range(n))
    nomes = "".join(f'<div class="nome m{i}">{E(nm)}</div>' for i, (nm, _) in enumerate(capitulos))
    prog = "".join("<i></i>" for _ in range(n))
    tt = f'<div class="tt" style="--tt-px:{tamanho}px">{titulo_html}</div>' if titulo_html else ""
    inner = (f'{tt}<div class="row"><div class="chip">{nums}</div><div class="slot" style="width:{largura}px">{nomes}</div>'
             f'<div class="prog">{prog}</div></div>')
    sel = p.el(inner, t0, t1 - t0, id=id, cls="tcap", style=f"top:{top}px", tipo="titulo")
    t_ini = t_contador if t_contador is not None else (capitulos[0][1] if capitulos else t0)
    p.anim(f'tl.set("{sel} .row",{{opacity:0}},{t0:.3f});', f'tl.set("{sel} .nome, {sel} .k",{{opacity:0}},{t0:.3f});',
           f'tl.set("{sel} .slot",{{width:0}},{t0:.3f});',  # o nome só ocupa lugar quando o 1º capítulo começa
           f'tl.set("{sel} .k0",{{opacity:1}},{t0:.3f});',
           f'tl.fromTo("{sel} .row",{{opacity:0,y:-12}},{{opacity:1,y:0,duration:.28,ease:"back.out(2)"}},{t_ini:.3f});',
           f'tl.to("{sel} .prog i:nth-child(1)",{{backgroundColor:"{T.DESTAQUE}",duration:.2}},{t_ini:.3f});')
    if som_item and (not capitulos or t_ini < capitulos[0][1] - .3):
        _sv(p, id, t_ini, som_item, vol)
    for i, (_, t) in enumerate(capitulos):
        if i:
            p.anim(f'tl.to("{sel} .m{i - 1}",{{x:-40,opacity:0,duration:.2,ease:"power2.in"}},{t - .2:.3f});',
                   f'tl.to("{sel} .k{i - 1}",{{y:-40,opacity:0,duration:.2,ease:"power2.in"}},{t - .2:.3f});',
                   f'tl.fromTo("{sel} .k{i}",{{y:40,opacity:0}},{{y:0,opacity:1,duration:.28,ease:"back.out(2)"}},{t:.3f});',
                   f'tl.to("{sel} .prog i:nth-child({i})",{{backgroundColor:"{T.REALCE}",duration:.2}},{t:.3f});',
                   f'tl.to("{sel} .prog i:nth-child({i + 1})",{{backgroundColor:"{T.DESTAQUE}",duration:.2}},{t:.3f});')
        if i == 0:
            p.anim(f'tl.to("{sel} .slot",{{width:{largura},duration:.25,ease:"power2.out"}},{t - .05:.3f});')
        p.anim(f'tl.fromTo("{sel} .m{i}",{{x:40,opacity:0}},{{x:0,opacity:1,duration:.28,ease:"back.out(2)"}},{t:.3f});',
               f'tl.to("{sel} .chip",{{scale:1.15,duration:.14,yoyo:true,repeat:1,ease:"power2.out"}},{t:.3f});')
        if som:
            p.som(t - .2, som, vol)
        if som_item:
            p.som(t, som_item, vol)
        p.evento(t, "item", f"{id}-cap{i + 1}")
    for t in piscar:
        p.anim(f'tl.to("{sel} .tt",{{scale:1.05,duration:.16,yoyo:true,repeat:1,ease:"power2.out"}},{t:.3f});')
        p.evento(t, "item", f"{id}-pisca")
    return sel



# ---------- generalizados dos 3 Reels Black Friday (reel-gravacao-2611, bf-b, bf-c), 26/11/2026 ----------

CSS_GANCHO = """
.tarja { position:absolute; left:120px; right:120px; display:flex; justify-content:center; align-items:baseline; gap:22px;
  padding:22px 30px; border-radius:26px; background:var(--cartao); color:var(--fundo); box-shadow:0 18px 50px rgba(0,0,0,.28); }
.tarja .a { font:600 76px "Titulo"; letter-spacing:-.02em; color:var(--destaque-claro); white-space:nowrap; }
.tarja .vs { font:italic 500 50px "Titulo"; color:var(--realce); }
.tarja .b { font:700 50px "Texto"; color:var(--fundo); white-space:nowrap; }
.gch { position:absolute; left:110px; right:110px; padding:26px 34px 30px; background:var(--fundo); color:var(--texto);
  border-radius:8px; transform:rotate(-2deg); box-shadow:0 18px 50px rgba(0,0,0,.35); text-align:center; }
.gch .s { font:600 40px "Texto"; letter-spacing:.02em; color:var(--texto-suave); }
.gch .b { position:relative; display:inline-block; white-space:nowrap; font:600 68px/1.1 "Titulo"; letter-spacing:-.025em; }
.gch .hl { position:absolute; left:-10px; right:-10px; bottom:-6px; height:10px; border-radius:5px; background:var(--destaque);
  transform-origin:0 50%; transform:scaleX(0); }
.pil { position:absolute; left:0; right:0; display:flex; justify-content:center; }
.pil span { padding:22px 46px; border-radius:60px; background:var(--realce); color:var(--texto); font:800 64px "Texto"; letter-spacing:.04em;
  box-shadow:0 14px 36px rgba(0,0,0,.28); }
"""


def tarja(p, id, t0, t1, forte, fraco, sep="x", t_forte=None, t_fraco=None, top=250, som="woosh_a", vol=.5):
    """Tarja de gancho "FORTE x fraco" (ex.: INFARTO x dor muscular). Com t0 = 0 já está no quadro 0 (o gancho se
    lê sem som); pulsa cada lado na palavra (t_forte, t_fraco)."""
    p.estilo(CSS_GANCHO)
    sel = p.el(f'<span class="a">{E(forte)}</span><span class="vs">{E(sep)}</span><span class="b">{E(fraco)}</span>',
               t0, t1 - t0, id=id, cls="tarja", style=f"top:{top}px")
    _entrada(p, sel, t0)
    if som:
        _sv(p, id, t0, som, vol)
    for c, t in (("a", t_forte), ("b", t_fraco)):
        if t is not None:
            p.anim(f'tl.fromTo("{sel} .{c}",{{scale:1}},{{scale:1.08,duration:.17,yoyo:true,repeat:1,ease:"power2.out"}},{t:.3f});')
            p.evento(t, "item", f"{id}-{c}")
    return sel


def tarja_papel(p, id, t0, t1, linha, destaque, t_destaque=None, t_tremer=None, top=210, som="woosh_a", vol=.5,
                caneta_no_destaque=True):
    """Recado em papel (linha pequena + destaque serif sublinhado em destaque na palavra). Ex. bf-b: "todos somos
    médicos, mas não seja o / médico do dia seguinte". `caneta_no_destaque`: o destaque vira destaque (a única cor
    num quadro P&B). `t_tremer`: tremida curta (palavra de conflito, "criticar")."""
    p.estilo(CSS_GANCHO)
    sel = p.el(f'<div class="s">{E(linha)}</div><div class="b"><span class="hl"></span>{E(destaque)}</div>',
               t0, t1 - t0, id=id, cls="gch", style=f"top:{top}px")
    _entrada(p, sel, t0)
    if som:
        _sv(p, id, t0, som, vol)
    if t_destaque is not None:
        p.anim(f'tl.fromTo("{sel} .hl",{{scaleX:0}},{{scaleX:1,duration:.55,ease:"power2.out"}},{t_destaque:.3f});',
               f'tl.fromTo("{sel} .b",{{scale:1}},{{scale:1.05,duration:.18,yoyo:true,repeat:1,ease:"power2.out"}},{t_destaque:.3f});')
        if caneta_no_destaque:
            p.anim(f'tl.fromTo("{sel} .b",{{color:"{T.TEXTO}"}},{{color:"{T.DESTAQUE}",duration:.25}},{t_destaque:.3f});')
        p.evento(t_destaque, "item", f"{id}-destaque")
    if t_tremer is not None:
        p.anim(f'tl.to("{sel}",{{x:-14,duration:.05,yoyo:true,repeat:3,ease:"none"}},{t_tremer:.3f});')
        p.evento(t_tremer, "item", f"{id}-treme")
    return sel


def pilula(p, id, t0, t1, texto, top=270, som="pop_a", vol=.45):
    """Pílula realce solta, grande, com pop (ex.: "O PRONTUÁRIO" no corte que responde a pergunta do gancho)."""
    p.estilo(CSS_GANCHO)
    sel = p.el(f'<span>{E(texto)}</span>', t0, t1 - t0, id=id, cls="pil", style=f"top:{top}px")
    p.anim(f'tl.fromTo("{sel} span",{{opacity:0,scale:.4}},{{opacity:1,scale:1,duration:.3,ease:"back.out(2.6)"}},{t0:.3f});')
    if som:
        _sv(p, id, t0, som, vol)
    return sel


CSS_ETIQUETA = """
.etq { position:absolute; }
.etq .tag { position:absolute; inset:0; border-radius:28px; background:var(--texto); color:var(--fundo); box-shadow:0 18px 50px rgba(0,0,0,.3);
  transform:rotate(-4deg); }
.etq .furo { position:absolute; left:30px; top:50%; width:28px; height:28px; margin-top:-14px; border-radius:50%; background:var(--fundo); opacity:.9; }
.etq .f1, .etq .f2 { position:absolute; inset:0 0 0 50px; display:flex; flex-direction:column; justify-content:center; align-items:center; }
.etq .sem { font:600 34px "Texto"; letter-spacing:.14em; color:var(--realce); margin-bottom:6px; white-space:nowrap; }
.etq .bf { font-family:"Titulo"; font-weight:600; line-height:1; letter-spacing:-.02em; text-align:center; white-space:nowrap; }
.etq .vs2 { font:800 58px/1.05 "Texto"; letter-spacing:.03em; text-align:center; color:var(--realce); }
.etq .risco { position:absolute; left:40px; right:40px; top:50%; height:12px; margin-top:6px; border-radius:6px; background:var(--destaque);
  transform-origin:0 50%; transform:rotate(-8deg) scaleX(0); }
.etq .zero { position:absolute; right:-36px; top:-46px; width:150px; height:150px; border-radius:50%; display:flex; align-items:center;
  justify-content:center; font:800 52px "Texto"; transform:rotate(10deg); box-shadow:0 12px 30px rgba(0,0,0,.3); }
.etq .zero.q { background:var(--destaque); color:#fff; } .etq .zero.f { background:var(--realce); color:var(--texto); }
"""


def etiqueta_riscada(p, id, t0, t1, sobre, titulo_html, t_titulo=None, t_risco=None, selo="-0%", t_selo=None,
                     verso_html=None, t_verso=None, top=290, largura=560, altura=220, tamanho=80, entrada="cai",
                     selo_quente=True, som="woosh_b", vol=.5):
    """Etiqueta de preço (BLACK FRIDAY) que é riscada na palavra e ganha um selo (-0%). Ex. A/C: "SEMANA DA / BLACK
    FRIDAY" riscada em "desconto". Com `verso_html` ela vira (rotationX) em t_verso para outro texto (bf-b: "PASSAGEM
    DE PLANTÃO -0%"). `titulo_html` aceita <br>. `t_titulo`: o título entra na palavra (antes só a moldura).
    `entrada`: "cai" (de cima, girando) ou "punch" (de 1,7x, como punch-in). Selo fora do texto (cobria o K e o M).
    `tamanho` é o máximo: a fonte do título encolhe para caber em `largura`."""
    p.estilo(CSS_ETIQUETA)
    linhas_t = [re.sub(r"<[^>]+>", "", x) for x in re.split(r"<br\s*/?>", titulo_html)]
    tamanho = int(min(tamanho, (largura - 110) / (0.64 * max(len(x) for x in linhas_t))))  # cabe na etiqueta
    f2 = f'<div class="f2"><div class="vs2">{verso_html}</div></div>' if verso_html else ""
    zero = f'<div class="zero {"q" if selo_quente else "f"}">{E(selo)}</div>' if selo else ""
    inner = (f'<div class="tag"><div class="furo"></div><div class="f1"><div class="sem">{E(sobre)}</div>'
             f'<div class="bf" style="font-size:{tamanho}px">{titulo_html}</div></div>{f2}'
             f'{"<div class=" + chr(34) + "risco" + chr(34) + "></div>" if t_risco is not None else ""}</div>{zero}')
    sel = p.el(inner, t0, t1 - t0, id=id, cls="etq",
               style=f"top:{top}px;left:{(T.W - largura) // 2}px;width:{largura}px;height:{altura}px")
    if entrada == "punch":
        p.anim(f'tl.fromTo("{sel}",{{opacity:0,scale:1.7}},{{opacity:1,scale:1,duration:.32,ease:"back.out(1.8)"}},{t0:.3f});')
    else:
        p.anim(f'tl.fromTo("{sel}",{{opacity:0,y:-40,rotation:-10}},{{opacity:1,y:0,rotation:0,duration:.4,ease:"back.out(1.6)"}},{t0:.3f});')
    if som:
        _sv(p, id, t0, som, vol)
    ultimo = t0
    if t_titulo is not None and t_titulo > t0 + .05:
        p.anim(f'tl.fromTo("{sel} .bf",{{opacity:0,scale:.7}},{{opacity:1,scale:1,duration:.3,ease:"back.out(2)"}},{t_titulo:.3f});')
        p.evento(t_titulo, "item", f"{id}-titulo"); ultimo = max(ultimo, t_titulo)
    if t_risco is not None:
        p.anim(f'tl.fromTo("{sel} .risco",{{scaleX:0}},{{scaleX:1,duration:.28,ease:"power2.out"}},{t_risco:.3f});',
               f'tl.fromTo("{sel} .tag",{{opacity:1}},{{opacity:.6,duration:.25}},{t_risco + .2:.3f});')
        _sv(p, id, t_risco, "risco", .5); ultimo = max(ultimo, t_risco)
    if verso_html:
        tv = t_verso if t_verso is not None else t0 + 1.0
        p.anim(f'tl.set("{sel} .f2",{{opacity:0}},{t0:.3f});',
               f'tl.to("{sel} .tag",{{rotationX:90,duration:.14,ease:"power2.in"}},{tv - .14:.3f});',
               f'tl.set("{sel} .f1",{{opacity:0}},{tv:.3f});', f'tl.set("{sel} .f2",{{opacity:1}},{tv:.3f});',
               f'tl.to("{sel} .tag",{{rotationX:0,duration:.16,ease:"power2.out"}},{tv:.3f});')
        p.evento(tv - .14, "item", f"{id}-vira"); ultimo = max(ultimo, tv)
    if selo:
        ts = t_selo if t_selo is not None else ((t_risco + .25) if t_risco is not None else
                                                ((t_verso + .4) if verso_html else t0 + .3))
        p.anim(f'tl.fromTo("{sel} .zero",{{opacity:0,scale:0}},{{opacity:1,scale:1,duration:.3,ease:"back.out(3)",immediateRender:false}},{ts:.3f});',
               f'tl.set("{sel} .zero",{{opacity:0}},{t0:.3f});')
        if t_risco is None or abs(ts - t_risco) > .3:
            _sv(p, id, ts, "pop_a", .45)
        else:
            p.evento(ts, "item", f"{id}-selo")
        ultimo = max(ultimo, ts)
    _segurar(id, ultimo, t1)
    return sel


CSS_CHECKLIST = """
.ck { gap:4px; }
.ck .ttl { font-size:56px; margin-bottom:6px; }
.ck .tag { margin-bottom:6px; }
.ck .ln { position:relative; display:flex; align-items:center; gap:18px; font:600 42px "Texto"; height:60px; white-space:nowrap; overflow:visible; }
.ck .bx { position:relative; width:48px; height:48px; border-radius:12px; border:4px solid var(--linha); flex:none; display:flex; align-items:center;
  justify-content:center; font:800 30px "Texto"; color:#fff; }
.ck .bx i { position:absolute; inset:0; display:flex; align-items:center; justify-content:center; font-style:normal; opacity:0; }
.ck .tx { position:relative; }
.ck .sk { display:block; height:16px; border-radius:8px; background:color-mix(in srgb, var(--linha) 22%, transparent); }
.ck .tx + .sk { position:absolute; left:66px; top:50%; margin-top:-8px; }
.ck .strike { position:absolute; left:-4px; right:-4px; top:50%; height:7px; margin-top:-3px; border-radius:4px; background:var(--destaque);
  transform-origin:0 50%; transform:scaleX(0); }
"""

_GLIFO = {"ok": "✓", "x": "✕", "?": "?"}


def checklist(p, id, t0, t1, titulo, itens: list[dict], top=250, titulo_tag=False, margem=120, som="slide", vol=.45):
    """Checklist que se preenche na fala (prontuário). Cada item é um dict:
      txt: texto ("" = linha vazia, só o esqueleto; `vazio`: largura do esqueleto em px, padrão 360)
      t: instante em que a linha entra (None = desde t0; depois de t0 ela cresce de altura 0, sem empurrar com margin)
      t_txt: o texto escreve sobre o esqueleto nessa palavra (antes, linha em branco)
      marcas: [(tipo, t)], tipo em "ok" (✓ verde), "x" (✕ destaque), "?" (borda destaque + ?), "risco" (traço destaque
              sobre o texto, linha a 50%), "pisca" (caixa pisca em destaque: "o que falta é isto").
    Ex. A: "dor torácica" riscada em "resumir" + 2 linhas vazias em "destrinchar" + "descrição da dor" ✓.
    Ex. C: "antibiótico prévio" em branco, "?" em "perguntar", texto em "antibiótico", pisca em "correr?"."""
    p.estilo(CSS); p.estilo(CSS_CHECKLIST)
    cab = f'<div class="tag">{E(titulo)}</div>' if titulo_tag else f'<div class="ttl">{E(titulo)}</div>'
    linhas = []
    for k, it in enumerate(itens):
        txt = it.get("txt", "")
        sk = f'<b class="sk" style="width:{it.get("vazio", 360)}px"></b>' if (not txt or it.get("t_txt") is not None) else ""
        tx = f'<span class="tx">{E(txt)}<i class="strike"></i></span>' if txt else ""
        gl = "".join(f'<i class="g{n}">{g}</i>' for n, g in (("ok", "✓"), ("x", "✕"), ("q", "?")))
        linhas.append(f'<div class="ln i{k}"><div class="bx">{gl}</div>{tx}{sk}</div>')
    sel = _card(p, id, t0, t1, cab + "".join(linhas), top, cls="card ck", som=som, vol=vol,
                style=f"left:{margem}px;right:{margem}px")
    ultimo = t0
    for k, it in enumerate(itens):
        li = f"{sel} .i{k}"
        t = it.get("t")
        if t is not None and t > t0 + .05:
            p.anim(f'tl.set("{li}",{{opacity:0,height:0}},{t0:.3f});',
                   f'tl.to("{li}",{{opacity:1,height:60,duration:.22,ease:"power2.out"}},{t:.3f});')
            marca_junto = any(abs(tm - t) < .15 for _, tm in it.get("marcas", []))
            if marca_junto:
                p.evento(t, "item", f"{id}-i{k}")
            else:
                _sv(p, id, t, "pop_b", .4)
            ultimo = max(ultimo, t)
        if it.get("t_txt") is not None:
            p.anim(f'tl.set("{li} .tx",{{opacity:0}},{t0:.3f});',
                   f'tl.to("{li} .sk",{{opacity:0,duration:.15}},{it["t_txt"]:.3f});',
                   f'tl.to("{li} .tx",{{opacity:1,duration:.22}},{it["t_txt"]:.3f});')
            _sv(p, id, it["t_txt"] - .05, "pop_a", .4); ultimo = max(ultimo, it["t_txt"])
        for tipo, tm in it.get("marcas", []):
            bx = f"{li} .bx"
            if tipo in ("ok", "x", "?"):
                g = {"ok": "gok", "x": "gx", "?": "gq"}[tipo]
                cor = {"ok": T.OK, "x": T.DESTAQUE, "?": None}[tipo]
                p.anim(f'tl.to("{bx} i",{{opacity:0,duration:.08}},{tm:.3f});',
                       f'tl.fromTo("{bx} .{g}",{{opacity:0,scale:.3}},{{opacity:1,scale:1,duration:.25,ease:"back.out(3)",immediateRender:false}},{tm:.3f});',
                       (f'tl.to("{bx}",{{backgroundColor:"{cor}",borderColor:"{cor}",duration:.15}},{tm:.3f});' if cor else
                        f'tl.to("{bx}",{{borderColor:"{T.DESTAQUE}",duration:.15}},{tm:.3f});'),
                       f'tl.fromTo("{bx}",{{scale:1}},{{scale:1.25,duration:.12,yoyo:true,repeat:1,immediateRender:false}},{tm:.3f});')
                if tipo == "ok":
                    _sv(p, id, tm - .06, "ok", .45)
                elif tipo == "x":
                    _sv(p, id, tm, "pop_b", .4)
                else:
                    p.evento(tm, "item", f"{id}-i{k}-?")
            elif tipo == "risco":
                p.anim(f'tl.fromTo("{li} .strike",{{scaleX:0}},{{scaleX:1,duration:.3,ease:"power2.out"}},{tm:.3f});',
                       f'tl.to("{li} .tx",{{opacity:.5,duration:.25}},{tm + .3:.3f});')
                _sv(p, id, tm, "risco", .4)
            elif tipo == "pisca":
                p.anim(f'tl.to("{bx}",{{borderColor:"{T.DESTAQUE}",backgroundColor:"color-mix(in srgb, {T.DESTAQUE} 35%, transparent)",duration:.15,yoyo:true,repeat:3}},{tm:.3f});')
                p.evento(tm, "item", f"{id}-i{k}-pisca")
            else:
                raise ValueError(f"{id}: marca desconhecida {tipo!r}")
            ultimo = max(ultimo, tm)
    _segurar(id, ultimo, t1)
    return sel


CSS_COLUNAS = """
.dd { padding:26px; }
.dd .cols { position:relative; display:flex; gap:20px; }
.dd .col { flex:1; display:flex; flex-direction:column; align-items:center; gap:8px; }
.dd .hd { font:800 34px "Texto"; letter-spacing:.14em; color:var(--realce); }
.dd .sub { font:italic 500 32px "Texto"; color:var(--apoio-claro); min-height:38px; }
.dd svg { overflow:visible; }
.dd .it { font:700 36px "Texto"; color:var(--fundo); text-align:center; height:44px; white-space:nowrap; }
.dd .it.hot { color:var(--destaque-suave); }
.dd .sep { position:absolute; left:50%; top:120px; width:80px; margin-left:-40px; text-align:center; font:800 80px "Texto"; color:var(--realce); }
"""

SILHUETA = ('<svg width="140" height="120" viewBox="0 0 150 130"><circle cx="75" cy="30" r="24" fill="none" style="stroke:var(--linha)" stroke-width="5"/>'
            '<path d="M15,128 C18,80 40,62 75,62 C110,62 132,80 135,128" fill="none" style="stroke:var(--linha)" stroke-width="5" stroke-linecap="round"/>'
            '<circle class="pt" cx="92" cy="96" r="13" fill="{cor}"/></svg>')


def duas_colunas(p, id, t0, t1, colunas: list[dict], t_col2=None, t_sep=None, t_juntar=None, sep="≠", silhueta=True,
                 top=250, margem=70):
    """Comparação lado a lado (dor 1 x dor 2). colunas = [dict(titulo="DOR 1", sub="clássica do infarto", t_sub=...,
    cor=CANETA, itens=[(texto, t, quente?)]), dict(...)]. A coluna 2 entra em t_col2 (da direita); `sep` (≠, em
    Jakarta: a Literata não tem o glifo) em t_sep. `t_juntar` ("no mesmo lugar"): os textos apagam e as silhuetas
    deslizam para o centro até os pontos de dor coincidirem. Item quente em acento claro."""
    p.estilo(CSS); p.estilo(CSS_COLUNAS)
    cores = [T.DESTAQUE, T.ACENTO]
    cols = []
    for n, c in enumerate(colunas[:2]):
        sil = f'<div class="sil s{n}">{SILHUETA.format(cor=c.get("cor", cores[n]))}</div>' if silhueta else ""
        sub = f'<div class="sub u{n}">{E(c.get("sub", ""))}</div>' if c.get("sub") is not None else ""
        its = "".join(f'<div class="it i{n}{k}{" hot" if (len(x) > 2 and x[2]) else ""}">{E(x[0])}</div>' for k, x in enumerate(c.get("itens", [])))
        cols.append(f'<div class="col c{n}"><div class="hd">{E(c.get("titulo", f"{n + 1}"))}</div>{sil}{sub}{its}</div>')
    sp = f'<div class="sep">{E(sep)}</div>' if sep else ""
    sel = _card(p, id, t0, t1, f'<div class="cols">{"".join(cols)}{sp}</div>', top, cls="card dd", som="woosh_b",
                style=f"left:{margem}px;right:{margem}px")
    ultimo = t0
    if len(colunas) > 1 and t_col2 is not None and t_col2 > t0 + .05:
        p.anim(f'tl.set("{sel} .c1",{{opacity:0}},{t0:.3f});',
               f'tl.fromTo("{sel} .c1",{{opacity:0,x:40}},{{opacity:1,x:0,duration:.3,ease:"back.out(1.6)",immediateRender:false}},{t_col2:.3f});')
        _sv(p, id, t_col2, "slide", .45); ultimo = max(ultimo, t_col2)
    if sep:
        ts = t_sep if t_sep is not None else (t_col2 + .2 if t_col2 is not None else t0)
        p.anim(f'tl.set("{sel} .sep",{{opacity:0}},{t0:.3f});',
               f'tl.fromTo("{sel} .sep",{{opacity:0,scale:.4}},{{opacity:1,scale:1,duration:.25,ease:"back.out(2.5)",immediateRender:false}},{ts:.3f});')
        p.evento(ts, "item", f"{id}-sep"); ultimo = max(ultimo, ts)
    for n, c in enumerate(colunas[:2]):
        if c.get("t_sub") is not None:
            p.anim(f'tl.fromTo("{sel} .u{n}",{ITEM},{c["t_sub"]:.3f});')
            p.evento(c["t_sub"], "item", f"{id}-u{n}")
        for k, x in enumerate(c.get("itens", [])):
            if x[1] is not None:
                p.anim(f'tl.fromTo("{sel} .i{n}{k}",{ITEM},{x[1]:.3f});')
                _sv(p, id, x[1] - .05, "pop_a" if k % 2 == 0 else "pop_b", .4); ultimo = max(ultimo, x[1])
    if t_juntar is not None and silhueta and len(colunas) > 1:
        col_w = (T.W - 2 * margem - 2 * 26 - 20) / 2
        dist = round((col_w + 20) / 2)
        p.anim(f'tl.to("{sel} .sep, {sel} .it, {sel} .sub",{{opacity:.15,duration:.25}},{t_juntar - .1:.3f});',
               f'tl.to("{sel} .s0",{{x:{dist},duration:.35,ease:"power2.inOut"}},{t_juntar - .1:.3f});',
               f'tl.to("{sel} .s1",{{x:{-dist},duration:.35,ease:"power2.inOut"}},{t_juntar - .1:.3f});',
               f'tl.fromTo("{sel} .pt",{{scale:1,transformOrigin:"50% 50%"}},{{scale:1.6,duration:.2,yoyo:true,repeat:1}},{t_juntar + .25:.3f});')
        _sv(p, id, t_juntar - .1, "woosh_b", .4); ultimo = max(ultimo, t_juntar + .25)
    _segurar(id, ultimo, t1)
    return sel


CSS_PASSAGEM = """
.duo { position:absolute; left:70px; right:70px; height:170px; }
.duo .av { position:absolute; top:0; width:170px; display:flex; flex-direction:column; align-items:center; gap:8px; }
.duo .av b { width:110px; height:110px; border-radius:50%; background:var(--cartao); border:5px solid var(--fundo); display:flex; align-items:center;
  justify-content:center; box-shadow:0 10px 30px rgba(0,0,0,.3); }
.duo .av b svg { width:64px; height:64px; }
.duo .av span { font:700 32px "Texto"; color:#fff; text-shadow:0 2px 12px rgba(0,0,0,.6); white-space:nowrap; }
.duo .sai { left:0; } .duo .entra { right:0; }
.duo .fio { position:absolute; left:175px; right:175px; top:53px; height:6px; border-radius:3px;
  background:repeating-linear-gradient(90deg, var(--fundo) 0 18px, transparent 18px 30px); opacity:.85; transform-origin:0 50%; }
.duo .bal { position:absolute; top:-6px; padding:14px 22px; border-radius:26px; background:var(--fundo); display:flex; gap:8px; box-shadow:0 10px 26px rgba(0,0,0,.28); }
.duo .bal i { width:14px; height:14px; border-radius:50%; background:var(--texto); display:block; }
.duo .b1 { left:250px; border-bottom-left-radius:6px; } .duo .b2 { right:250px; border-bottom-right-radius:6px; }
.duo .ok { position:absolute; right:4px; top:-10px; width:52px; height:52px; border-radius:50%; background:var(--ok); color:#fff;
  font:800 32px "Texto"; display:flex; align-items:center; justify-content:center; box-shadow:0 6px 16px rgba(0,0,0,.3); }
"""

PESSOA = ('<svg viewBox="0 0 64 64"><circle cx="32" cy="22" r="12" fill="none" style="stroke:var(--fundo)" stroke-width="5"/>'
          '<path d="M10,60 C12,42 22,36 32,36 C42,36 52,42 54,60" fill="none" style="stroke:var(--fundo)" stroke-width="5" stroke-linecap="round"/></svg>')


def passagem(p, id, t0, t1, rotulos=("quem sai", "quem entra"), t_conversa=None, t_fim_conversa=None, t_destaque=None,
             t_ok=None, top=200, som="woosh_a", vol=.45):
    """Passagem de plantão: dois avatares neutros ligados por um fio tracejado. `t_conversa`: balões "digitando" dos
    dois lados (some em t_fim_conversa); `t_destaque`: quem entra cresce ("próximo plantonista"); `t_ok`: ✓ em quem
    entra ("ele precisa saber"). Avatar neutro, nunca foto de colega (ética)."""
    p.estilo(CSS_PASSAGEM)
    inner = (f'<div class="fio"></div><div class="av sai"><b>{PESSOA}</b><span>{E(rotulos[0])}</span></div>'
             f'<div class="av entra"><b>{PESSOA}</b><span>{E(rotulos[1])}</span><div class="ok">✓</div></div>'
             '<div class="bal b1"><i></i><i></i><i></i></div><div class="bal b2"><i></i><i></i><i></i></div>')
    sel = p.el(inner, t0, t1 - t0, id=id, cls="duo", style=f"top:{top}px")
    p.anim(f'tl.fromTo("{sel} .sai",{{opacity:0,x:-60}},{{opacity:1,x:0,duration:.3,ease:"back.out(1.6)"}},{t0:.3f});',
           f'tl.fromTo("{sel} .entra",{{opacity:0,x:60}},{{opacity:1,x:0,duration:.3,ease:"back.out(1.6)"}},{t0 + .08:.3f});',
           f'tl.fromTo("{sel} .fio",{{scaleX:0}},{{scaleX:1,duration:.4,ease:"power2.out"}},{t0 + .15:.3f});',
           f'tl.set("{sel} .ok",{{opacity:0,scale:0}},{t0:.3f});',
           f'tl.set("{sel} .bal",{{opacity:0}},{t0:.3f});')
    if som:
        _sv(p, id, t0, som, vol)
    ultimo = t0
    if t_conversa is not None:
        p.anim(f'tl.fromTo("{sel} .b1",{{opacity:0,scale:.4,transformOrigin:"0% 100%"}},{{opacity:1,scale:1,duration:.22,ease:"back.out(2.5)",immediateRender:false}},{t_conversa:.3f});',
               f'tl.fromTo("{sel} .b2",{{opacity:0,scale:.4,transformOrigin:"100% 100%"}},{{opacity:1,scale:1,duration:.22,ease:"back.out(2.5)",immediateRender:false}},{t_conversa + .35:.3f});',
               f'tl.to("{sel} .bal i",{{y:-8,duration:.16,stagger:.06,yoyo:true,repeat:5,ease:"sine.inOut"}},{t_conversa + .1:.3f});')
        p.evento(t_conversa, "item", f"{id}-baloes"); ultimo = max(ultimo, t_conversa + .35)
        if t_fim_conversa is not None:
            p.anim(f'tl.to("{sel} .bal",{{opacity:0,duration:.2}},{t_fim_conversa:.3f});')
    if t_destaque is not None:
        p.anim(f'tl.to("{sel} .entra b",{{scale:1.18,borderColor:"{T.REALCE}",duration:.25,ease:"back.out(2)"}},{t_destaque:.3f});')
        p.evento(t_destaque, "item", f"{id}-destaque"); ultimo = max(ultimo, t_destaque)
    if t_ok is not None:
        p.anim(f'tl.to("{sel} .ok",{{opacity:1,scale:1,duration:.28,ease:"back.out(3)"}},{t_ok:.3f});')
        _sv(p, id, t_ok, "ok", .45); ultimo = max(ultimo, t_ok)
    _segurar(id, ultimo, t1)
    return sel


CSS_LINHA = """
.lt { position:absolute; left:60px; right:60px; height:190px; padding:26px 30px 0; border-radius:30px; background:var(--cartao);
  box-shadow:0 18px 50px rgba(0,0,0,.28); }
.lt .ln { position:absolute; left:90px; right:90px; top:62px; height:8px; border-radius:4px; background:color-mix(in srgb, var(--fundo) 85%, transparent); transform-origin:0 50%; }
.lt .nd { position:absolute; top:40px; width:0; }
.lt .nd b { position:absolute; left:-26px; top:0; width:52px; height:52px; border-radius:50%; background:var(--fundo); color:var(--texto);
  display:flex; align-items:center; justify-content:center; font:800 30px "Texto"; }
.lt .nd.ok b { background:var(--ok); color:#fff; } .lt .nd.x b { background:var(--destaque); color:#fff; }
.lt .nd span { position:absolute; left:-130px; width:260px; top:70px; text-align:center; font:700 32px "Texto"; color:var(--fundo); white-space:nowrap; }
.lt .nd.x span { color:var(--destaque-suave); }
"""


def linha_do_tempo(p, id, t0, t1, nos: list[tuple], t_sai=None, destino=(260, -120), top=410, som="slide", vol=.4):
    """Linha do tempo do caso: nós que entram na palavra, com marca opcional. nos = [(texto, t, marca)], marca em
    None, "ok" (✓ verde) ou "x" (✕ destaque, o nó "quente": a linha treme). Até 4 nós em 1080 px. `t_sai`: o cartão
    encolhe e voa para `destino` (dx, dy) — ex.: o caso "vai" para quem entra no plantão (bf-b)."""
    p.estilo(CSS); p.estilo(CSS_LINHA)
    n = len(nos)
    xs = [round(i / max(n - 1, 1) * .94, 3) for i in range(n)]
    inner = '<div class="ln"></div>' + "".join(
        f'<div class="nd n{i} {m or ""}" style="left:calc(90px + {x:.3f} * (100% - 180px))"><b>{_GLIFO.get(m, "") if m else ""}</b>'
        f'<span>{E(txt)}</span></div>' for i, ((txt, _, m), x) in enumerate(zip([(q[0], q[1], q[2] if len(q) > 2 else None) for q in nos], xs)))
    sel = _card(p, id, t0, t1, inner, top, cls="lt", som=som, vol=vol)
    p.anim(f'tl.set("{sel} .nd",{{opacity:0}},{t0:.3f});', f'tl.set("{sel} .ln",{{scaleX:0}},{t0:.3f});')
    ultimo = t0
    for i, (q, x) in enumerate(zip(nos, xs)):
        t, m = q[1], (q[2] if len(q) > 2 else None)
        p.anim(f'tl.to("{sel} .ln",{{scaleX:{min(1.0, x + .06):.2f},duration:.3,ease:"power2.out"}},{t - .25:.3f});',
               f'tl.fromTo("{sel} .n{i}",{{opacity:0,scale:.5}},{{opacity:1,scale:1,duration:.25,ease:"back.out(2.5)",immediateRender:false}},{t:.3f});')
        if m == "x":
            p.anim(f'tl.to("{sel}",{{x:-12,duration:.05,yoyo:true,repeat:3,ease:"none"}},{t + .05:.3f});')
        if i:
            _sv(p, id, t, {"ok": "ok", "x": "risco"}.get(m, "pop_a"), .42)
        else:
            p.evento(t, "item", f"{id}-n0")
        ultimo = max(ultimo, t)
    if t_sai is not None:
        p.anim(f'tl.to("{sel}",{{x:{destino[0]},y:{destino[1]},scale:.35,opacity:0,duration:.45,ease:"power2.in"}},{t_sai:.3f});')
        _sv(p, id, t_sai, "woosh_a", .4)
    else:
        _segurar(id, ultimo, t1)
    return sel


CSS_CARIMBO = """
.promo { position:absolute; }
.promo .selo { position:absolute; inset:0; display:flex; flex-direction:column; align-items:center; justify-content:center; gap:4px;
  border-radius:22px; box-shadow:0 22px 60px rgba(0,0,0,.4); }
.promo .borda { position:absolute; inset:12px; border-radius:14px; border:5px solid; opacity:.9; }
.promo.destaque .selo { background:var(--destaque); color:var(--fundo); } .promo.destaque .borda { border-color:var(--fundo); }
.promo.promo .selo { background:var(--promo); color:var(--texto); } .promo.promo .borda { border-color:var(--texto); }
.promo .sobre { position:relative; font:800 34px "Texto"; letter-spacing:.2em; white-space:nowrap; }
.promo .txt { position:relative; font-family:"Texto"; font-weight:800; line-height:.98; letter-spacing:.02em; text-align:center; white-space:nowrap; }
.promo-flash { position:absolute; inset:0; background:var(--fundo); opacity:0; pointer-events:none; }
"""

# sacudida de câmera: 3 quadros (x, y em px) e o retorno no 4º; scale cobre a borda que o deslocamento revelaria
SACUDIDA = ((16, -11), (-12, 9), (6, -4))


def carimbo_promo(p, id, t0, t1, selo_html, sobre=None, top=300, largura=820, altura=190, tamanho=96, rotacao=-6.0,
                  paleta="destaque", sacudir=None, flash=True, som_impacto="impacto", som_extra="pop_b", vol=.55):
    """Etiqueta/carimbo de promoção que CAI com impacto, estilo oferta de TV ("cai uma etiqueta de promoção"). Para o CTA de evento (cta.cta(..., carimbo=...)) ou no meio do vídeo, na palavra do evento.

    Queda: t0 → t0 + 0,16 s (escala 3 → 0,94, rotação `rotacao - 14` → `rotacao`, opacidade 0 → 1, power3.in); o IMPACTO
    é em t0 + 0,16: escala assenta em 1 com overshoot (back.out), flash fundo .75 → 0 em 0,2 s, sacudida de 3 quadros
    nos seletores de `sacudir` e os SFX `som_impacto` + `som_extra` (+0,08 s). Devolve (seletor, t_impacto).
    `selo_html` aceita <br> ("BLACK<br>FRIDAY" para 2 linhas maiores); a fonte encolhe para caber em `largura`.
    `paleta`: "destaque" (cor de destaque + fundo, padrão: fica na paleta e salta do fundo escurecido) ou "promo"
    (cor de promoção + texto: só quando o fundo é vermelho/quente e o destaque some nele).
    `sacudir`: lista de seletores SEM transform inline (ex.: "#cta-bg", "#cta"). Nunca um <video> com css_transform
    (conflito de transform no lint): no meio do vídeo, deixe None ou sacuda uma camada própria.
    Sem caixa registradora na biblioteca: `som_extra="pop_b"`; se o video-som achar uma, prepare como "kaching" e passe-a."""
    paleta = {"caneta": "destaque", "amarelo": "promo"}.get(paleta, paleta)   # nomes antigos
    if paleta not in ("destaque", "promo"):
        raise ValueError("paleta: 'destaque' ou 'promo'")
    p.estilo(CSS_CARIMBO)
    linhas = [re.sub(r"<[^>]+>", "", x) for x in re.split(r"<br\s*/?>", selo_html)]
    caixa = altura - 60 - (40 if sobre else 0)
    tamanho = int(min(tamanho, (largura - 110) / (0.74 * max(len(x) for x in linhas)), caixa / (len(linhas) * .98)))
    s = f'<div class="sobre">{E(sobre)}</div>' if sobre else ""
    inner = f'<div class="selo"><div class="borda"></div>{s}<div class="txt" style="font-size:{tamanho}px">{selo_html}</div></div>'
    sel = p.el(inner, t0, t1 - t0, id=id, cls=f"promo {paleta}",
               style=f"top:{top}px;left:{(T.W - largura) // 2}px;width:{largura}px;height:{altura}px")
    ti = round(t0 + .16, 3)
    p.anim(f'tl.fromTo("{sel}",{{opacity:0,scale:3,rotation:{rotacao - 14:.1f}}},'
           f'{{opacity:1,scale:.94,rotation:{rotacao:.1f},duration:.16,ease:"power3.in"}},{t0:.3f});',
           f'tl.to("{sel}",{{scale:1,duration:.3,ease:"back.out(4)"}},{ti:.3f});')
    if flash:
        fx = p.el("", ti, .25, id=f"{id}-flash", cls="promo-flash", tipo="efeito")
        p.anim(f'tl.fromTo("{fx}",{{opacity:.75}},{{opacity:0,duration:.2,ease:"power2.out"}},{ti:.3f});')
    for alvo in ([sacudir] if isinstance(sacudir, str) else (sacudir or [])):
        for k, (dx, dy) in enumerate(SACUDIDA):
            p.anim(f'tl.set("{alvo}",{{x:{dx},y:{dy},scale:1.03}},{ti + k / T.FPS:.3f});')
        p.anim(f'tl.set("{alvo}",{{x:0,y:0,scale:1}},{ti + len(SACUDIDA) / T.FPS:.3f});')
    if som_impacto:
        _sv(p, id, ti, som_impacto, vol)
    if som_extra:
        p.som(ti + .08, som_extra, .45)
    _segurar(id, ti, t1)
    return sel, ti
