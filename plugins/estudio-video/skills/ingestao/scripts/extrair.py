"""Áudio e contact sheets dos brutos listados no inventário.

    python3 -I extrair.py PASTA_MATERIAL

Para cada vídeo: material/audio/<id>.wav (mono 16 kHz, para transcrição e vale de energia) e
material/sheets/<id>.jpg (quadros nas mudanças de cena, limiar 0,25; se houver menos de 8, um quadro a cada
duração/12 s), com os tempos de cada quadro em <id>.tempos.json. Fotos: material/sheets/fotos.jpg. É nas folhas que o curador
procura riscos de imagem (marcas, colegas, pacientes, remédios, crachá, tela com dado de paciente).
"""
import json
import subprocess
import sys
from pathlib import Path

def ff(*a):
    return subprocess.run(["ffmpeg", "-v", "error", "-y", *a], capture_output=True, text=True)


def sheet(video, dest, dur):
    """Este ffmpeg não tem drawtext: os tempos de cada quadro vão em <id>.tempos.json (ordem da folha)."""
    import re
    info = subprocess.run(["ffmpeg", "-v", "info", "-i", str(video), "-vf", "select='gt(scene,0.25)',showinfo", "-f", "null", "-"],
                          capture_output=True, text=True).stderr
    tempos = [round(float(x), 2) for x in re.findall(r"pts_time:([\d.]+)", info)]
    if len(tempos) >= 8:
        tempos = tempos[:24]
        r = ff("-i", str(video), "-vf", "select='gt(scene,0.25)',scale=216:-2,tile=6x4:padding=4:margin=4", "-fps_mode", "vfr",
               "-frames:v", "1", str(dest))
    else:
        passo = max(dur / 12, 0.5)
        tempos = [round(k * passo, 2) for k in range(12) if k * passo < dur]
        r = ff("-i", str(video), "-vf", f"fps=1/{passo:.3f},scale=216:-2,tile=6x2:padding=4:margin=4", "-frames:v", "1", str(dest))
    Path(str(dest).rsplit(".", 1)[0] + ".tempos.json").write_text(json.dumps(tempos))
    if r.returncode:
        print(r.stderr[-300:])
    return r.returncode == 0, len(tempos)


def main(a):
    if len(a) != 1:
        raise SystemExit(__doc__)
    mat = Path(a[0])
    inv = json.loads((mat / "inventario.json").read_text())
    (mat / "audio").mkdir(exist_ok=True); (mat / "sheets").mkdir(exist_ok=True)
    fotos = []
    for it in inv:
        if it["tipo"] == "foto":
            fotos.append(it["original"]); continue
        if it["tipo"] != "video" or it.get("duplicado_de"):
            continue
        if it.get("audio"):
            ff("-i", it["original"], "-vn", "-ac", "1", "-ar", "16000", "-c:a", "pcm_s16le", str(mat / "audio" / f'{it["id"]}.wav'))
        ok, cenas = sheet(it["original"], mat / "sheets" / f'{it["id"]}.jpg', it.get("duracao", 10))
        it["cenas"] = cenas
        print(it["id"], "sheet ok" if ok else "sheet FALHOU", f"{cenas} cenas", "áudio" if it.get("audio") else "sem áudio")
    if fotos:
        # Uma entrada por foto + hstack/xstack. O concat demuxer com JPEGs de tamanhos diferentes só desenhava a
        # primeira foto (visto em 25/11 com 3 prints de 1206x1581, 1203x1623 e 1206x772).
        fotos = fotos[:18]
        ent, cad = [], []
        for k, f in enumerate(fotos):
            ent += ["-i", f]
            cad.append(f"[{k}:v]scale=432:768:force_original_aspect_ratio=decrease,pad=432:768:(ow-iw)/2:(oh-ih)/2:color=gray[v{k}]")
        n, cols = len(fotos), min(len(fotos), 6)
        if n == 1:
            fc = cad[0].replace("[v0]", "")
        else:
            lay = "|".join(f"{(k % cols) * 436}_{(k // cols) * 772}" for k in range(n))
            fc = ";".join(cad) + ";" + "".join(f"[v{k}]" for k in range(n)) + f"xstack=inputs={n}:layout={lay}:fill=black"
        r = ff(*ent, "-filter_complex", fc, "-frames:v", "1", str(mat / "sheets" / "fotos.jpg"))
        print("fotos.jpg", "ok" if r.returncode == 0 else r.stderr[-300:])
    (mat / "inventario.json").write_text(json.dumps(inv, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main(sys.argv[1:])
