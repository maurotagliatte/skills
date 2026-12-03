"""Central de elementos: SVGs desenhados no Figma, reutilizados por id em todos os Reels (e fixos por série).

O design system diz onde procurar, onde criar e como salvar os elementos, para reutilizar em vez de gerar um novo
a cada vídeo e padronizar as séries. Central = Figma (arquivo e página em `elementos.figma` do projeto.json);
cópia local em `.estudio-video/elementos/` do projeto, com o manifesto elementos.json. Regras e passo a passo: references/central-de-elementos.md.

    from estudio_ds import elementos as EL
    EL.procurar("postit")                                   # o que já existe (id, nome, uso) antes de criar
    sel = EL.usar(p, "postit-estudo", t0, t1, campos={"titulo": "Prontuário", "linhas": ["dor", "evolução"]})
    s = EL.serie_do_reel(RAIZ)                              # série declarada no classificacao.json
    EL.regancho(p, s, t_meio, t_meio + 2.4)                 # re-gancho padrão da série no meio do vídeo
    EL.marcar_regancho(p, t, "rádio P&B na frase mais forte")   # re-gancho feito com outro efeito

Só stdlib. O SVG entra inline na página; os campos editáveis (texto) são trocados por `data-campo` ou `id`;
a animação (cair, desenhar, carimbo, entrar) é GSAP na timeline da Pagina. Elemento ou arquivo ausente não
quebra o draft: a Pagina avisa e o elemento fica de fora.
"""
from __future__ import annotations

import html as _h
import json
import re
from pathlib import Path

from . import tokens as T
from . import componentes as C

from . import projeto as _P
# .estudio-video/elementos do projeto; sem projeto, a central de exemplo vazia do plugin
PASTA = (_P.caminho(T.CFG["elementos"]["pasta"], T.CFG) if T.CFG.get("_pasta") else None) or \
    Path(__file__).resolve().parents[2] / "assets/elementos"
FIGMA_ARQUIVO = T.CFG["elementos"]["figma"].get("arquivo")   # arquivo do Figma da central (projeto.json)
FIGMA_PAGINA = T.CFG["elementos"]["figma"].get("pagina")

ANIMACOES = ("cair", "desenhar", "carimbo", "entrar", "nenhuma")
# SFX padrão por animação (todos da lista "em alta" do sfx.md; o carimbo é o único impacto, curto e agudo)
SOM = {"cair": ("pop_a", .45), "desenhar": ("slide", .4), "carimbo": ("impacto", .55), "entrar": ("woosh_a", .5), "nenhuma": None}

# Figma exporta o texto com o nome real da família: T.font_face() (na Pagina) registra os dois nomes
CSS = """
.elem { position:absolute; transform-origin:50% 50%; }
.elem svg { display:block; width:100%; height:auto; overflow:visible; }
.elem-flash { position:absolute; inset:0; background:var(--fundo); opacity:0; pointer-events:none; }
"""


def _aviso(p, msg: str) -> None:
    if p is not None and hasattr(p, "aviso"):
        p.aviso(msg)
    else:
        print("AVISO", msg)


# ---------- manifesto ----------
def manifesto(pasta=None) -> dict[str, dict]:
    """id -> entrada do assets/elementos/elementos.json. Aceita lista ou {"elementos": [...]}. Sem arquivo: {}."""
    arq = Path(pasta or PASTA) / "elementos.json"
    if not arq.exists():
        return {}
    d = json.loads(arq.read_text())
    lista = d.get("elementos", []) if isinstance(d, dict) else d
    return {e["id"]: e for e in lista if isinstance(e, dict) and e.get("id")}


def procurar(termo: str = "", serie: str | None = None, pasta=None) -> list[dict]:
    """Passo 1 da regra de ouro (reutilizar antes de criar): busca no manifesto por id, nome, uso ou série."""
    t = termo.lower()
    out = []
    for e in manifesto(pasta).values():
        if serie and e.get("serie") not in (serie, "base"):
            continue
        if not t or t in " ".join(str(e.get(k, "")) for k in ("id", "nome", "uso", "serie")).lower():
            out.append(e)
    return out


def _nomes_campos(e: dict) -> list[str]:
    out = []
    for c in e.get("campos_editaveis") or []:
        out.append(c if isinstance(c, str) else (c.get("id") or c.get("campo") or c.get("nome") or ""))
    return [c for c in out if c]


def _arquivo(e: dict, pasta) -> Path:
    a = Path(e.get("arquivo_svg") or "")
    if a.is_absolute():
        return a
    base = Path(pasta or PASTA)
    # o manifesto pode gravar o caminho relativo à pasta elementos/, ao plugin ou à raiz do repositório
    for d in (base, *base.parents):
        if (d / a).exists():
            return d / a
    return base / a


# ---------- SVG ----------
def _limpar(svg: str) -> str:
    svg = re.sub(r"<\?xml[^>]*\?>", "", svg)
    svg = re.sub(r"<!DOCTYPE[^>]*>", "", svg, flags=re.I)
    return svg.strip()


def _caixa(svg: str) -> tuple[float, float]:
    m = re.search(r'viewBox="\s*[-\d.]+[\s,]+[-\d.]+[\s,]+([\d.]+)[\s,]+([\d.]+)\s*"', svg)
    if m:
        return float(m.group(1)), float(m.group(2))
    w = re.search(r'<svg[^>]*\swidth="([\d.]+)', svg)
    h = re.search(r'<svg[^>]*\sheight="([\d.]+)', svg)
    return (float(w.group(1)) if w else 600.0), (float(h.group(1)) if h else 300.0)


def _preencher(svg: str, campo: str, valor, avisar) -> str:
    """Troca o texto do elemento com data-campo="campo" (ou id="campo"). `valor` str = 1ª linha (as outras
    <tspan> ficam vazias); lista = uma <tspan> por item, na ordem do Figma."""
    q = re.escape(campo)
    m = re.search(rf'<(\w+)\b[^>]*\b(?:data-campo|id)="{q}"[^>]*>', svg)
    if not m:
        avisar(f"campo {campo!r} não existe no SVG (data-campo ou id); confira o nome da camada no Figma")
        return svg
    tag, ini = m.group(1), m.end()
    if tag != "text":  # grupo com o nome do campo: preenche o 1º <text> de dentro
        mt = re.compile(r"<text\b[^>]*>").search(svg, ini)
        if not mt:
            avisar(f"campo {campo!r} não tem <text> (texto convertido em contorno? exporte com svgOutlineText:false)")
            return svg
        ini = mt.end()
    fim = svg.find("</text>", ini)
    corpo = svg[ini:fim]
    linhas = [str(x) for x in valor] if isinstance(valor, (list, tuple)) else [str(valor)]
    tsp = list(re.finditer(r"(<tspan\b[^>]*>)(.*?)(</tspan>)", corpo, flags=re.S))
    antigo = " ".join(re.sub(r"<[^>]+>", "", x.group(2)) for x in tsp) if tsp else re.sub(r"<[^>]+>", "", corpo)
    if tsp:
        if len(linhas) > len(tsp):
            avisar(f"campo {campo!r}: {len(linhas)} linhas para {len(tsp)} <tspan>; junte ou crie a linha no Figma")
            linhas = linhas[:len(tsp) - 1] + [" ".join(linhas[len(tsp) - 1:])]
        novo, pos = [], 0
        for k, x in enumerate(tsp):
            novo.append(corpo[pos:x.start()] + x.group(1) + _h.escape(linhas[k] if k < len(linhas) else "") + x.group(3))
            pos = x.end()
        corpo = "".join(novo) + corpo[pos:]
    else:
        corpo = _h.escape(" ".join(linhas))
    if len(" ".join(linhas)) > max(len(antigo.strip()), 4) * 1.35:
        avisar(f"campo {campo!r}: texto novo bem maior que o do Figma ({len(' '.join(linhas))} x {len(antigo.strip())} car.): "
               f"confira no snapshot se não estoura")
    return svg[:ini] + corpo + svg[fim:]


def _prefixar_ids(svg: str, pid: str) -> str:
    """ids do Figma (clip0_1_2, mask0...) ficam únicos na página: o mesmo elemento pode entrar 2 vezes."""
    ids = set(re.findall(r'\sid="([^"]+)"', svg))
    for i in sorted(ids, key=len, reverse=True):
        q = re.escape(i)
        svg = re.sub(rf'(\sid=")({q})(")', rf"\g<1>{pid}-\g<2>\g<3>", svg)
        svg = re.sub(rf"url\(#({q})\)", rf"url(#{pid}-\g<1>)", svg)
        svg = re.sub(rf'((?:xlink:)?href=")#({q})(")', rf"\g<1>#{pid}-\g<2>\g<3>", svg)
    return svg


TRACO = re.compile(r'<(path|line|polyline|polygon|circle|ellipse|rect)\b([^>]*\bstroke="(?!none)[^"]+"[^>]*?)(/?)>')


def _marcar_tracos(svg: str) -> tuple[str, int]:
    """pathLength=1 + classe .trc em todo traço (o fromTo strokeDashoffset 1 → 0 desenha, como no ecg)."""
    n = 0

    def f(m):
        nonlocal n
        n += 1
        attrs = m.group(2)
        attrs = re.sub(r'\sclass="([^"]*)"', r' class="\1 trc"', attrs) if " class=" in attrs else attrs + ' class="trc"'
        return f'<{m.group(1)}{attrs} pathLength="1"{m.group(3)}>'
    return TRACO.sub(f, svg), n


def _anim_de(texto: str | None) -> str:
    """animacao_sugerida do manifesto (texto livre) → uma das ANIMACOES."""
    t = (texto or "").lower()
    if t in ANIMACOES:
        return t
    if re.search(r"carimb|bate|impacto|selo", t):
        return "carimbo"
    if re.search(r"desenh|tra[cç]o|stroke|dash", t):
        return "desenhar"
    if re.search(r"\bca[ií]|queda|post-?it|rota[cç]", t):
        return "cair"
    if re.search(r"nenhum|est[aá]tic", t):
        return "nenhuma"
    return "entrar"


# ---------- inserir ----------
def usar(p, id: str, t0: float, t1: float, campos: dict | None = None, anim: str | None = None, top: float | None = None,
         left: float | None = None, largura: float | None = None, rotacao: float | None = None, dur_traco: float = 1.0,
         som: str | None | bool = True, vol: float | None = None, el_id: str | None = None, pasta=None,
         tipo: str = "componente") -> str | None:
    """Insere o elemento `id` do manifesto na Pagina `p`, de t0 a t1. Devolve o seletor (#el_id) ou None (ausente).

    campos   {campo: texto | [linhas]}: troca o texto da camada com data-campo/id = campo (lista = 1 <tspan> por linha).
    anim     "cair" (post-it: cai girando e quica), "desenhar" (traços com stroke-dashoffset), "carimbo" (escala 3 → 1
             com rotação, flash e impacto), "entrar" (entrada padrão dos cartões), "nenhuma". Sem anim: a
             `animacao_sugerida` do manifesto. No quadro 0 todo elemento já nasce visível (regra do gancho).
    top/left/largura  posição em px na tela 1080x1920; padrão: centralizado, top 250 (faixa 170-640), largura do Figma.
    som      True = o padrão da animação (SOM); str = outro SFX; None/False = sem som.
    """
    e = manifesto(pasta).get(id)
    if e is None:
        _aviso(p, f"elemento {id!r} não está em {Path(pasta or PASTA) / 'elementos.json'}: procure outro "
                  f"(elementos.procurar) ou crie no Figma ({FIGMA_PAGINA}) e registre (references/central-de-elementos.md)")
        return None
    arq = _arquivo(e, pasta)
    if not arq.exists():
        _aviso(p, f"elemento {id!r}: SVG {arq} não existe (exporte do Figma, nó {e.get('figma_node_id')}); elemento fora do draft")
        return None
    sid = base_id = el_id or f"el-{id}"
    n = 2
    while sid in getattr(p, "_ids", set()):   # o mesmo elemento pode entrar mais de uma vez
        sid = f"{base_id}-{n}"; n += 1
    avisar = lambda m: _aviso(p, f"elemento {id!r}: {m}")
    svg = _limpar(arq.read_text())
    previstos = _nomes_campos(e)
    for c, v in (campos or {}).items():
        if previstos and c not in previstos:
            avisar(f"campo {c!r} fora de campos_editaveis {previstos}")
        svg = _preencher(svg, c, v, avisar)
    svg = _prefixar_ids(svg, sid)
    a = _anim_de(anim or e.get("animacao_sugerida"))
    if a == "desenhar":
        svg, ntr = _marcar_tracos(svg)
        if not ntr:
            avisar("anim 'desenhar' sem traço (stroke) no SVG: entra com a entrada padrão")
            a = "entrar"
    # o layout interno vem aprovado do Figma; girado (cair/carimbo), as caixas dos <text> se cruzam e o check acusava
    # content_overlap entre linhas do mesmo elemento. Texto longo demais continua avisado em _preencher.
    svg = re.sub(r"<svg\b", "<svg data-layout-allow-overlap", svg, count=1)
    vw, vh = _caixa(svg)
    larg = float(largura or min(vw, T.W - 2 * 60))
    alt = larg * vh / vw
    x = (T.W - larg) / 2 if left is None else left
    y = (T.COMPONENTES_Y[0] + 80) if top is None else top
    if y + alt > T.LEG_TOPO_MIN:
        avisar(f"base em y {y + alt:.0f} invade a faixa da legenda ({T.LEG_TOPO_MIN}); suba ou reduza a largura")
    p.estilo(CSS)
    sel = p.el(svg, t0, t1 - t0, id=sid, cls="elem", tipo=tipo,
               style=f"top:{y:.0f}px;left:{x:.0f}px;width:{larg:.0f}px;height:{alt:.0f}px")
    r = rotacao if rotacao is not None else {"cair": -3.0, "carimbo": -6.0}.get(a, 0.0)
    t_som = t0
    if t0 < 1.5 / T.FPS:   # gancho: nada some no quadro 0
        C._entrada(p, sel, t0)
        if r:
            p.anim(f'tl.set("{sel}",{{rotation:{r:.1f}}},0);')
    elif a == "cair":
        t_som = round(t0 + .42, 3)
        p.anim(f'tl.fromTo("{sel}",{{opacity:0,y:-420,rotation:{r - 24:.1f}}},'
               f'{{opacity:1,y:0,rotation:{r:.1f},duration:.42,ease:"power2.in"}},{t0:.3f});',
               f'tl.to("{sel}",{{y:-16,rotation:{r + 1.5:.1f},duration:.1,ease:"power1.out"}},{t_som:.3f});',
               f'tl.to("{sel}",{{y:0,rotation:{r:.1f},duration:.14,ease:"power1.in"}},{t_som + .1:.3f});')
    elif a == "desenhar":
        p.anim(f'tl.fromTo("{sel}",{{opacity:0}},{{opacity:1,duration:.15,ease:"power1.out"}},{t0:.3f});',
               f'tl.fromTo("{sel} .trc",{{strokeDasharray:1,strokeDashoffset:1}},{{strokeDashoffset:0,duration:{dur_traco:.2f},'
               f'ease:"power1.inOut",stagger:.12,immediateRender:false}},{t0 + .1:.3f});')
        if r:
            p.anim(f'tl.set("{sel}",{{rotation:{r:.1f}}},{t0:.3f});')
    elif a == "carimbo":
        t_som = round(t0 + .16, 3)
        p.anim(f'tl.fromTo("{sel}",{{opacity:0,scale:3,rotation:{r - 14:.1f}}},'
               f'{{opacity:1,scale:.94,rotation:{r:.1f},duration:.16,ease:"power3.in"}},{t0:.3f});',
               f'tl.to("{sel}",{{scale:1,duration:.3,ease:"back.out(4)"}},{t_som:.3f});')
        fx = p.el("", t_som, .25, id=f"{sid}-flash", cls="elem-flash", tipo="efeito")
        p.anim(f'tl.fromTo("{fx}",{{opacity:.75}},{{opacity:0,duration:.2,ease:"power2.out",immediateRender:false}},{t_som:.3f});')
    elif a == "entrar":
        C._entrada(p, sel, t0)
        if r:
            p.anim(f'tl.set("{sel}",{{rotation:{r:.1f}}},{t0:.3f});')
    padrao = SOM.get(a)
    if som is True and padrao:
        C._sv(p, sid, t_som, padrao[0], vol or padrao[1])
        if a == "carimbo":
            p.som(t_som + .08, "pop_b", .45)
    elif isinstance(som, str):
        C._sv(p, sid, t_som, som, vol or .45)
    C._segurar(sid, t_som, t1)
    p.meta.setdefault("elementos", []).append(dict(id=id, sel=sel, t0=round(t0, 3), t1=round(t1, 3), anim=a,
                                                  serie=e.get("serie"), campos=campos or {}))
    return sel


# ---------- séries ----------
def serie(nome: str | None, pasta=None, p=None) -> dict | None:
    """Lê assets/elementos/series/<nome>.json. Sem nome ou sem arquivo: None (com aviso no 2º caso)."""
    if not nome:
        return None
    arq = Path(pasta or PASTA) / "series" / f"{nome}.json"
    if not arq.exists():
        _aviso(p, f"série {nome!r} sem {arq}: crie o serie.json (references/central-de-elementos.md) ou tire `serie` do classificacao.json")
        return None
    return json.loads(arq.read_text())


def serie_do_reel(raiz, pasta=None, p=None) -> dict | None:
    """Série declarada no <raiz>/classificacao.json (campo `serie`)."""
    arq = Path(raiz) / "classificacao.json"
    c = json.loads(arq.read_text()) if arq.exists() else {}
    return serie(c.get("serie"), pasta, p)


def ids_da_serie(s: dict) -> list[str]:
    ids = [x if isinstance(x, str) else x.get("id") for x in s.get("elementos_fixos", [])]
    for k in ("regancho", "fecho", "abertura"):
        if isinstance(s.get(k), dict) and s[k].get("elemento"):
            ids.append(s[k]["elemento"])
    return [i for i in dict.fromkeys(ids) if i]


def conferir_serie(s: dict, pasta=None) -> list[str]:
    """Ids da série que ainda não estão no manifesto (ou sem SVG)."""
    m = manifesto(pasta)
    out = []
    for i in ids_da_serie(s):
        if i not in m:
            out.append(f"{i}: fora do manifesto")
        elif not _arquivo(m[i], pasta).exists():
            out.append(f"{i}: sem SVG ({m[i].get('arquivo_svg')})")
    return out


def marcar_regancho(p, t: float, desc: str) -> None:
    """Re-gancho feito com outro recurso (rádio P&B repetido no clímax, troca de layout, virada): marca para o QA."""
    p.evento(t, "regancho", desc)
    p.meta.setdefault("reganchos", []).append(dict(t=round(t, 3), desc=desc))


def regancho(p, s: dict | None, t0: float, t1: float, campos: dict | None = None, **kw) -> str | None:
    """Re-gancho padrão da série (mesmo texto em todos os vídeos dela) no meio do vídeo, numa pausa entre falas.
    Sem o SVG ainda: cai na `tarja_papel` da lib com o mesmo texto (o re-gancho nunca some) e avisa."""
    if not s or not s.get("regancho"):
        _aviso(p, "regancho(): série sem `regancho`; use marcar_regancho() com outro efeito")
        return None
    rg = s["regancho"]
    cps = dict(rg.get("campos") or {}, **(campos or {}))
    kw.setdefault("anim", rg.get("anim"))
    if rg.get("top") is not None:
        kw.setdefault("top", rg["top"])
    sel = usar(p, rg["elemento"], t0, t1, campos=cps, el_id=kw.pop("el_id", f"rg-{len(p.meta.get('reganchos', []))}"), **kw)
    if sel is None:
        linha, dest = rg.get("fallback_linha"), rg.get("fallback_destaque")
        if linha and dest:
            _aviso(p, f"re-gancho da série {s.get('id')!r} na tarja_papel provisória até o SVG {rg['elemento']!r} chegar")
            sel = C.tarja_papel(p, f"rg-tp-{len(p.meta.get('reganchos', []))}", t0, t1, linha, dest,
                                t_destaque=t0 + .35, top=kw.get("top") or rg.get("top") or 250)
    if sel:
        n = len(re.findall(r"\S+", " ".join(" ".join(v) if isinstance(v, (list, tuple)) else str(v) for v in cps.values())))
        if t1 - t0 < .5 + .3 * n:
            _aviso(p, f"re-gancho com {n} palavras fica {t1 - t0:.1f} s no ar: mínimo {.5 + .3 * n:.1f} s (check line_unread)")
        marcar_regancho(p, t0, f"série {s.get('id')}: {' · '.join(str(v) for v in cps.values())}")
    return sel


def fecho(p, s: dict | None, t0: float, t1: float, campos: dict | None = None, **kw) -> str | None:
    """Carimbo/etiqueta de fecho da série. No CTA de evento, prefira cta.cta(..., carimbo=...) se a série disser
    `"via": "cta.carimbo"` (a lib já faz a queda + flash + impacto)."""
    if not s or not s.get("fecho"):
        return None
    f = s["fecho"]
    if f.get("via") == "cta.carimbo" and not kw.pop("forcar_svg", False):
        _aviso(p, f"fecho da série {s.get('id')!r} é o carimbo do cta.cta (carimbo={f.get('selo')!r}); elementos.fecho não desenha nada")
        return None
    kw.setdefault("anim", f.get("anim", "carimbo"))
    return usar(p, f["elemento"], t0, t1, campos=dict(f.get("campos") or {}, **(campos or {})), **kw)


def conferir_reganchos(eventos: list[dict], total: float) -> tuple[list[dict], dict]:
    """Regra: além do gancho, re-gancho visual no meio, a cada 10-15 s. Ganchos = quadro 0, eventos
    `regancho` e o CTA. Devolve (achados no formato do qa_auto, medidas). Usado pela Pagina e pelo qa_auto."""
    cta = min([e["t"] for e in eventos if e["tipo"] == "cta"] or [total])
    rg = sorted(e["t"] for e in eventos if e["tipo"] == "regancho" and 0.5 < e["t"] < cta)
    marcos = [0.0] + rg + [cta]
    maior = max(b - a for a, b in zip(marcos, marcos[1:]))
    lim = T.REGANCHO_INTERVALO_S[1]
    med = dict(reganchos=[round(t, 2) for t in rg], maior_sem_regancho=round(maior, 2))
    out = []
    if cta > 20 and not rg:
        out.append(dict(grav="alto", item="regancho", msg=f"nenhum re-gancho entre o gancho e o CTA ({cta:.1f} s): ponha o re-gancho da "
                                                          "série (elementos.regancho) ou repita o efeito de abertura no clímax (elementos.marcar_regancho)"))
    elif maior > lim + 1:
        a = max(zip(marcos, marcos[1:]), key=lambda x: x[1] - x[0])
        out.append(dict(grav="médio", item="regancho", t=round(a[0], 2),
                        msg=f"{maior:.1f} s sem re-gancho entre {a[0]:.1f} e {a[1]:.1f} s (meta: a cada {T.REGANCHO_INTERVALO_S[0]:.0f}-{lim:.0f} s)"))
    return out, med
