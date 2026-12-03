"""Chat animado (trend "pedi pra IA..."), generalizado do Reel Trend GPT.

Balões "eu" (direita) e "ia" (esquerda) com digitando (3 pontos), texto revelado palavra a palavra,
som de envio/notificação e palavrão com TARJA destaque + bipe: escreva [[real|m@sc#r@do]] no texto.
**trecho** fica em negrito.

Atenção (ERROS.md): avatar neutro por padrão. Ícone/logo de app de terceiro (o nó do ChatGPT, por exemplo) é
marca de terceiro e precisa de decisão humana; não imite a interface de um app real.
"""
from __future__ import annotations

import html as _h
import re

CSS = """
.chat { position:absolute; left:48px; right:48px; display:flex; flex-direction:column; gap:20px; }
.chat .row { display:flex; gap:18px; align-items:flex-start; }
.chat .row.eu { justify-content:flex-end; }
.chat .gap { width:76px; flex:none; }
.chat .col { display:flex; flex-direction:column; align-items:flex-start; }
.chat .av { width:76px; height:76px; border-radius:50%; flex:none; display:flex; align-items:center; justify-content:center;
  background:var(--texto); color:var(--realce); font:800 34px "Texto"; box-shadow:0 6px 18px rgba(0,0,0,.3); }
.chat .bubble { max-width:860px; padding:24px 32px; border-radius:36px; font:500 46px/1.3 "Texto"; color:var(--texto); box-shadow:0 14px 40px rgba(0,0,0,.28); }
.chat .eu .bubble { max-width:820px; background:var(--bolha); border-bottom-right-radius:10px; }
.chat .ia .bubble { background:var(--fundo); border-top-left-radius:10px; }
.chat .w.b { font-weight:800; }
.chat .dots { display:flex; gap:10px; padding:26px 30px; border-radius:36px; border-top-left-radius:10px; background:var(--fundo); box-shadow:0 14px 40px rgba(0,0,0,.28); }
.chat .dots i { width:16px; height:16px; border-radius:50%; background:var(--texto); display:block; }
.chat .bleep { display:inline-block; background:var(--destaque); color:#fff; padding:0 12px; border-radius:10px; font-weight:800; }
"""


def palavras(txt: str) -> list[str]:
    """Texto -> spans. [[real|máscara]] vira tarja (mostra a máscara); **...** vira negrito."""
    out, bold = [], False
    for tok in txt.replace("[[", " [[").replace("]]", "]] ").split():
        if tok.startswith("[["):
            out.append(f'<span class="w bleep">{_h.escape(tok[2:-2].split("|")[-1])}</span>')
            continue
        m = re.match(r"^(\*\*)?(.*?)(\*\*)?([,.!?:;…”\"]*)$", tok)
        b0, b1 = bool(m.group(1)), bool(m.group(3))
        if b0:
            bold = True
        tok = m.group(2) + m.group(4)
        if tok in (",", ".", "!", "?") and out:
            out[-1] += f'<span class="w">{tok}</span>'
        else:
            out.append(f'<span class="w{" b" if bold else ""}">{_h.escape(tok)}</span>')
        if b1:
            bold = False
    return out


def chat(p, id, t0, t1, itens: list[tuple], topo: int | None = None, base: int = 400, avatar: str = "IA",
         som_envio="enviado", som_notif="notif", som_digitar="digit", som_bipe="bipe"):
    """itens: [("eu"|"ia", t, texto, segundos_digitando), ...]. Os nomes de som são arquivos em assets/audio/.
    Use som_*=None para não agendar. Devolve o seletor do grupo."""
    p.estilo(CSS)
    rows, first_ai = [], True
    sel = f"#{id}"
    js = []
    for i, (tipo, a, txt, td) in enumerate(itens):
        rid = f"r{i}"
        slot = ""
        if tipo == "ia":
            slot = f'<div class="av">{_h.escape(avatar)}</div>' if first_ai else '<div class="gap"></div>'
            if first_ai:
                js.append(f'tl.fromTo("{sel} .{rid} .av",{{scale:0}},{{scale:1,duration:.3,ease:"back.out(2.5)"}},{a:.2f});')
            first_ai = False
        if i:  # a linha só ocupa espaço quando chega
            js.append(f'tl.set("{sel} .{rid}",{{display:"none"}},0);')
            js.append(f'tl.set("{sel} .{rid}",{{display:"flex"}},{a:.2f});')
        ws = palavras(txt)
        dots = '<div class="dots"><i></i><i></i><i></i></div>' if tipo == "ia" else ""
        rows.append(f'<div class="row {tipo} {rid}">{slot}<div class="col">{dots}<div class="bubble">{" ".join(ws)}</div></div></div>')
        ti = a + (0.4 if tipo == "ia" else 0)
        if tipo == "ia":
            js += [f'tl.fromTo("{sel} .{rid} .dots",{{opacity:0}},{{opacity:1,duration:.1}},{a:.2f});',
                   f'tl.to("{sel} .{rid} .dots i",{{scale:.55,duration:.15,stagger:.07,yoyo:true,repeat:1}},{a:.2f});',
                   f'tl.set("{sel} .{rid} .dots",{{display:"none"}},{ti:.2f});']
        org = "100% 100%" if tipo == "eu" else "0% 0%"
        js.append(f'tl.fromTo("{sel} .{rid} .bubble",{{opacity:0,scale:.9,transformOrigin:"{org}"}},{{opacity:1,scale:1,duration:.22,ease:"back.out(2)"}},{ti:.2f});')
        js.append(f'tl.fromTo("{sel} .{rid} .w",{{opacity:0}},{{opacity:1,duration:.01,stagger:{td / max(1, len(ws)):.3f}}},{ti + 0.05:.2f});')
        if tipo == "eu" and som_envio:
            p.som(ti + td + 0.1, som_envio, .6)
            p.evento(ti + td + 0.1, "item", "enviado")
        if tipo == "ia" and som_notif:
            p.som(ti, som_notif, .3)
        if som_digitar:
            p.som(ti + 0.05, som_digitar, .3, sync=0, dur=td)
        for pos, s in enumerate(ws):
            if "bleep" in s:
                tb = ti + 0.05 + pos * td / max(1, len(ws))
                if som_bipe:
                    p.som(tb, som_bipe, .5)
                js.append(f'tl.fromTo("{sel} .{rid} .bleep",{{scale:1.7,rotation:-6}},{{scale:1,rotation:0,duration:.3,ease:"back.out(3)"}},{tb:.2f});')
                p.evento(tb, "bipe", txt)
    pos = f"top:{topo}px" if topo is not None else f"bottom:{base}px"
    p.el("".join(rows), t0, t1 - t0, id=id, cls="chat", style=pos)
    p.anim(f'tl.fromTo("{sel}",{{opacity:0,y:50}},{{opacity:1,y:0,duration:.3,ease:"power3.out"}},{t0:.2f});', *js)
    for tipo, a, *_ in itens:
        p.evento(a, "balão", tipo)
    return sel
