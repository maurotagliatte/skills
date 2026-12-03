"""Mídia do projeto: normalizar footage (1080x1920, 30 fps, áudio 48 kHz), quadro still, fontes, contact sheet.
Só ffmpeg + stdlib."""
from __future__ import annotations

import shutil
import subprocess
from pathlib import Path

from . import projeto as _P

_CFG = _P.atual()
FONTES = _P.caminho(_CFG["fontes"]["pasta"], _CFG) if _CFG.get("_pasta") else Path(__file__).resolve().parents[2] / "assets/fonts"


def normalizar(src, dst, crf: int = 16) -> Path:
    """Footage para o HyperFrames: preenche 1080x1920 (rotação aplicada pelo ffmpeg), 30 fps CFR, GOP curto
    para o seek ser exato, AAC 48 kHz. Sem áudio no bruto? Gera faixa muda para manter o padrão."""
    dst = Path(dst); dst.parent.mkdir(parents=True, exist_ok=True)
    tem_audio = bool(subprocess.run(["ffprobe", "-v", "error", "-select_streams", "a", "-show_entries", "stream=index", "-of", "csv=p=0", str(src)],
                                    capture_output=True, text=True).stdout.strip())
    cmd = ["ffmpeg", "-v", "error", "-y", "-i", str(src)]
    if not tem_audio:
        cmd += ["-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo", "-shortest"]
    cmd += ["-vf", "scale=1080:1920:force_original_aspect_ratio=increase:flags=lanczos,crop=1080:1920,fps=30,setsar=1",
            "-c:v", "libx264", "-preset", "medium", "-crf", str(crf), "-pix_fmt", "yuv420p", "-g", "15",
            "-c:a", "aac", "-ar", "48000", "-ac", "2", "-b:a", "192k", "-movflags", "+faststart", str(dst)]
    subprocess.run(cmd, check=True)
    return dst


def quadro(src, t: float, dst) -> Path:
    """Still em t (s) para o fundo do CTA ou para a prancha do Figma."""
    dst = Path(dst); dst.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{t:.3f}", "-i", str(src), "-frames:v", "1", "-q:v", "2", str(dst)], check=True)
    return dst


def copiar_fontes(raiz) -> list[Path]:
    """Fontes do projeto (`fontes` no projeto.json, pasta .estudio-video/fontes/) em <raiz>/assets/fonts/."""
    d = Path(raiz) / "assets/fonts"; d.mkdir(parents=True, exist_ok=True)
    pedidos = [a["arquivo"] for k in ("titulo", "texto") for a in _CFG["fontes"][k].get("arquivos", [])]
    faltam = [n for n in pedidos if not (FONTES / n).exists()]
    if faltam:
        print(f"AVISO midia: fontes ausentes em {FONTES}: {', '.join(faltam)} (a página cai na fonte do sistema)")
    return [Path(shutil.copy2(FONTES / n, d / n)) for n in pedidos if (FONTES / n).exists()]


def contact_sheet(src, dst, colunas: int = 5, linhas: int = 4, largura: int = 216, a_cada: float | None = None) -> Path:
    """Folha de contato de um vídeo: um quadro a cada `a_cada` s (padrão: duração / colunas*linhas)."""
    dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(src)],
                               capture_output=True, text=True, check=True).stdout.strip() or 1)
    passo = a_cada or max(dur / (colunas * linhas), 0.2)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(src), "-vf",
                    f"fps=1/{passo:.3f},scale={largura}:-2,tile={colunas}x{linhas}:padding=4:margin=4", "-frames:v", "1", str(dst)], check=True)
    return Path(dst)
