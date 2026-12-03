"""Mede o ritmo de uma referência (ou do nosso render) com ffmpeg + transcrição. Só stdlib.

    python3 -I medir_ritmo.py VIDEO.mp4 [TRANSCRICAO.json] [--nome rotulo]

Saída (JSON no stdout e uma linha de tabela para references/medicoes.md):
- duração; cortes/min (cena > 0,25); eventos/min (cena > 0,10, inclui troca de layout e B-roll);
- intervalo entre eventos: mediana e maior (a meta é nunca passar de 3 s);
- palavras/min, primeira palavra (s), maior pausa entre palavras (s);
- LUFS integrado, LRA e true peak (ebur128).
Limite: jump cut no mesmo enquadramento escapa do detector; legenda animada conta como evento só se mudar
bastante a imagem. Use como comparação entre vídeos, não como verdade absoluta.

Baixar referência: `uvx yt-dlp -o "%(id)s.%(ext)s" --write-info-json URL` (reels, TikTok, YouTube). Carrossel de
imagens dá "No video formats found" e o gallery-dl dá 401: abra no navegador embutido e colete os img.src dos slides.
"""
import json
import re
import statistics as st
import subprocess
import sys
from pathlib import Path


def cenas(video, limiar):
    err = subprocess.run(["ffmpeg", "-v", "info", "-i", str(video), "-vf", f"select='gt(scene,{limiar})',showinfo", "-an", "-f", "null", "-"],
                         capture_output=True, text=True).stderr
    return [float(x) for x in re.findall(r"pts_time:([\d.]+)", err)]


def duracao(video):
    return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(video)],
                                capture_output=True, text=True).stdout.strip())


def loud(video):
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(video), "-vn", "-af", "ebur128=peak=true", "-f", "null", "-"],
                       capture_output=True, text=True).stderr
    s = r[r.rfind("Summary:"):]
    g = lambda k: (re.search(rf"{k}:\s+(-?[\d.]+|-inf)", s) or [None, "nan"])[1]
    return dict(lufs=float(g("I").replace("-inf", "-99")), lra=float(g("LRA").replace("-inf", "0")), true_peak=float(g("Peak").replace("-inf", "-99")))


def palavras(tj):
    d = json.loads(Path(tj).read_text())
    segs = d["segments"] if isinstance(d, dict) else d
    out = []
    for s in segs:
        for w in s.get("words", []):
            out.append((w.get("start", w.get("s")), w.get("end", w.get("e")), w.get("word", w.get("w", "")).strip()))
    return out


def main(a):
    if not a:
        raise SystemExit(__doc__)
    video = a[0]
    tj = a[1] if len(a) > 1 and not a[1].startswith("--") else None
    nome = a[a.index("--nome") + 1] if "--nome" in a else Path(video).stem
    dur = duracao(video)
    c25, c10 = cenas(video, 0.25), cenas(video, 0.10)
    ev = []
    for x in sorted([0.0] + c10 + [dur]):  # junta eventos a menos de 0,2 s (transição de vários quadros)
        if not ev or x - ev[-1] >= 0.2:
            ev.append(x)
    gaps = [b - a_ for a_, b in zip(ev, ev[1:])]
    out = dict(nome=nome, duracao=round(dur, 2), cortes_min=round(len(c25) / dur * 60, 1), eventos_min=round(len(c10) / dur * 60, 1),
               intervalo_mediana=round(st.median(gaps), 2) if gaps else None, intervalo_maior=round(max(gaps), 2) if gaps else None,
               **loud(video))
    if tj:
        ws = palavras(tj)
        if ws:
            pausas = [b[0] - a_[1] for a_, b in zip(ws, ws[1:])]
            out.update(palavras_min=round(len(ws) / dur * 60), primeira_palavra=round(ws[0][0], 2),
                       maior_pausa=round(max(pausas), 2) if pausas else 0, abertura=" ".join(w[2] for w in ws[:14]))
    print(json.dumps(out, ensure_ascii=False, indent=1))
    print(f'| {nome} | {out["duracao"]} s | {out["cortes_min"]} | {out["eventos_min"]} | {out["intervalo_mediana"]} / {out["intervalo_maior"]} s | '
          f'{out.get("palavras_min", "—")} | {out.get("primeira_palavra", "—")} s | {out["lufs"]} |')


if __name__ == "__main__":
    main(sys.argv[1:])
