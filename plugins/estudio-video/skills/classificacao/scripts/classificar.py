"""Grava, valida e mostra a classificação de um Reel (funil · tipo · objetivo) e a direção que ela dá. Só stdlib.

    python3 -I classificar.py novo <reel> funil=topo tipos=identificacao,evento objetivo=compartilhar evento=black-friday \
        serie=black-friday-2026 palavras="passagem de plantão,black friday" justificativa="..." [quem=video-storytelling]
    python3 -I classificar.py ver <reel>          # valida e imprime rótulo, KPI, CTA, formato, elementos, som
    python3 -I classificar.py conferir <reel>     # confere o CTA gravado no build/timeline.json (o mesmo do qa_auto)

<reel> = videos/reel-<slug>/ ; o arquivo é <reel>/classificacao.json. Matriz: ../references/matriz.md
(dados em design-system/scripts/estudio_ds/classificacao.py).
"""
import datetime as dt
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "design-system/scripts"))
from estudio_ds import classificacao as K  # noqa: E402

CAMPOS = {"funil", "tipos", "objetivo", "evento", "serie", "palavras", "justificativa", "quem"}


def ver(raiz):
    c = K.carregar(raiz)
    d = K.direcao(c)
    print(f"classificação: {d['rotulo']}")
    print(f"KPI principal: {d['kpi']} ({d['kpi_texto']})")
    print(f"regra do CTA: {d['regra_cta']}")
    print("cta.cta(**):", json.dumps(d["cta"], ensure_ascii=False))
    print("frases de CTA:", " | ".join(d["cta_frases"]))
    print("formato:", " ; ".join(d["formato"]))
    print("elementos:", ", ".join(d["elementos"]))
    print("som:", " ; ".join(d["som"]))
    if d.get("serie"):
        from estudio_ds import elementos as EL
        s = EL.serie(d["serie"])
        if s:
            print(f"série: {s.get('nome')} · fixos: {', '.join(EL.ids_da_serie(s))}")
            print(f"re-gancho da série: {json.dumps(s.get('regancho', {}).get('campos', {}), ensure_ascii=False)}")
            for f in EL.conferir_serie(s):
                print("AVISO elemento da série:", f)
    if d["conceito"]:
        print("conceito do evento:", json.dumps(d["conceito"], ensure_ascii=False))
    elif c.get("evento"):
        print(f"AVISO: evento {c['evento']!r} sem conceito visual em CONCEITOS: proponha em DECISOES.md e pergunte ao aprovador")


def main(a):
    if len(a) < 2 or a[0] not in ("novo", "ver", "conferir"):
        raise SystemExit(__doc__)
    raiz = Path(a[1])
    if a[0] == "novo":
        d = dict(x.split("=", 1) for x in a[2:] if "=" in x)
        fora = set(d) - CAMPOS
        if fora:
            raise SystemExit(f"campos desconhecidos: {fora}")
        c = dict(funil=d.get("funil"), tipos=K._lista(d.get("tipos")), objetivo=d.get("objetivo"), evento=d.get("evento") or None,
                 serie=d.get("serie") or None,
                 palavras=K._lista(d.get("palavras")), justificativa=d.get("justificativa", ""),
                 quem=d.get("quem", "video-storytelling"), data=dt.date.today().isoformat())
        err = K.validar(c)
        if err:
            raise SystemExit("classificação inválida: " + "; ".join(err))
        c = K.completar(c)
        (raiz / "classificacao.json").write_text(json.dumps(c, ensure_ascii=False, indent=1) + "\n")
        print("gravado", raiz / "classificacao.json")
        ver(raiz)
    elif a[0] == "ver":
        ver(raiz)
    else:
        c = K.carregar(raiz)
        tl = json.loads((raiz / "build/timeline.json").read_text())
        x = tl.get("cta") or {}
        if not x:
            raise SystemExit("timeline.json sem `cta` (gere de novo com a lib >= 1.1: o cta.cta grava os textos)")
        achados = K.conferir_cta(c, [x.get("frase"), x.get("sub"), x.get("botao"), x.get("url"), x.get("carimbo")])
        for z in achados:
            print(f"[{z['grav']}] {z['msg']}")
        if not achados:
            print("CTA ok com", c["rotulo"])
        sys.exit(1 if any(z["grav"] in ("bloqueio", "alto") for z in achados) else 0)


if __name__ == "__main__":
    main(sys.argv[1:])
