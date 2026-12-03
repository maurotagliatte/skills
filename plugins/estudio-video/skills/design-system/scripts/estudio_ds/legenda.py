"""Legenda em 2 níveis, sem caixa, com palavra-chave gigante (estilo de criadores de Reels educativos).

Nível 1: fala comum, fonte Titulo 500 64 px, até 3 palavras, quebra em pontuação.
Nível 2: palavra-chave gigante (Titulo 600, até 150 px; itálico 500 nas viradas) com uma linha curta na fonte
Texto 500 56 px acima. Tamanhos em `legenda` do projeto.json. Sem caixa, sem fundo: sombra de contato curta e escura (o brilho branco antigo
derrubava o contraste sobre pele/mão clara nos 3 Reels de 26/11). Entrada por fade com desfoque em 0,22 s.
Artigo solto (até 3 letras) vai junto da palavra grande. Posição: abaixo do queixo (ver enquadramento.topo_legenda).
"""
from __future__ import annotations

import html

from . import tokens as T
from .edl import norm

PONTUACAO = ",.?!:;"


def tamanho_grande(txt: str, largura: int = 880, fator: float = 0.56) -> int:
    return int(min(T.LEG_GRANDE_MAX_PX, largura / (fator * max(len(txt), 1))))


def agrupar(W: list[dict], chaves: dict[str, int], italico: set[str] | None = None, fim: float | None = None,
            max_palavras: int = T.LEG_MAX_PALAVRAS) -> list[dict]:
    """W: palavras na timeline (edl.palavras_na_timeline). chaves: token normalizado -> quantas palavras seguintes
    entram no bloco grande (ex.: {"gluconato": 2} -> "gluconato de cálcio"). italico: tokens da virada.
    Devolve grupos com s/e e (txt) ou (small, big, it)."""
    chaves = {norm(k): v for k, v in chaves.items()}
    italico = {norm(k) for k in (italico or set())}
    G: list[dict] = []
    i = 0
    while i < len(W):
        k = norm(W[i]["w"])
        if k in chaves:
            n = chaves[k]
            big = W[i:i + 1 + n]
            small: list[dict] = []
            ant = G[-1] if G else None
            if ant and "big" not in ant and len(ant["ws"]) <= 2 and big[0]["s"] - ant["ws"][0]["s"] < 1.6 \
                    and ant["ws"][-1]["w"][-1] not in PONTUACAO:
                small = G.pop()["ws"]
            st = " ".join(x["w"] for x in small)
            bt = " ".join(x["w"] for x in big)
            if 0 < len(st) <= 3:  # artigo solto vai junto da palavra grande
                bt, st = st + " " + bt, ""
            G.append(dict(ws=small + big, small=st, big=bt, it=k in italico))
            i += 1 + n
            continue
        g = [W[i]]
        i += 1
        while (i < len(W) and len(g) < max_palavras and g[-1]["w"][-1] not in PONTUACAO
               and norm(W[i]["w"]) not in chaves and W[i].get("clip") == g[-1].get("clip")):
            g.append(W[i]); i += 1
        G.append(dict(ws=g, txt=" ".join(x["w"] for x in g)))
    fim = fim if fim is not None else (W[-1]["e"] if W else 0)
    for k, g in enumerate(G):
        g["s"] = g["ws"][0]["s"]
        g["e"] = G[k + 1]["ws"][0]["s"] if k + 1 < len(G) else fim
        if g["e"] - g["ws"][-1]["e"] > 0.6:  # não segura legenda sobre pausa longa
            g["e"] = g["ws"][-1]["e"] + 0.35
    return G


def html_grupo(n: int, g: dict, topo: int, track: int) -> str:
    d = max(g["e"] - g["s"], 0.25)
    if "big" in g:
        inner = (f'<span class="s">{html.escape(g["small"])}</span>' if g["small"] else "") + \
                f'<span class="b{" it" if g["it"] else ""}" style="font-size:{tamanho_grande(g["big"])}px">{html.escape(g["big"])}</span>'
        cls, top = "cap kw", topo - 50
    else:
        inner = f'<span class="n">{html.escape(g["txt"])}</span>'
        cls, top = "cap", topo
    return (f'<div id="c{n}" class="clip {cls}" data-start="{g["s"]:.3f}" data-duration="{d:.3f}" '
            f'data-track-index="{track}" style="top:{top}px">{inner}</div>')


def js_grupo(n: int, g: dict) -> list[str]:
    out = [f'tl.fromTo("#c{n}",{{opacity:0,filter:"blur(10px)",y:12}},{{opacity:1,filter:"blur(0px)",y:0,'
           f'duration:{T.LEG_ENTRADA_S},ease:"power2.out"}},{g["s"]:.3f});']
    if "big" in g and g["small"]:  # a palavra grande entra no instante em que é dita
        bs = g["ws"][len(g["ws"]) - len(g["big"].split())]["s"]
        out.append(f'tl.fromTo("#c{n} .b",{{opacity:0,filter:"blur(12px)"}},{{opacity:1,filter:"blur(0px)",duration:.2}},{bs:.3f});')
    return out


CSS = """
.cap { position:absolute; left:130px; right:130px; display:flex; flex-direction:column; align-items:center; text-align:center; color:var(--branco);
  text-shadow: 0 2px 6px rgba(26,18,16,.55), 0 3px 28px rgba(26,18,16,.6); }  /* sem brilho branco: contraste na pele clara (A, B, C) */
.cap .n { font-family:"Titulo"; font-weight:500; font-size:64px; line-height:1.12; letter-spacing:-0.01em; }
.cap .s { font-family:"Texto"; font-weight:500; font-size:56px; letter-spacing:-0.01em; margin-bottom:-0.12em; }
.cap .b { font-family:"Titulo"; font-weight:600; line-height:1.0; letter-spacing:-0.035em; }
.cap .b.it { font-style:italic; font-weight:500; }
"""


# ---------- legenda reescrita (não literal), em blocos de 1-3 linhas ----------
# Mesmo estilo (sem caixa, 2 níveis), técnica T3 (references/tecnicas-edicao.md): texto comum na fonte Texto 700
# 52 px e o destaque (**assim**) na fonte Titulo 600 itálico até 96 px com marca-texto na cor de realce, na mesma linha ou quebrando sozinho. Cada linha entra inteira no seu instante (não palavra
# por palavra). Use quando o roteiro reescreve a fala (versão de estudo): as legendas automáticas do Instagram
# ficam ligadas para acessibilidade.

def _partes(txt: str) -> list[tuple[bool, str]]:
    out = []
    for k, pedaco in enumerate(txt.split("**")):
        if pedaco:
            out.append((k % 2 == 1, pedaco))
    return out


def tamanho_destaque(txt: str, largura: int = 880, maximo: int = 96) -> int:
    return int(min(maximo, largura / (0.56 * max(len(txt), 1))))


def html_bloco(n: int, b: dict, topo: int, track: int, base: int | None = None) -> str:
    """b = dict(s, e, linhas=[dict(txt="no plantão, **desconto não**", t=...)], italico=False).
    `base` (px a partir do topo do quadro): ancora o bloco por baixo, para blocos de 2-3 linhas não passarem da
    safe zone (y 1500); o topo continua sendo o limite de cima (abaixo do queixo) e o QA confere no snapshot."""
    d = max(b["e"] - b["s"], 0.25)
    linhas = []
    for k, ln in enumerate(b["linhas"]):
        spans = "".join(
            f'<span class="b{" it" if b.get("italico") else ""}" style="font-size:{tamanho_destaque(x)}px">{html.escape(x)}</span>' if big
            else f'<span class="s">{html.escape(x)}</span>' for big, x in _partes(ln["txt"]))
        linhas.append(f'<div class="ln l{k}">{spans}</div>')
    pos = f"top:{topo}px" if base is None else f"bottom:{1920 - base}px"
    return (f'<div id="r{n}" class="clip capr" data-start="{b["s"]:.3f}" data-duration="{d:.3f}" '
            f'data-track-index="{track}" style="{pos}">{"".join(linhas)}</div>')


def js_bloco(n: int, b: dict) -> list[str]:
    out = []
    for k, ln in enumerate(b["linhas"]):
        t = max(ln.get("t", b["s"]), b["s"])
        if k == 0 or t <= b["s"] + 1e-3:
            out.append(f'tl.fromTo("#r{n} .l{k}",{{opacity:0,filter:"blur(10px)",y:12}},{{opacity:1,filter:"blur(0px)",y:0,'
                       f'duration:{T.LEG_ENTRADA_S},ease:"power2.out"}},{t:.3f});')
        else:  # linha que entra depois: invisível até a sua palavra
            out.append(f'tl.set("#r{n} .l{k}",{{opacity:0}},{b["s"]:.3f});')
            out.append(f'tl.fromTo("#r{n} .l{k}",{{opacity:0,filter:"blur(10px)",y:12}},{{opacity:1,filter:"blur(0px)",y:0,'
                       f'duration:{T.LEG_ENTRADA_S},ease:"power2.out"}},{t:.3f});')
    return out


CSS_REESCRITA = """
.capr { position:absolute; left:100px; right:100px;  display:flex; flex-direction:column; align-items:center; gap:6px; text-align:center; color:var(--branco);
  text-shadow: 0 2px 6px rgba(26,18,16,.55), 0 3px 28px rgba(26,18,16,.6); }  /* sem brilho branco: contraste na pele clara (A, B, C) */
.capr .ln { display:flex; flex-wrap:wrap; justify-content:center; align-items:baseline; column-gap:.2em; line-height:1.08; }
.capr .s { font-family:"Texto"; font-weight:700; font-size:52px; letter-spacing:-0.01em; }
.capr .b { font-family:"Titulo"; font-weight:600; font-style:italic; letter-spacing:-0.025em; padding:0 .08em;
  background:linear-gradient(transparent 80%, color-mix(in srgb, var(--realce) 85%, transparent) 80%, color-mix(in srgb, var(--realce) 85%, transparent) 91%, transparent 91%); }
"""
