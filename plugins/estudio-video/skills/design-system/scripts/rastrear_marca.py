"""Rastreia uma marca de terceiro para o desfoque/disco do design system. Dois modos:

  UV='uv run --no-project --with opencv-python-headless==4.10.0.84 --with numpy<2.3 python -I'

  1) fixo: marca que quase não se move (bordado, logo na roupa), um trecho por vez, molde do 1º quadro.
     $UV rastrear_marca.py [fixo] FOOTAGE.mp4 SOURCE_IN SOURCE_OUT X Y R SAIDA.json [--busca 140]
     (X, Y, R) = centro e raio aproximados no quadro SOURCE_IN, em px da footage 1080x1920 (meça num still).

  2) edl: objeto NA MÃO que gira e se move (transmissor do microfone), todos os cortes da EDL de uma vez.
     $UV rastrear_marca.py edl PASTA_DO_REEL [--hsv 18,110,140,38,255,255] [--raio 70] [--zona 900,700]
                                              [--area 40,3000] [--salto 220] [--molde 0.5] [--cortes 01,02a]
     Acha a cor marcante do objeto (padrão: etiqueta amarela do transmissor, HSV do OpenCV) em todo quadro, perto
     do ponto anterior; quando a cor some (dedo na frente, objeto girado), segue com molde ADAPTATIVO recortado do
     quadro anterior; buracos são interpolados e a trajetória passa por mediana de 5. `--zona XMAX,YMIN`: só
     procura em x < XMAX e y > YMIN (tira o fundo). Veio do reel-gravacao-2611/build/rastrear_transmissor.py: o
     modo fixo achou 3-25% dos quadros; este, 100% em 12 e 13 cortes (A, B e C).
     Saída: build/marca-<corte>.json, build/marcas-recortes.jpg (1 linha por corte, 1 recorte a cada 3 quadros,
     círculo vermelho = ponto) e build/marcas-resumo.json (fração achada por corte).
     O ponto fica na COR, não no centro do objeto: passe `desloc=(dx, dy)` ao marcas.desfoque_rastreado (no
     transmissor, -45, -30).

Saída comum: {"pts": [[t, x, y, r, placar], ...], ...}. No modo fixo, placar = correlação do molde (< 0,45 = não use
o disco). No modo edl, placar = 1 na cor, a correlação no molde adaptativo, 0 quando interpolado. CONFIRA A FOLHA.
"""
import json
import sys
from pathlib import Path

import cv2
import numpy as np

assert hasattr(cv2, "matchTemplate") and hasattr(cv2, "CascadeClassifier"), "use opencv-python-headless==4.10.0.84"


def _opt(a, nome, padrao, conv=float):
    if nome in a:
        v = a[a.index(nome) + 1]
        return tuple(conv(x) for x in v.split(",")) if "," in v else conv(v)
    return padrao


# ---------------------------------------------------------------- modo fixo
def fixo(a):
    if len(a) < 7:
        raise SystemExit(__doc__)
    video, si, so, x, y, r, out = a[0], float(a[1]), float(a[2]), float(a[3]), float(a[4]), float(a[5]), Path(a[6])
    busca = int(_opt(a, "--busca", 140))
    cap = cv2.VideoCapture(video)
    fps = cap.get(cv2.CAP_PROP_FPS) or 30
    ts = np.arange(si, so + 1e-3, 1 / fps)
    quadros = []
    for t in ts:
        cap.set(cv2.CAP_PROP_POS_MSEC, float(t) * 1000)
        ok, fr = cap.read()
        quadros.append(cv2.GaussianBlur(cv2.cvtColor(fr, cv2.COLOR_BGR2GRAY), (3, 3), 0) if ok else quadros[-1])
    g0 = quadros[0]
    s = int(r * 1.3)
    molde = g0[int(y) - s:int(y) + s, int(x) - s:int(x) + s].copy()
    anel = g0[max(0, int(y) - 2 * s):int(y) + 2 * s, max(0, int(x) - 2 * s):int(x) + 2 * s]
    cinza = int(np.median(anel))
    pts, prev, recortes = [], (x, y), []
    for i, g in enumerate(quadros):
        y0, y1 = max(0, int(prev[1]) - busca), min(g.shape[0], int(prev[1]) + busca)
        x0, x1 = max(0, int(prev[0]) - busca), min(g.shape[1], int(prev[0]) + busca)
        roi = g[y0:y1, x0:x1]
        res = cv2.matchTemplate(roi, molde, cv2.TM_CCOEFF_NORMED)
        _, v, _, p = cv2.minMaxLoc(res)
        cx, cy = x0 + p[0] + molde.shape[1] / 2, y0 + p[1] + molde.shape[0] / 2
        if v >= 0.45:
            prev = (cx, cy)
        pts.append([round(float(ts[i]), 3), round(prev[0], 1), round(prev[1], 1), r, round(float(v), 2)])
        if i % 5 == 0:
            c = g[max(0, int(prev[1]) - 2 * s):int(prev[1]) + 2 * s, max(0, int(prev[0]) - 2 * s):int(prev[0]) + 2 * s]
            c = cv2.resize(c, (120, 120))
            cv2.putText(c, f"{v:.2f}", (4, 16), cv2.FONT_HERSHEY_SIMPLEX, 0.5, 255, 1)
            recortes.append(c)
    for k in (1, 2):  # suavização: mediana de 3 + média de 3
        v = np.array([q[k] for q in pts], float)
        m = np.array([np.median(v[max(0, i - 1):i + 2]) for i in range(len(v))])
        for i, q in enumerate(pts):
            q[k] = round(float(np.mean(m[max(0, i - 1):i + 2])), 1)
    placares = [q[4] for q in pts]
    d = dict(pts=pts, cinza=cinza, placar_min=min(placares), placar_mediana=float(np.median(placares)))
    out.write_text(json.dumps(d))
    if recortes:
        linhas = [np.hstack(recortes[i:i + 10] + [np.zeros((120, 120), np.uint8)] * (10 - len(recortes[i:i + 10])))
                  for i in range(0, len(recortes), 10)]
        cv2.imwrite(str(out.with_name(out.stem + "-recortes.jpg")), np.vstack(linhas))
    print(f"placar min {d['placar_min']:.2f} mediana {d['placar_mediana']:.2f} cinza {cinza} -> {out}")
    if d["placar_min"] < 0.45:
        print("AVISO: placar < 0,45: não use o disco neste trecho (modo edl para objeto na mão, ou desfoque)")


# ---------------------------------------------------------------- modo edl (objeto na mão)
def _manchas(fr, hsv_lo, hsv_hi, area):
    hsv = cv2.cvtColor(fr, cv2.COLOR_BGR2HSV)
    m = cv2.inRange(hsv, hsv_lo, hsv_hi)
    m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
    n, _, st, cen = cv2.connectedComponentsWithStats(m)
    return [(float(cen[i][0]), float(cen[i][1]), int(st[i, cv2.CC_STAT_AREA]))
            for i in range(1, n) if area[0] <= st[i, cv2.CC_STAT_AREA] <= area[1]]


def rastrear_trecho(video, si, so, cfg, prev=None):
    """Cor quando visível; senão, molde adaptativo (recortado do quadro anterior) perto do último ponto."""
    cap = cv2.VideoCapture(str(video))
    fps = cap.get(cv2.CAP_PROP_FPS) or 30
    cap.set(cv2.CAP_PROP_POS_MSEC, si * 1000)
    R, S, BUSCA = cfg["raio"], 60, 110
    pts, quadros, molde, t = [], [], None, si
    while t <= so + 1e-3:
        ok, fr = cap.read()
        if not ok:
            break
        g = cv2.cvtColor(fr, cv2.COLOR_BGR2GRAY)
        xmax, ymin = cfg["zona"]
        am = [c for c in _manchas(fr, cfg["hsv_lo"], cfg["hsv_hi"], cfg["area"]) if c[0] < xmax and c[1] > ymin]
        if prev is not None:
            am = [c for c in am if abs(c[0] - prev[0]) < cfg["salto"] and abs(c[1] - prev[1]) < cfg["salto"]]
        achou = None
        if am:
            x, y, _ = (min(am, key=lambda c: (c[0] - prev[0]) ** 2 + (c[1] - prev[1]) ** 2) if prev else max(am, key=lambda c: c[2]))
            achou = (x, y, 1.0)
        elif molde is not None and prev is not None:
            y0, x0 = max(0, int(prev[1]) - S - BUSCA), max(0, int(prev[0]) - S - BUSCA)
            roi = g[y0:int(prev[1]) + S + BUSCA, x0:int(prev[0]) + S + BUSCA]
            if roi.shape[0] > molde.shape[0] and roi.shape[1] > molde.shape[1]:
                res = cv2.matchTemplate(roi, molde, cv2.TM_CCOEFF_NORMED)
                _, v, _, pm = cv2.minMaxLoc(res)
                if v >= cfg["molde"]:
                    achou = (x0 + pm[0] + S, y0 + pm[1] + S, round(float(v), 2))
        if achou:
            x, y, q = achou
            pts.append([round(t, 3), x, y, R, q])
            prev = (x, y)
            molde = g[max(0, int(y) - S):int(y) + S, max(0, int(x) - S):int(x) + S].copy()
        else:
            pts.append([round(t, 3), None, None, R, 0.0])
        quadros.append(fr)
        t += 1 / fps
    ok = [i for i, q in enumerate(pts) if q[1] is not None]
    for i, q in enumerate(pts):  # interpola buracos (cor escondida pelo dedo ou girada)
        if q[1] is None and ok:
            a = max([k for k in ok if k < i], default=None)
            b = min([k for k in ok if k > i], default=None)
            if a is None or b is None:
                k = a if b is None else b
                q[1], q[2] = pts[k][1], pts[k][2]
            else:
                f = (i - a) / (b - a)
                q[1] = pts[a][1] + f * (pts[b][1] - pts[a][1])
                q[2] = pts[a][2] + f * (pts[b][2] - pts[a][2])
    if not ok:
        return pts, [np.zeros((100, 100, 3), np.uint8)]
    for k in (1, 2):  # mediana de 5
        v = np.array([q[k] for q in pts], float)
        m = [float(np.median(v[max(0, i - 2):i + 3])) for i in range(len(v))]
        for i, q in enumerate(pts):
            q[k] = round(m[i], 1)
    recs = []
    for i in range(0, len(pts), 3):
        _, x, y, *_ = pts[i]
        c = quadros[i][max(0, int(y) - 130):int(y) + 130, max(0, int(x) - 130):int(x) + 130]
        c = cv2.resize(c, (100, 100)) if c.size else np.zeros((100, 100, 3), np.uint8)
        cv2.circle(c, (50, 50), int(R / 2.6), (0, 0, 255), 1)
        recs.append(c)
    return pts, recs


def edl(a):
    if not a:
        raise SystemExit(__doc__)
    raiz = Path(a[0]).resolve()
    hsv = _opt(a, "--hsv", (18, 110, 140, 38, 255, 255), int)
    cfg = dict(hsv_lo=tuple(hsv[:3]), hsv_hi=tuple(hsv[3:]), raio=int(_opt(a, "--raio", 70)),
               zona=_opt(a, "--zona", (900, 700), float), area=_opt(a, "--area", (40, 3000), int),
               salto=float(_opt(a, "--salto", 220)), molde=float(_opt(a, "--molde", 0.5)))
    so_cortes = set(a[a.index("--cortes") + 1].split(",")) if "--cortes" in a else None
    E = json.loads((raiz / "roteiro/edl.json").read_text())
    linhas, resumo = [], {}
    (raiz / "build").mkdir(exist_ok=True)
    for c in E:
        if c.get("tipo") == "cartao" or not c.get("bruto") or (so_cortes and c["id"] not in so_cortes):
            continue
        pts, recs = rastrear_trecho(raiz / f"assets/footage/{c['bruto']}.mp4", c["source_in"], c["source_out"], cfg)
        achados = sum(1 for q in pts if q[4] > 0)
        resumo[c["id"]] = dict(quadros=len(pts), achados=achados, fracao=round(achados / max(len(pts), 1), 2))
        (raiz / f"build/marca-{c['id']}.json").write_text(json.dumps(dict(pts=pts, cinza=40, fracao=resumo[c["id"]]["fracao"])))
        recs = recs[:24] + [np.zeros((100, 100, 3), np.uint8)] * max(0, 24 - len(recs))
        lab = np.zeros((100, 100, 3), np.uint8)
        cv2.putText(lab, c["id"], (8, 60), cv2.FONT_HERSHEY_SIMPLEX, 1.1, (255, 255, 255), 2)
        linhas.append(np.hstack([lab] + recs[:24]))
        aviso = "  AVISO: < 0,8 achado, confira a folha" if resumo[c["id"]]["fracao"] < 0.8 else ""
        print(c["id"], resumo[c["id"]], aviso)
    if linhas:
        cv2.imwrite(str(raiz / "build/marcas-recortes.jpg"), np.vstack(linhas))
    (raiz / "build/marcas-resumo.json").write_text(json.dumps(resumo, indent=1))


def main(a):
    if a[:1] == ["edl"]:
        return edl(a[1:])
    return fixo(a[1:] if a[:1] == ["fixo"] else a)


if __name__ == "__main__":
    main(sys.argv[1:])
