"""Técnica T2 (storytelling/references/tecnicas-edicao.md): abertura em P&B com voz de rádio e virada para cor + voz cheia.

Nasceu num Reel de evento (26/11/2026). Uso:

    from estudio_ds import efeitos
    efeitos.radio("assets/footage/R05.mp4", "assets/audio/voz_radio.wav", ini=14.16, dur=T,
                  cama=sons.SFX / "<pasta>/<rádio ruim>.wav")
    p.video(..., transform=css + efeitos.filtro_css(), com_audio=False, id="v01")   # gancho mudo e em P&B
    p.som(0, "voz_radio", 1.0, sync=0)                                               # voz filtrada como faixa
    efeitos.grao(p, "grao", 0, T)                                                    # grão SVG + vinheta
    efeitos.virada(p, T, "#v01", tr_antes, "#v02", tr_depois)                        # glitch, flash, cor, punch

Regras (T2): a voz é SEMPRE áudio pré-processado com ffmpeg (nunca CSS/Web Audio); o `filter` do
vídeo usa sempre a mesma lista de funções (grayscale saturate contrast brightness), senão o GSAP salta em vez de
interpolar; grão com semente fixa (LCG) a 12 fps, para o render sair igual sempre. Só ffmpeg + stdlib.
"""
from __future__ import annotations

import re
import subprocess
from pathlib import Path

from . import tokens as T

# cadeia exata da TECNICAS.md (testada em _refs-edicao/amostras/radio_ffmpeg_teste.wav)
CADEIA_RADIO = ("highpass=f={lo}:p=2,highpass=f={lo}:p=2,lowpass=f={hi}:p=2,lowpass=f={hi}:p=2,"
                "equalizer=f=1700:t=q:w=1.0:g=6,volume=9dB,asoftclip=type=atan:threshold=0.7,"
                "acrusher=bits=9:mode=log:aa=1:mix=0.3,acompressor=threshold=-22dB:ratio=6:attack=4:release=80:makeup=3")

GRAO_SVG = ("data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' width='360' height='360'>"
            "<filter id='n'><feTurbulence type='fractalNoise' baseFrequency='.85' numOctaves='2' stitchTiles='stitch'/>"
            "<feColorMatrix type='saturate' values='0'/></filter><rect width='100%' height='100%' filter='url(%23n)'/></svg>")

CSS = """
.grao { position:absolute; inset:-60px; pointer-events:none; mix-blend-mode:overlay; background-size:360px 360px; }
.vinheta { position:absolute; inset:0; pointer-events:none; background:radial-gradient(ellipse at 50% 45%, rgba(0,0,0,0) 55%, rgba(0,0,0,.45) 100%); }
.flash { position:absolute; inset:0; background:var(--fundo); opacity:0; pointer-events:none; }
.faixas { position:absolute; inset:0; opacity:0; pointer-events:none;
  background:repeating-linear-gradient(0deg, rgba(255,255,255,.10) 0 3px, rgba(0,0,0,0) 3px 9px); }
"""


def filtro(g: float = 1, s: float = 1, c: float = 1.35, b: float = .96) -> str:
    """Valor de `filter` sempre com a mesma lista de funções (o GSAP só interpola listas iguais)."""
    return f"grayscale({g}) saturate({s}) contrast({c}) brightness({b})"


def filtro_css(**kw) -> str:
    return f"filter:{filtro(**kw)};"


def _media_db(args: list[str], filtro_af: str = "") -> float:
    af = f"{filtro_af},volumedetect" if filtro_af else "volumedetect"
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", *args, "-af", af, "-f", "null", "-"],
                       capture_output=True, text=True, check=True).stderr
    return float(re.search(r"mean_volume:\s+(-?[\d.]+)", r).group(1))


def radio(src, saida, ini: float, dur: float, cama=None, banda: tuple[int, int] = (300, 3400), cama_db: float = -26.0,
          cama_offset: float = 0.0, fade_in: float = 0.01) -> dict:
    """Voz de rádio do trecho [ini, ini+dur) de `src` (vídeo ou áudio) -> WAV 48 kHz estéreo em `saida`.

    Cadeia CADEIA_RADIO (passa-banda de 4ª ordem, presença em 1,7 kHz, saturação atan, bitcrush 30 %, compressor)
    e, se `cama` vier, estática da biblioteca em loop a `cama_db`. Sem fade de saída: o corte seco na virada é o
    impacto. Variante telefone: banda=(400, 3000). Não masterize à parte: depois do loudnorm final a voz de rádio
    fica ~2 dB abaixo da cheia, e é o desejado. Devolve {"arquivo", "dur", "orig_db", "radio_db"}."""
    src, saida = str(src), Path(saida)
    saida.parent.mkdir(parents=True, exist_ok=True)
    cad = CADEIA_RADIO.format(lo=banda[0], hi=banda[1])
    voz = f"[0:a]pan=mono|c0=0.5*c0+0.5*c1,{cad}[v]"
    if cama:
        from .sons import caminho_real
        fc = (f"{voz};[1:a]aformat=channel_layouts=mono,atrim=start={cama_offset:.3f},asetpts=PTS-STARTPTS,"
              f"highpass=f=500,lowpass=f=5000,volume={cama_db}dB[n];"
              f"[v][n]amix=inputs=2:duration=first:normalize=0,afade=t=in:d={fade_in},pan=stereo|c0=c0|c1=c0[o]")
        cmd = ["ffmpeg", "-v", "error", "-y", "-ss", f"{ini:.3f}", "-t", f"{dur:.3f}", "-i", src,
               "-stream_loop", "-1", "-i", str(caminho_real(cama)), "-filter_complex", fc]
    else:
        fc = f"{voz};[v]afade=t=in:d={fade_in},pan=stereo|c0=c0|c1=c0[o]"
        cmd = ["ffmpeg", "-v", "error", "-y", "-ss", f"{ini:.3f}", "-t", f"{dur:.3f}", "-i", src, "-filter_complex", fc]
    subprocess.run(cmd + ["-map", "[o]", "-t", f"{dur:.3f}", "-ar", "48000", "-c:a", "pcm_s16le", str(saida)], check=True)
    return dict(arquivo=str(saida), dur=round(dur, 3),
                orig_db=_media_db(["-ss", f"{ini:.3f}", "-t", f"{dur:.3f}", "-i", src, "-vn"]), radio_db=_media_db(["-i", str(saida)]))


def grao(p, id: str, t0: float, t1: float, opacidade: float = .22, vinheta: bool = True, fps_grao: int = 12, semente: int = 7) -> str:
    """Grão SVG (feTurbulence) + vinheta em [t0, t1), posição de um LCG com semente fixa a `fps_grao` quadros/s.
    Chame logo depois dos vídeos (e das marcas), antes da legenda: a ordem de pintura é a do DOM."""
    p.estilo(CSS)
    html = f'<div class="grao" style="opacity:{opacidade};background-image:url(&quot;{GRAO_SVG}&quot;)"></div>' + \
        ('<div class="vinheta"></div>' if vinheta else "")
    sel = p.el(html, t0, t1 - t0, base=1, id=id, tipo="efeito", style="position:absolute;inset:0;overflow:hidden;")
    s, k = semente, 0
    while t0 + k / fps_grao < t1 - 1e-3:
        s = (s * 1103515245 + 12345) % 2 ** 31
        p.anim(f'tl.set("{sel} .grao",{{backgroundPosition:"{s % 360}px {(s >> 9) % 360}px"}},{t0 + k / fps_grao:.3f});')
        k += 1
    return sel


def virada(p, t: float, antes: str, tr_antes: tuple[float, float, float], depois: str, tr_depois: tuple[float, float, float],
           punch: float = .08, glitch: bool = True, id: str = "virada") -> None:
    """Virada P&B -> cor no corte `t` (TECNICAS.md, T2):
    t-0,10: glitch de 3 quadros no vídeo `antes` (deslocamento + faixas + contraste estourado);
    t: flash fundo a .85 que cai em .18 s; `depois` chega saturado e assenta em .45 s, com punch +`punch` em .3 s.
    tr_* = (tx, ty, sc) do css_transform de cada vídeo (o GSAP lê o transform inline; x/y absolutos)."""
    p.estilo(CSS)
    fx = p.el('<div class="faixas"></div><div class="flash"></div>', t - .1 if glitch else t, .45, base=4, id=id, tipo="efeito",
              style="position:absolute;inset:0;")
    if glitch:
        tx, ty, sc = tr_antes
        for i, dx in enumerate((-18, 14, -8)):
            ti = t - .10 + i / T.FPS
            g = f'x:{tx + dx:.1f},y:{ty:.1f},scale:{sc},filter:"{filtro(c=2, b=1.3)}"'   # fromTo: o lint exige x/y/scale juntos
            p.anim(f'tl.fromTo("{antes}",{{{g}}},{{{g},duration:{1 / T.FPS:.3f},immediateRender:false}},{ti:.3f});',
                   f'tl.set("{fx} .faixas",{{opacity:{.9 if i != 1 else .5},y:{(i * 37) % 60}}},{ti:.3f});')
        p.anim(f'tl.set("{fx} .faixas",{{opacity:0}},{t:.3f});')
    tx, ty, sc = tr_depois
    k = (sc + punch) / sc     # punch em torno do ponto da tela (540, ROSTO_Y_ALVO), não da origem 0 0
    x0, y0 = 540 - (540 - tx) * k, T.ROSTO_Y_ALVO - (T.ROSTO_Y_ALVO - ty) * k
    p.anim(f'tl.fromTo("{fx} .flash",{{opacity:.85}},{{opacity:0,duration:.18,ease:"power2.out",immediateRender:false}},{t:.3f});',
           f'tl.fromTo("{depois}",{{filter:"{filtro(g=0, s=1.6, c=1.15, b=1.15)}"}},'
           f'{{filter:"{filtro(g=0, s=1, c=1, b=1)}",duration:.45,ease:"power2.out",immediateRender:false}},{t:.3f});',
           f'tl.fromTo("{depois}",{{scale:{sc + punch:.3f},x:{x0:.1f},y:{y0:.1f}}},{{scale:{sc},x:{tx:.1f},y:{ty:.1f},duration:.3,ease:"power3.out"}},{t:.3f});')
    p.evento(t - .1, "efeito", "glitch")
    p.evento(t, "efeito", "virada P&B -> cor")
