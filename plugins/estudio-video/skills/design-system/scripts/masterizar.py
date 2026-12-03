"""Masteriza um render a -14 LUFS / true peak -1 dBTP com estudio_ds.mix (roda em python3 -I).

    python3 -I <design-system>/scripts/masterizar.py <reel>/renders/draft.mp4 <reel>/renders/final.mp4 [--tp -1] [--lufs -14]

`python3 -I -m estudio_ds.mix` NÃO funciona: o -I tira o cwd (e a pasta do script) do sys.path. Este arquivo
põe a própria pasta no path, como o teste_fumaca.py. Use o tp padrão (-1): o limitador pós-loudnorm já deixa a
margem do AAC; passar tp=-2 com o limitador novo leva o TP a -2,4/-2,7 (bf-c).
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from estudio_ds import mix, tokens as T  # noqa: E402


def main(a):
    pos = [x for i, x in enumerate(a) if not x.startswith("--") and (i == 0 or not a[i - 1].startswith("--"))]
    if len(pos) != 2:
        raise SystemExit(__doc__)
    tp = float(a[a.index("--tp") + 1]) if "--tp" in a else T.TRUE_PEAK
    lufs = float(a[a.index("--lufs") + 1]) if "--lufs" in a else T.LUFS_ALVO
    r = mix.masterizar(Path(pos[0]), Path(pos[1]), lufs=lufs, tp=tp)
    print(json.dumps(r))
    if abs(r["lufs"] - lufs) > 1 or r["true_peak"] > tp:
        print(f"AVISO: fora do alvo ({lufs} LUFS ±1, TP <= {tp})", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main(sys.argv[1:])
