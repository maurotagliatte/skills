"""Parte automática do QA de um Reel. Só stdlib + ffmpeg.

    python3 -I qa_auto.py PASTA_DO_REEL RENDER.mp4 [RETRANSCRICAO.json]

Lê build/timeline.json (gerado pela Pagina do design system) e, se houver, a re-transcrição do render
(feita antes com ingestao/scripts/transcrever.py). Grava qa/QA-auto.json e imprime o resumo. Mede:
- duração (render e timeline) <= 45 s;
- maior trecho sem mudança estrutural (corte, componente, palavra grande, balão, CTA) <= 3 s;
- gancho: 1ª palavra <= 0,1 s e algo além da fala na tela antes de 3 s;
- legenda sobre o rosto (se o editor gravou `enquadramento` no timeline.json);
- SFX sem evento visual a até 0,2 s (som solto);
- loudness: -14 ±1 LUFS, true peak <= -1 dBTP;
- re-transcrição x roteiro: palavras que faltam (sílaba cortada) ou sobram (sílaba vazada de outra tomada), com tempo;
- CTA x classificação (classificacao.json): venda em vídeo de topo = bloqueio; CTA que não pede a ação do objetivo = alto;
- re-ganchos (eventos `regancho`): nenhum entre o gancho e o CTA = alto; intervalo > 16 s = médio (meta 10-15 s);
- série (`serie` no classificacao.json): nenhum elemento fixo da série no vídeo = médio.
O transmissor de microfone na mão NÃO é achado (padrão: fica visível; só se cobre se o aprovador pedir).
O que é julgamento (força do gancho, cadeia de perguntas, ética, clínica) fica para o agente de QA.
"""
import difflib
import json
import re
import subprocess
import sys
import unicodedata
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "design-system/scripts"))
from estudio_ds import classificacao as K, elementos as EL  # noqa: E402

MUDANCA = {"corte", "componente", "item", "legenda-grande", "balão", "cta", "cena", "bipe", "regancho"}


def norm(w):
    w = unicodedata.normalize("NFD", w.lower())
    return re.sub(r"[^\w]", "", "".join(c for c in w if unicodedata.category(c) != "Mn"))


# fala coloquial x grafia: não é corte (virava achado "alto" numa volta e sumia na outra; A, B)
COLOQUIAL = {"para": ["pra"], "pro": ["pra", "o"], "pros": ["pra", "os"], "pra": ["pra"], "ta": ["esta"], "tá": ["esta"],
             "to": ["estou"], "ce": ["voce"], "cê": ["voce"]}


def tokens_fala(palavras):
    """norm + expansão do coloquial; devolve (token, índice da palavra original)."""
    out = []
    for i, w in enumerate(palavras):
        n = norm(w)
        for t in COLOQUIAL.get(n, [n]):
            out.append((t, i))
    return out


def loud(arq):
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(arq), "-vn", "-af", "ebur128=peak=true", "-f", "null", "-"],
                       capture_output=True, text=True).stderr
    s = r[r.rfind("Summary:"):]
    g = lambda k: float((re.search(rf"{k}:\s+(-?[\d.]+)", s) or [0, "nan"])[1])
    return dict(lufs=g("I"), lra=g("LRA"), true_peak=g("Peak"))


def dur(arq):
    return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(arq)],
                                capture_output=True, text=True).stdout.strip() or 0)


def main(a):
    if len(a) < 2:
        raise SystemExit(__doc__)
    raiz, render = Path(a[0]), Path(a[1])
    if not render.exists() or render.stat().st_size == 0:
        raise SystemExit(f"render não encontrado: {render}")
    tl = json.loads((raiz / "build/timeline.json").read_text())
    achados, med = [], {}
    total = tl["total"]
    med["duracao_render"] = round(dur(render), 2)
    med["duracao_timeline"] = total
    if med["duracao_render"] > 45.05:
        achados.append(dict(grav="bloqueio", item="duração", msg=f'{med["duracao_render"]} s > 45 s'))
    if abs(med["duracao_render"] - total) > 0.1:
        achados.append(dict(grav="alto", item="render", msg=f'render {med["duracao_render"]} s difere da timeline {total} s'))
    ev = sorted({round(e["t"], 2) for e in tl["eventos"] if e["tipo"] in MUDANCA} | {0.0, total})
    gaps = [(b - x, x, b) for x, b in zip(ev, ev[1:])]
    pior = max([g for g in gaps if g[1] < min([e["t"] for e in tl["eventos"] if e["tipo"] == "cta"] or [total]) - 0.05] or [(0, 0, 0)])
    med["maior_sem_mudanca"] = round(pior[0], 2)
    cta = min([e["t"] for e in tl["eventos"] if e["tipo"] == "cta"] or [total])
    for g, x, b in gaps:
        if g > 3.05 and x < cta - 0.05:  # o cartão final do CTA pode ficar parado
            achados.append(dict(grav="alto", item="ritmo", t=x, msg=f"{g:.1f} s sem mudança entre {x:.2f} e {b:.2f}: ponha componente, punch ou palavra grande"))
    rga, rgm = EL.conferir_reganchos(tl["eventos"], total)
    achados += rga
    med.update(rgm)
    leg = tl.get("legendas", [])
    if leg and leg[0]["s"] > 0.1:
        achados.append(dict(grav="médio", item="gancho", msg=f'1ª legenda/fala em {leg[0]["s"]:.2f} s (meta: quadro 0)'))
    if not [e for e in tl["eventos"] if e["tipo"] in {"componente", "legenda-grande", "cena"} and e["t"] < 3]:
        achados.append(dict(grav="alto", item="gancho", msg="nada além da fala comum na tela nos 3 primeiros segundos"))
    enq = tl.get("enquadramento", {})
    for cid, q in enq.items():
        if q.get("rosto") and q.get("topo"):
            boca = q["ty"] + (q["rosto"]["cy"] + q["rosto"]["h"] * 0.3) * q["sc"]
            if boca > q["topo"]:
                achados.append(dict(grav="alto", item="legenda", msg=f"corte {cid}: legenda (topo {q['topo']}) sobre a boca (y {boca:.0f})"))
    vis = [e["t"] for e in tl["eventos"] if e["tipo"] != "legenda"]
    soltos = [s for s in tl.get("sons", []) if not any(abs(s["t"] - v) <= 0.2 for v in vis)]
    for s in soltos:
        achados.append(dict(grav="baixo", item="som", t=s["t"], msg=f'{s["nome"]} em {s["t"]:.2f} s sem evento visual a 0,2 s'))
    try:
        cls = K.carregar(raiz, obrigatorio=False)
    except ValueError as e:
        cls = None
        achados.append(dict(grav="médio", item="cta", msg=f"classificacao.json inválido: {e}"))
    x = tl.get("cta") or {}
    if cls is None and not (raiz / "classificacao.json").exists():
        achados.append(dict(grav="médio", item="cta", msg="sem classificacao.json: CTA não conferido com funil/objetivo (etapa 1b, skill classificacao)"))
    elif cls and not x:
        achados.append(dict(grav="médio", item="cta", msg="timeline.json sem `cta` (gerar.py com a lib antiga?): confira o CTA à mão contra a classificação"))
    elif cls:
        med["classificacao"] = cls["rotulo"]
        med["kpi_principal"] = cls.get("kpi_principal")
        achados += K.conferir_cta(cls, [x.get("frase"), x.get("sub"), x.get("botao"), x.get("url"), x.get("carimbo")])
    if cls and cls.get("serie"):
        s = EL.serie(cls["serie"])
        usados = {e["id"] for e in tl.get("elementos", [])}
        med["serie"], med["elementos_usados"] = cls["serie"], sorted(usados)
        if s and not usados & set(EL.ids_da_serie(s)):
            achados.append(dict(grav="médio", item="serie", msg=f"série {cls['serie']}: nenhum elemento fixo ({', '.join(EL.ids_da_serie(s))}) no vídeo"))
    med.update(loud(render))
    if abs(med["lufs"] + 14) > 1 or med["true_peak"] > -1:
        achados.append(dict(grav="alto", item="loudness", msg=f'{med["lufs"]} LUFS, TP {med["true_peak"]} (alvo -14 ±1, TP <= -1): rode o mix'))
    if len(a) > 2:
        d = json.loads(Path(a[2]).read_text())
        got = [(w["word"].strip(), w["start"], w["end"]) for s in d["segments"] for w in s.get("words", [])]
        esperado = [w for c in tl.get("edl", []) for w in c.get("texto", "").split()]
        if esperado:
            TA, TB = tokens_fala(esperado), tokens_fala([x[0] for x in got])
            A, B = [t for t, _ in TA], [t for t, _ in TB]
            sm = difflib.SequenceMatcher(a=A, b=B, autojunk=False)
            for op, i1, i2, j1, j2 in sm.get_opcodes():
                if op == "equal":
                    continue
                wa = sorted({TA[k][1] for k in range(i1, i2)})
                wb = sorted({TB[k][1] for k in range(j1, j2)})
                t = got[wb[0]][1] if wb else (got[TB[j1][1]][1] if j1 < len(TB) else total)
                achados.append(dict(grav="alto" if op in ("delete", "replace") else "médio", item="fala", t=round(t, 2),
                                    msg=f'{op}: roteiro "{" ".join(esperado[k] for k in wa)}" x render "{" ".join(got[k][0] for k in wb)}"'))
            med["fala_igual"] = round(sm.ratio(), 3)
        if got and got[0][1] < 0.03:
            med["primeira_palavra_render"] = got[0][1]
            achados.append(dict(grav="médio", item="fala", t=0.0, msg=f'1ª palavra "{got[0][0]}" começa no quadro 0: escute se a 1ª sílaba não foi cortada (já aconteceu com o "D" de "Doutora")'))
    ordem = {"bloqueio": 0, "alto": 1, "médio": 2, "baixo": 3}
    achados.sort(key=lambda x: (ordem[x["grav"]], x.get("t", 0)))
    (raiz / "qa").mkdir(exist_ok=True)
    (raiz / "qa/QA-auto.json").write_text(json.dumps(dict(medidas=med, achados=achados), ensure_ascii=False, indent=1))
    print(json.dumps(med, ensure_ascii=False))
    for x in achados:
        print(f'[{x["grav"]}] {x["item"]}{" @" + str(x["t"]) if "t" in x else ""}: {x["msg"]}')


if __name__ == "__main__":
    main(sys.argv[1:])
