"""SFX e música da biblioteca do servidor: preparar (cortar cauda a -50 dB, medir ataque), achar trecho de energia.

Só ffmpeg + stdlib (roda em python3 -I). O ffmpeg lê o arquivo: isso evita o bug do soundfile com caminho NFD
("Notificação" no volume do servidor). Use caminho_real() para achar o arquivo mesmo com acento em outra forma.

Saída de preparar(): assets/audio/<nome>.wav (48 kHz, estéreo, 16 bits) e a entrada em assets/audio/sons.json:
{"<nome>": {"fonte", "sync", "dur", "pico_db"}}. sync = instante do ataque no arquivo; a Pagina subtrai o sync
para o ataque cair no evento.
"""
from __future__ import annotations

import array
import json
import math
import os
import subprocess
import unicodedata
from pathlib import Path

from . import projeto as _P

_CFG = _P.atual()
# biblioteca de SFX/músicas do projeto (som.biblioteca no projeto.json); None = sem biblioteca local
BIBLIOTECA = _P.caminho(_CFG["som"]["biblioteca"], _CFG)
SFX = BIBLIOTECA / _CFG["som"]["sfx"] if BIBLIOTECA else None
MUSICAS = BIBLIOTECA / _CFG["som"]["musicas"] if BIBLIOTECA else None

# mapa de uso: nome -> (pasta da biblioteca, modo de sync, volume inicial). Ver references/sfx.md.
MAPA = {k: tuple(v) for k, v in _CFG["som"]["mapa"].items()}


def caminho_real(p) -> Path:
    """Resolve o caminho comparando cada parte em NFC (o volume do servidor guarda nomes em NFD)."""
    p = Path(p)
    if p.exists():
        return p
    atual = Path(p.anchor or "/")
    for parte in p.parts[1:] if p.is_absolute() else p.parts:
        alvo = unicodedata.normalize("NFC", parte)
        achou = next((n for n in os.listdir(atual) if unicodedata.normalize("NFC", n) == alvo), None)
        if achou is None:
            raise FileNotFoundError(f"{parte} não existe em {atual}")
        atual = atual / achou
    return atual


def listar(pasta: str, ext=(".wav", ".mp3", ".aif", ".aiff")) -> list[Path]:
    if SFX is None:
        raise FileNotFoundError("projeto sem som.biblioteca no .estudio-video/projeto.json: passe o caminho do SFX direto ao preparar()")
    base = caminho_real(SFX / pasta)
    return sorted(q for q in base.iterdir() if q.suffix.lower() in ext)


def _pcm(src, sr: int = 48000) -> array.array:
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(src), "-ac", "1", "-ar", str(sr), "-f", "s16le", "-"],
                         check=True, capture_output=True).stdout
    a = array.array("h"); a.frombytes(raw)
    return a


def _rms_db(a, sr, janela=0.005):
    n = max(1, int(janela * sr)); out = []
    for k in range(0, len(a), n):
        seg = a[k:k + n]
        e = sum(v * v for v in seg) / max(1, len(seg))
        out.append(10 * math.log10(e / 32768 ** 2 + 1e-12))
    return out, n / sr


def medir(src, modo: str = "ataque", cauda_db: float = -50.0) -> dict:
    """sync (s): ataque = 1ª janela a até 6 dB do pico; pico = instante do pico (riser: fim do crescendo).
    fim (s): última janela acima de cauda_db dBFS."""
    sr = 48000
    a = _pcm(src, sr)
    db, dt = _rms_db(a, sr)
    if not db:
        raise ValueError(f"áudio vazio: {src}")
    pk = max(db); ipk = db.index(pk)
    sync = ipk * dt if modo == "pico" else next(i for i, v in enumerate(db) if v >= pk - 6) * dt
    fim = (max([i for i, v in enumerate(db) if v > cauda_db] or [len(db) - 1]) + 1) * dt
    return dict(sync=round(sync, 3), fim=round(min(fim, len(a) / sr), 3), pico_db=round(pk, 1), dur_original=round(len(a) / sr, 3))


def preparar(src, nome: str, destino_audio, modo: str | None = None, cauda_db: float = -50.0, fade: float = 0.015) -> dict:
    """Copia o SFX para assets/audio/<nome>.wav cortando a cauda e registra o sync em sons.json."""
    src = caminho_real(src)
    modo = modo or MAPA.get(nome, ("", "ataque", .5))[1]
    m = medir(src, modo, cauda_db)
    dest = Path(destino_audio); dest.mkdir(parents=True, exist_ok=True)
    out = dest / f"{nome}.wav"
    dur = m["fim"] + 0.02
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(src), "-t", f"{dur:.3f}", "-af",
                    f"afade=t=out:st={max(0, dur - fade):.3f}:d={fade}", "-ar", "48000", "-ac", "2", "-c:a", "pcm_s16le", str(out)], check=True)
    reg = dict(fonte=str(src), sync=m["sync"], dur=round(dur, 3), pico_db=m["pico_db"], modo=modo)
    sj = dest / "sons.json"
    d = json.loads(sj.read_text()) if sj.exists() else {}
    d[nome] = reg
    sj.write_text(json.dumps(d, ensure_ascii=False, indent=1))
    return reg


def trecho_de_energia(musica, dur: float, passo: float = 0.5, evitar_inicio: float = 4.0) -> float:
    """media_start da janela de `dur` s com mais energia média (evita a intro). A música deve ser animada,
    110-125 bpm: confira o bpm com `hyperframes beats` ou librosa."""
    sr = 8000
    a = _pcm(caminho_real(musica), sr)
    db, dt = _rms_db(a, sr, passo)
    lin = [10 ** (v / 10) for v in db]
    n = max(1, int(dur / dt))
    melhor, t = -1.0, evitar_inicio
    for i in range(int(evitar_inicio / dt), max(int(evitar_inicio / dt) + 1, len(lin) - n)):
        e = sum(lin[i:i + n]) / n
        if e > melhor:
            melhor, t = e, i * dt
    return round(t, 2)


def preparar_musica(src, destino_audio, nome: str = "musica") -> dict:
    """Copia a música para assets/audio/<nome>.wav (48 kHz estéreo)."""
    src = caminho_real(src)
    out = Path(destino_audio) / f"{nome}.wav"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(src), "-ar", "48000", "-ac", "2", "-c:a", "pcm_s16le", str(out)], check=True)
    return dict(fonte=str(src), arquivo=str(out))
