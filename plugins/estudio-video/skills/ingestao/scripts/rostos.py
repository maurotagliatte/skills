"""Rosto por clipe (Haar), em px do quadro normalizado 1080x1920 (o mesmo espaço do enquadramento).

    uv run --no-project --with "opencv-python-headless==4.10.0.84" --with "numpy<2.3" python -I rostos.py SAIDA.json V1.mp4 [V2.mp4 ...]
    ... rostos.py SAIDA.json --material PASTA_MATERIAL   (todos os vídeos do inventário, sem duplicatas)
    (opção --a-cada 0.5 = um quadro a cada 0,5 s; padrão 1 s)

Versão fixada: o opencv mais novo vem sem CascadeClassifier. Por clipe: mediana de cx, cy, w, h dos quadros com
rosto, a variação (desvio de cy, para saber se precisa medir por corte) e a fração de quadros com rosto.
Rodar de novo por CORTE (--trechos id:in:out) depois da EDL: a altura do rosto muda entre tomadas.
"""
import json
import sys
from pathlib import Path

import cv2
import numpy as np

CASCADE = cv2.data.haarcascades + "haarcascade_frontalface_default.xml"


def medir(video, ini=0.0, fim=None, passo=1.0):
    det = cv2.CascadeClassifier(CASCADE)
    cap = cv2.VideoCapture(str(video))
    dur = cap.get(cv2.CAP_PROP_FRAME_COUNT) / (cap.get(cv2.CAP_PROP_FPS) or 30)
    fim = min(fim or dur, dur)
    achados, n = [], 0
    t = ini
    while t < fim:
        cap.set(cv2.CAP_PROP_POS_MSEC, t * 1000)
        ok, fr = cap.read()
        t += passo
        if not ok:
            continue
        n += 1
        h, w = fr.shape[:2]
        sx, sy = 1080 / w, 1920 / h  # espaço normalizado (cover em 9:16)
        s = max(sx, sy)
        ox, oy = (w * s - 1080) / 2, (h * s - 1920) / 2
        g = cv2.equalizeHist(cv2.cvtColor(fr, cv2.COLOR_BGR2GRAY))
        fs = det.detectMultiScale(g, 1.1, 6, minSize=(int(w * 0.15), int(w * 0.15)))
        if len(fs):
            x, y, fw, fh = max(fs, key=lambda f: f[2] * f[3])
            achados.append((x * s - ox + fw * s / 2, y * s - oy + fh * s / 2, fw * s, fh * s))
    if not achados:
        return dict(rosto=False, fracao=0.0)
    a = np.array(achados)
    med = np.median(a, axis=0)
    return dict(rosto=True, cx=round(float(med[0])), cy=round(float(med[1])), w=round(float(med[2])), h=round(float(med[3])),
                desvio_cy=round(float(a[:, 1].std()), 1), fracao=round(len(achados) / max(n, 1), 2))


def main(a):
    if len(a) < 2:
        raise SystemExit(__doc__)
    passo = float(a[a.index("--a-cada") + 1]) if "--a-cada" in a else 1.0
    out = Path(a[0])
    res = json.loads(out.read_text()) if out.exists() else {}
    if "--trechos" in a:  # video id:in:out id:in:out ...
        i = a.index("--trechos")
        video = a[1]
        for tr in a[i + 1:]:
            if tr.startswith("--"):
                break
            cid, si, so = tr.split(":")
            res[cid] = medir(video, float(si), float(so), min(passo, 0.5))
            print(cid, res[cid])
    else:
        videos = a[1:]
        if "--material" in a:  # vídeos do inventário, sem duplicatas e sem fotos (o glob brutos/*.mp4 não pega .mov)
            mat = Path(a[a.index("--material") + 1])
            videos = [it["link"] for it in json.loads((mat / "inventario.json").read_text())
                      if it["tipo"] == "video" and not it.get("duplicado_de")]
        for v in videos:
            if v.startswith("--") or Path(v).is_dir():
                continue
            if v.replace(".", "").isdigit():
                continue
            res[Path(v).stem] = medir(v, passo=passo)
            print(Path(v).stem, res[Path(v).stem])
    out.write_text(json.dumps(res, indent=1))


if __name__ == "__main__":
    main(sys.argv[1:])
