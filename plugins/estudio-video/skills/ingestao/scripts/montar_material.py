"""Junta inventário, transcrições e rostos em material/material.json e gera o esqueleto de material/INVENTARIO.md.

    python3 -I montar_material.py PASTA_MATERIAL

O curador completa à mão (lendo as folhas e as falas): `classe` de cada tomada (gancho, caso, mecanismo, conduta,
CTA, repetida, descartar), `riscos` (marca, colega, paciente, remédio, erro clínico, fala para leigo) e notas.
Rodar de novo preserva o que já foi preenchido em material.json (classe, riscos, notas).
"""
import json
import sys
from pathlib import Path


def main(a):
    if len(a) != 1:
        raise SystemExit(__doc__)
    mat = Path(a[0])
    inv = json.loads((mat / "inventario.json").read_text())
    rostos = json.loads((mat / "rostos.json").read_text()) if (mat / "rostos.json").exists() else {}
    antigo = {c["id"]: c for c in json.loads((mat / "material.json").read_text())["clipes"]} if (mat / "material.json").exists() else {}
    clipes = []
    for it in inv:
        c = {k: it.get(k) for k in ("id", "n", "tipo", "nome", "original", "link", "criado", "duracao", "largura", "altura",
                                    "rotacao", "fps", "vfr", "audio", "duplicado_de")}
        tj = mat / "transcricoes" / f'{Path(it["link"]).stem}.json'
        tj = tj if tj.exists() else mat / "transcricoes" / f'{it["id"]}.json'
        if tj.exists():
            d = json.loads(tj.read_text())
            c["transcricao"] = str(tj)
            c["fala"] = [dict(s=s["start"], e=s["end"], t=s["text"].strip()) for s in d["segments"]]
            n = sum(len(s.get("words", [])) for s in d["segments"])
            c["palavras_por_min"] = round(n / max(d.get("duration", it.get("duracao") or 1), 1) * 60)
            baixa = [w["word"].strip() for s in d["segments"] for w in s.get("words", []) if w.get("probability", 1) < 0.5]
            c["palavras_duvidosas"] = baixa[:30]
        rid = it["id"]
        c["rosto"] = rostos.get(rid) or rostos.get(Path(it["link"]).stem)
        c["sheet"] = str(mat / "sheets" / f"{rid}.jpg") if (mat / "sheets" / f"{rid}.jpg").exists() else None
        for k in ("classe", "riscos", "notas"):
            c[k] = antigo.get(rid, {}).get(k, [] if k == "riscos" else "")
        clipes.append(c)
    (mat / "material.json").write_text(json.dumps(dict(pasta=str(mat), clipes=clipes), ensure_ascii=False, indent=1))
    linhas = ["# Inventário do material", "", "Gerado por montar_material.py; o curador preenche Classe, Riscos e Notas.", "",
              "| # | id | criado | dur (s) | res / rot / fps | áudio | rosto (cy, fração) | classe | riscos | fala (início) |",
              "|---|---|---|---|---|---|---|---|---|---|"]
    for c in clipes:
        res = f'{c["largura"]}x{c["altura"]} / {c["rotacao"]} / {c["fps"]}{" VFR" if c.get("vfr") else ""}' if c["tipo"] == "video" else c["tipo"]
        ro = f'{c["rosto"]["cy"]}, {c["rosto"]["fracao"]}' if c.get("rosto") and c["rosto"].get("rosto") else "—"
        fala = " ".join(x["t"] for x in c.get("fala", []))[:90].replace("|", "/")
        dup = f' (duplicado de {c["duplicado_de"]})' if c.get("duplicado_de") else ""
        linhas.append(f'| {c["n"]} | {c["id"]}{dup} | {c["criado"][:16]} | {c["duracao"]} | {res} | {"sim" if c.get("audio") else "não"} | {ro} | '
                      f'{c["classe"]} | {", ".join(c["riscos"])} | {fala} |')
    linhas += ["", "## Riscos de imagem", "", "(marca de terceiro, colega sem termo, paciente, remédio/blíster, crachá, tela com dado)", "",
               "## Tomadas por classe", "", "## Falas para conferir (grafia, termo técnico, erro clínico)", ""]
    alvo = mat / "INVENTARIO.md"
    if alvo.exists():
        alvo = mat / "INVENTARIO.auto.md"  # não sobrescreve o que o curador já escreveu
    alvo.write_text("\n".join(linhas))
    print("ok:", mat / "material.json", alvo)


if __name__ == "__main__":
    main(sys.argv[1:])
