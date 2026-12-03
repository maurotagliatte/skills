"""Transcreve vídeos/áudios com faster-whisper large-v3-turbo local (CTranslate2), palavra a palavra, em pt.

Uso (o modelo já está no cache do HF hub; HF_HUB_OFFLINE=1 garante que nada é baixado):
  HF_HUB_OFFLINE=1 uv run --no-project --with faster-whisper python -I transcrever.py SAIDA_DIR arquivo1.mp4 [arquivo2 ...] [--forcar]
  HF_HUB_OFFLINE=1 uv run --no-project --with faster-whisper python -I transcrever.py --so-carregar

Decisões que vieram de erro:
- O áudio é extraído com ffmpeg (WAV mono 16 kHz) e passado como array numpy ao transcribe(). Passar o caminho
  quebra no PyAV atual: "open() got an unexpected keyword argument 'metadata_errors'".
- device="mps" no Apple Silicon (27 s para 4,5 min de áudio); cai para CPU se o MPS não estiver disponível.
- Modelo: deepdml/faster-whisper-large-v3-turbo-ct2, compute_type="int8". Os outros nomes são reserva do cache.
- JSON que já existe: refaz se o vídeo for mais novo que o JSON (render novo na volta 2 do QA) ou com --forcar;
  senão pula e AVISA no stdout. Antes ele pulava calado (só stderr) e o QA comparou o render novo com a
  transcrição velha (reel-gravacao-2611, bf-b, bf-c).

Saída: SAIDA_DIR/<nome-sem-ext>.json no formato {"text", "language", "duration", "segments": [{start, end, text,
words: [{word, start, end, probability}]}]}, o mesmo dos build/transcricoes/*.json dos Reels anteriores.
"""
import json
import pathlib
import subprocess
import sys
import time

MODELOS = ("deepdml/faster-whisper-large-v3-turbo-ct2", "mobiuslabsgmbh/faster-whisper-large-v3-turbo", "large-v3-turbo")
DEVICES = ("mps", "cpu")


def carregar():
    from faster_whisper import WhisperModel
    erro = None
    for dev in DEVICES:
        for nome in MODELOS:
            try:
                t = time.time()
                m = WhisperModel(nome, device=dev, compute_type="int8")
                print(f"modelo carregado: {nome} ({dev}) em {time.time() - t:.1f} s", file=sys.stderr)
                return m, nome, dev
            except Exception as e:  # tenta o próximo repositório/dispositivo
                erro = e
                print(f"falhou {nome} ({dev}): {e}", file=sys.stderr)
    raise SystemExit(f"nenhum modelo carregou: {erro}")


def audio_array(arq):
    """WAV mono 16 kHz via ffmpeg -> float32 numpy (contorno do bug do PyAV com caminhos)."""
    import numpy as np
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(arq), "-vn", "-ac", "1", "-ar", "16000", "-f", "s16le", "-"],
                         check=True, capture_output=True).stdout
    return np.frombuffer(raw, np.int16).astype(np.float32) / 32768.0


def transcrever(m, arq):
    a = audio_array(arq)
    segs, info = m.transcribe(a, language="pt", word_timestamps=True, vad_filter=False, beam_size=5,
                              condition_on_previous_text=False)
    out = []
    for s in segs:
        out.append(dict(start=round(s.start, 3), end=round(s.end, 3), text=s.text,
                        words=[dict(word=w.word, start=round(w.start, 3), end=round(w.end, 3), probability=round(w.probability, 3))
                               for w in (s.words or [])]))
    return dict(text="".join(s["text"] for s in out).strip(), language=info.language, duration=round(info.duration, 3), segments=out)


def main(argv):
    if argv[:1] == ["--so-carregar"]:
        m, nome, dev = carregar()
        print(json.dumps(dict(ok=True, modelo=nome, device=dev)))
        return
    forcar = "--forcar" in argv
    argv = [a for a in argv if a != "--forcar"]
    if len(argv) < 2:
        raise SystemExit(__doc__)
    dest = pathlib.Path(argv[0]); dest.mkdir(parents=True, exist_ok=True)
    fila = []
    for a in argv[1:]:
        p = pathlib.Path(a)
        alvo = dest / (p.stem + ".json")
        if alvo.exists() and not forcar:
            if p.stat().st_mtime > alvo.stat().st_mtime:
                print(f"REFAZENDO {alvo}: {p.name} é mais novo que a transcrição")
            else:
                print(f"AVISO: pulado {p.name}, já existe {alvo} (mais novo que o vídeo). Use --forcar para refazer.")
                continue
        fila.append((p, alvo))
    if not fila:
        return
    m, nome, dev = carregar()
    for p, alvo in fila:
        t = time.time(); d = transcrever(m, p); d["modelo"] = nome; d["device"] = dev
        alvo.write_text(json.dumps(d, ensure_ascii=False, indent=1))
        print(f"{p.name}: {d['duration']} s em {time.time() - t:.1f} s -> {alvo}", file=sys.stderr)


if __name__ == "__main__":
    main(sys.argv[1:])
