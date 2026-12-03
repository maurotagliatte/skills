"""Mix final a -14 LUFS: highpass 80 Hz, acompressor, loudnorm em 2 passes e limitador de pico (true peak -1 dBTP).

    python3 -I <design-system>/scripts/masterizar.py <reel>/renders/draft.mp4 <reel>/renders/final.mp4

(`python3 -I -m estudio_ds.mix` falha: o -I tira o cwd do sys.path. O masterizar.py põe a pasta no path.)
Use o tp padrão (-1): o limitador já desconta a margem do AAC (MARGEM_AAC). tp=-2 com o limitador dá -2,4/-2,7.
O vídeo é copiado sem recodificar; só o áudio é refeito (AAC 48 kHz 192k). Depois, medir() confirma.

True peak: o `loudnorm linear=true` não segura o pico quando precisa de ganho (+7 dB no reel-bf-b deu -0,4 dBTP),
e o AAC ainda sobe ~1 dB. Por isso, depois do loudnorm (que sai a 192 kHz, ~true peak), entra um `alimiter` com
teto = `tp - 1,2 dB` (-2,2 dBFS no alvo -1), sem auto-level. Se a medida do arquivo final ainda passar de `tp`,
o teto desce 0,5 dB e refaz (até 3 vezes). `teto=None` desliga o limitador (comportamento antigo).
"""
from __future__ import annotations

import json
import re
import subprocess
import sys
from pathlib import Path

from . import tokens as T

CADEIA = "highpass=f=80,acompressor=threshold=-20dB:ratio=3:attack=10:release=120:makeup=2"
MARGEM_AAC = 1.2   # dB entre o teto do limitador e o alvo de true peak (o AAC sobe o pico ~1 dB)


def _loudnorm_json(stderr: str) -> dict:
    m = re.findall(r"\{[^{}]*\"input_i\"[^{}]*\}", stderr, re.S)
    if not m:
        raise RuntimeError("loudnorm não devolveu medidas:\n" + stderr[-1500:])
    return json.loads(m[-1])


def masterizar(entrada, saida, lufs: float = T.LUFS_ALVO, tp: float = T.TRUE_PEAK, lra: float = 7.0,
               teto: float | None = "padrao", tentativas: int = 3) -> dict:
    """teto em dBFS do limitador pós-loudnorm; "padrao" = tp - MARGEM_AAC; None = sem limitador."""
    e, s = str(entrada), str(saida)
    p1 = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", e, "-vn", "-af",
                         f"{CADEIA},loudnorm=I={lufs}:TP={tp}:LRA={lra}:print_format=json", "-f", "null", "-"],
                        capture_output=True, text=True, check=True)
    m = _loudnorm_json(p1.stderr)
    af = (f"{CADEIA},loudnorm=I={lufs}:TP={tp}:LRA={lra}:measured_I={m['input_i']}:measured_TP={m['input_tp']}:"
          f"measured_LRA={m['input_lra']}:measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true:print_format=summary")
    if teto == "padrao":
        teto = tp - MARGEM_AAC
    for _ in range(max(1, tentativas)):
        lim = "" if teto is None else (f",alimiter=limit={10 ** (teto / 20):.4f}:attack=1:release=60:level=0:latency=1")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", e, "-map", "0:v:0", "-map", "0:a:0", "-c:v", "copy",
                        "-af", af + lim + ",aresample=48000", "-ar", "48000", "-c:a", "aac", "-b:a", "192k",
                        "-movflags", "+faststart", s], check=True)
        r = medir(s)
        if teto is None or r["true_peak"] <= tp:
            break
        teto -= 0.5
    r["teto_limitador"] = None if teto is None else round(teto, 2)
    return r


def medir(arquivo) -> dict:
    """LUFS integrado, LRA e true peak (ebur128)."""
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(arquivo), "-vn", "-af", "ebur128=peak=true", "-f", "null", "-"],
                       capture_output=True, text=True, check=True).stderr
    resumo = r[r.rfind("Summary:"):]
    num = lambda k: float(re.search(rf"{k}:\s+(-?[\d.]+|-inf)", resumo).group(1).replace("-inf", "-99"))
    return dict(lufs=num("I"), lra=num("LRA"), true_peak=num("Peak"))


if __name__ == "__main__":
    raise SystemExit("use: python3 -I <design-system>/scripts/masterizar.py ENTRADA SAIDA")
