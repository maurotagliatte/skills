"""Mapa de KPIs dos Reels: registro por vídeo e relatório do ciclo semanal. Só stdlib.

    python3 -I kpis.py novo  ARQ.csv id=reel-rabdo-estudo data=2026-11-26 motivacao=estudo gancho=pergunta-caso duracao=43 formato=cartoes-acima
    python3 -I kpis.py medir ARQ.csv id=reel-rabdo-estudo alcance=12000 views=15000 ret3s=0.62 skip=0.38 assistido_pct=0.41 fim_pct=0.18 \
                                     salvos=210 compart=95 coment_chave=40 visitas_perfil=300 cliques=60 conversoes=3 [janela=7d]
    python3 -I kpis.py ciclo ARQ.csv [--desde 2026-11-01]
    (no `novo`, classificacao=videos/reel-<slug>/classificacao.json preenche funil, tipos, objetivo e kpi_principal)

Arquivo padrão: videos/kpis/videos.csv (uma linha por vídeo e janela de medição; a última medição vale).
Taxas: salvos/alcance e compart/alcance (valor), coment_chave (CTA), cliques e conversoes (inscrição, compra, candidatura).
KPI principal = o do objetivo da classificação (compartilhar -> compart/mil, salvar -> salvos/mil, converter -> conversoes/mil...).
O ciclo compara por motivação e por padrão de gancho e sugere: ESCALAR o vencedor (novo corte do mesmo ângulo),
SEGUNDA CHANCE ao promissor (gancho novo, mesma motivação) e uma MOTIVAÇÃO NOVA por ciclo.
Números vêm do Insights (Instagram), do Shorts/TikTok e do site; nunca estime: campo sem dado fica vazio.
"""
import csv
import statistics as st
import sys
from pathlib import Path

CAMPOS = ["id", "data", "motivacao", "gancho", "funil", "tipos", "objetivo", "kpi_principal", "duracao", "formato", "plataforma", "janela",
          "alcance", "views", "ret3s", "skip", "swipe", "assistido_pct", "fim_pct", "salvos", "compart", "coment_chave", "curtidas",
          "seguidores", "visitas_perfil", "cliques", "conversoes", "notas"]
IDENT = ("id", "data", "motivacao", "gancho", "funil", "tipos", "objetivo", "kpi_principal", "duracao", "formato", "plataforma")
# objetivo (classificacao.json) -> KPI principal; espelho de design-system/scripts/estudio_ds/classificacao.py (KPI)
KPI_POR_OBJETIVO = {"compartilhar": "compart_por_mil", "comentar": "coment_chave_por_mil", "salvar": "salvos_por_mil",
                    "curtir": "curtidas_por_mil", "seguir": "seguidores_por_mil", "converter": "conversoes_por_mil"}
MOTIVACOES = ["estudo", "fomo", "fuga-do-medo", "curiosidade", "identificacao"]


def ler(arq):
    p = Path(arq)
    if not p.exists():
        return []
    with p.open(newline="") as f:
        linhas = list(csv.DictReader(f))
    for l in linhas:   # planilhas antigas chamavam a conversão de "candidaturas"
        if "candidaturas" in l and not l.get("conversoes"):
            l["conversoes"] = l.pop("candidaturas")
    return linhas


def gravar(arq, linhas):
    p = Path(arq); p.parent.mkdir(parents=True, exist_ok=True)
    with p.open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=CAMPOS); w.writeheader()
        for l in linhas:
            w.writerow({k: l.get(k, "") for k in CAMPOS})


def kv(args):
    d = dict(x.split("=", 1) for x in args if "=" in x)
    if "classificacao" in d:   # classificacao=<reel>/classificacao.json preenche funil, tipos, objetivo e KPI principal
        import json
        c = json.loads(Path(d.pop("classificacao")).read_text())
        d.setdefault("funil", c.get("funil", "")); d.setdefault("objetivo", c.get("objetivo", ""))
        d.setdefault("tipos", "+".join(c.get("tipos", [])))
    if d.get("objetivo"):
        d.setdefault("kpi_principal", KPI_POR_OBJETIVO.get(d["objetivo"], ""))
    desconhecidos = set(d) - set(CAMPOS)
    if desconhecidos:
        raise SystemExit(f"campos desconhecidos: {desconhecidos}")
    return d


def f(x):
    try:
        return float(x)
    except (TypeError, ValueError):
        return None


def metricas(l):
    alc = f(l.get("alcance"))
    m = dict(ret3s=f(l.get("ret3s")) if l.get("ret3s") else (1 - f(l["skip"]) if f(l.get("skip")) is not None else None),
             fim=f(l.get("fim_pct")), assistido=f(l.get("assistido_pct")))
    for k in ("salvos", "compart", "coment_chave", "curtidas", "seguidores", "cliques", "conversoes"):
        v = f(l.get(k))
        m[k + "_por_mil"] = round(v / alc * 1000, 2) if v is not None and alc else None
    return m


def pontuacao(m):
    """Nota relativa para ranquear dentro do ciclo: gancho (ret3s) 35%, fim 20%, valor (salvos+compart) 25%, CTA/conversão 20%."""
    partes = [(m["ret3s"], .35, 1), (m["fim"], .20, 1), (((m["salvos_por_mil"] or 0) + (m["compart_por_mil"] or 0)) or None, .25, 30),
              (((m["coment_chave_por_mil"] or 0) + (m["cliques_por_mil"] or 0)) or None, .20, 15)]
    val = [(min(v / ref, 1.0), w) for v, w, ref in partes if v is not None]
    return round(sum(v * w for v, w in val) / sum(w for _, w in val) * 100, 1) if val else None


def ciclo(linhas, desde=None):
    ult = {}
    for l in linhas:
        if desde and l.get("data", "") < desde:
            continue
        if any(l.get(k) for k in ("alcance", "ret3s", "skip")):
            ult[l["id"]] = l
    if not ult:
        print("sem medições no período"); return
    rows = []
    for l in ult.values():
        m = metricas(l); rows.append((pontuacao(m), l, m))
    rows.sort(key=lambda r: -(r[0] or 0))
    print("| vídeo | motivação | gancho | nota | ret 3 s | fim | salvos/mil | compart/mil | coment-chave/mil | cliques/mil | conversões |")
    print("|---|---|---|---|---|---|---|---|---|---|---|")
    for p, l, m in rows:
        print(f'| {l["id"]} | {l["motivacao"]} | {l["gancho"]} | {p} | {m["ret3s"]} | {m["fim"]} | {m["salvos_por_mil"]} | {m["compart_por_mil"]} | '
              f'{m["coment_chave_por_mil"]} | {m["cliques_por_mil"]} | {l.get("conversoes", "")} |')
    por_obj = {}
    for p, l, m in rows:   # KPI principal = o que o objetivo pediu (compartilhar -> compart/mil etc.)
        k = l.get("kpi_principal") or KPI_POR_OBJETIVO.get(l.get("objetivo") or "", "")
        if k:
            por_obj.setdefault(l.get("objetivo"), []).append((m.get(k), l["id"], k))
    for ob, xs in por_obj.items():
        xs.sort(key=lambda x: -(x[0] or 0))
        print(f"\nObjetivo {ob} (KPI principal {xs[0][2]}): " + "; ".join(f"{i} {v}" for v, i, _ in xs))
    for chave in ("motivacao", "gancho", "funil"):
        grupos = {}
        for p, l, m in rows:
            if p is not None:
                grupos.setdefault(l.get(chave) or "?", []).append(p)
        print(f"\nPor {chave}: " + "; ".join(f"{k} {st.mean(v):.1f} (n={len(v)})" for k, v in sorted(grupos.items(), key=lambda x: -st.mean(x[1]))))
    notas = [r[0] for r in rows if r[0] is not None]
    corte = st.median(notas) if notas else 0
    venc = rows[0]
    prom = [r for r in rows[1:] if r[0] is not None and r[0] >= corte * 0.85 and (r[2]["ret3s"] or 0) >= (venc[2]["ret3s"] or 0) * 0.85]
    usadas = {l["motivacao"] for _, l, _ in rows}
    nova = next((m for m in MOTIVACOES if m not in usadas), "repetir a de menor n")
    print(f'\nESCALAR: {venc[1]["id"]} ({venc[1]["motivacao"]}, gancho {venc[1]["gancho"]}): novo corte do mesmo ângulo.')
    for r in prom[:2]:
        print(f'SEGUNDA CHANCE: {r[1]["id"]} ({r[1]["motivacao"]}): gancho novo, mesma motivação (o meio segurou; o gancho não).')
    print(f"MOTIVAÇÃO NOVA neste ciclo: {nova}.")
    print("Amostra pequena: com menos de 3 vídeos por grupo, trate como hipótese, não como conclusão.")


def main(a):
    if len(a) < 2:
        raise SystemExit(__doc__)
    cmd, arq = a[0], a[1]
    linhas = ler(arq)
    if cmd == "novo":
        d = kv(a[2:])
        if d.get("motivacao") and d["motivacao"] not in MOTIVACOES:
            print(f"aviso: motivação fora da lista {MOTIVACOES}")
        linhas.append(d); gravar(arq, linhas); print("registrado", d.get("id"))
    elif cmd == "medir":
        d = kv(a[2:])
        base = next((l for l in reversed(linhas) if l["id"] == d["id"]), None)
        if not base:
            raise SystemExit(f'{d["id"]} não registrado: rode `novo` antes')
        nova = {**{k: base.get(k, "") for k in IDENT}, **d}
        linhas.append(nova); gravar(arq, linhas); print("medição registrada", nova["id"], pontuacao(metricas(nova)))
    elif cmd == "ciclo":
        ciclo(linhas, a[a.index("--desde") + 1] if "--desde" in a else None)
    else:
        raise SystemExit(__doc__)


if __name__ == "__main__":
    main(sys.argv[1:])
