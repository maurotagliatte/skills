"""EDL a partir de palavras do Whisper: achar frases, cortar com folga, montar a timeline e reposicionar as palavras.

Formato de palavra usado em toda a lib: dict(w=str, s=float, e=float) em segundos do bruto.
Formato de corte (EDL): dict(id, bruto, source_in, source_out, punch, texto, destaque, words=[...], + qualquer chave
extra do roteiro, como pergunta e componente). Cartão sem fala (CTA não gravado): dict(id, tipo="cartao", dur,
linhas=[...]); `timeline()` soma a duração e `palavras_na_timeline()` o pula. Use `falas(tl)` para iterar só os
cortes com vídeo e `fim_da_fala(tl)` para o instante em que a voz acaba.
"""
from __future__ import annotations

import json
import re
import struct
import subprocess
import unicodedata
from pathlib import Path

from . import tokens as T


def norm(w: str) -> str:
    """minúsculo, sem acento nem pontuação: para comparar fala com roteiro."""
    w = unicodedata.normalize("NFD", w.lower())
    w = "".join(c for c in w if unicodedata.category(c) != "Mn")
    return re.sub(r"[^\w⁺]", "", w)


def carregar_palavras(json_path) -> list[dict]:
    """Lê o JSON do faster-whisper (segments[].words[]) ou uma lista já plana."""
    d = json.loads(Path(json_path).read_text())
    if isinstance(d, list):
        return [dict(w=x.get("w", x.get("word", "")).strip(), s=x.get("s", x.get("start")), e=x.get("e", x.get("end"))) for x in d]
    return [dict(w=w["word"].strip(), s=w["start"], e=w["end"]) for s in d["segments"] for w in s.get("words", [])]


def achar_frase(words: list[dict], frase: str, depois: float = 0.0) -> tuple[float, float]:
    """(início da 1ª palavra, fim da última) da primeira ocorrência de `frase` a partir de `depois`."""
    alvo = [norm(x) for x in frase.split() if norm(x)]
    ws = [norm(w["w"]) for w in words]
    for i in range(len(words) - len(alvo) + 1):
        if words[i]["s"] < depois - 1e-3:
            continue
        if ws[i:i + len(alvo)] == alvo:
            return words[i]["s"], words[i + len(alvo) - 1]["e"]
    raise ValueError(f"frase não encontrada: {frase!r} (depois de {depois})")


def corte(words: list[dict], ini: float, fim: float, folga_in: float = 0.06, folga_out: float = 0.12,
          vizinho: float = 0.02) -> tuple[float, float]:
    """Entrada/saída do corte com folga, sem invadir a palavra vizinha.
    O Whisper estica palavras sobre pausas: confira com vale_de_energia() e re-transcrevendo o render."""
    prev = max([w["e"] for w in words if w["s"] < ini - 1e-3] or [-1.0])
    nxt = min([w["s"] for w in words if w["s"] >= fim - 1e-3] or [fim + 0.3])
    i = max(min(prev + vizinho, ini), ini - folga_in, 0.0)
    o = min(nxt - vizinho, fim + folga_out)
    return round(i, 3), round(o, 3)


TOL_CORTE = 0.03   # o Whisper passa até 20 ms do source_out que o próprio corte() fixou com vizinho=0,02 (A, B, C)
CAMPOS_EDL = ("id", "bruto", "source_in", "source_out", "punch", "texto", "destaque", "words")
_INTERNOS = {"frase", "depois", "ini", "fim", "folga_in", "folga_out"}


def eh_cartao(c: dict) -> bool:
    return c.get("tipo") == "cartao" or not c.get("bruto")


def montar_edl(cortes: list[dict], transcricoes: dict[str, list[dict]]) -> list[dict]:
    """cortes: [{id, bruto, frase | (ini, fim), punch?, destaque?, pergunta?, componente?, ...}] -> EDL com
    source_in/out e palavras do trecho. `frase` usa achar_frase; `depois` desambigua frases repetidas.
    Chaves extras (pergunta, componente, notas...) são copiadas para a saída.
    Cartão sem bruto: {"id": "CTA", "tipo": "cartao", "dur": 3.5, "linhas": [...]} entra como está.
    Dois cortes seguidos do mesmo bruto não se sobrepõem: a entrada do 2º sobe até a saída do 1º (com aviso)."""
    out = []
    for n, c in enumerate(cortes):
        if eh_cartao(c):
            if "dur" not in c:
                raise ValueError(f"cartão {c.get('id', n)} sem 'dur'")
            out.append(dict(c, id=c.get("id", f"{n + 1:02d}"), tipo="cartao", dur=float(c["dur"]), words=[]))
            continue
        ws = transcricoes[c["bruto"]]
        if "frase" in c:
            a, b = achar_frase(ws, c["frase"], c.get("depois", 0.0))
        else:
            a, b = c["ini"], c["fim"]
        i, o = corte(ws, a, b, c.get("folga_in", 0.06), c.get("folga_out", 0.12))
        ant = out[-1] if out else None
        if ant and not eh_cartao(ant) and ant["bruto"] == c["bruto"] and ant["source_out"] > i and i >= ant["source_in"]:
            print(f"AVISO edl: {c.get('id', n)} entrava em {i:.3f}, antes da saída do corte anterior do mesmo bruto "
                  f"({ant['source_out']:.3f}); entrada movida para {ant['source_out']:.3f}")
            i = ant["source_out"]
        ww = [w for w in ws if w["e"] > i + 0.08 and w["s"] < o - 0.05]
        reg = dict(id=c.get("id", f"{n + 1:02d}"), bruto=c["bruto"], source_in=i, source_out=o,
                   punch=c.get("punch", n % 2), texto=" ".join(w["w"] for w in ww),
                   destaque=c.get("destaque", ""), words=ww)
        reg.update({k: v for k, v in c.items() if k not in CAMPOS_EDL and k not in _INTERNOS})
        out.append(reg)
    return out


def timeline(edl: list[dict], fps: int = T.FPS) -> tuple[list[tuple[dict, float, float]], float]:
    """[(corte, t0, dur)] com durações quantizadas em quadros, e o fim (cartões inclusos)."""
    t, tl = 0.0, []
    for c in edl:
        q = round((c["dur"] if eh_cartao(c) else c["source_out"] - c["source_in"]) * fps)
        d = q / fps
        tl.append((c, round(t, 6), d))
        t = round(t + d, 6)
    return tl, t


def falas(tl) -> list[tuple[dict, float, float]]:
    """Só os cortes com vídeo (tira os cartões)."""
    return [x for x in tl if not eh_cartao(x[0])]


def fim_da_fala(tl) -> float:
    """Fim do último corte com vídeo."""
    f = falas(tl)
    return round(f[-1][1] + f[-1][2], 6) if f else 0.0


def palavras_na_timeline(tl, correcoes: dict | None = None, tol: float = TOL_CORTE) -> list[dict]:
    """Palavras em tempo de timeline, com grafia corrigida (só grafia: nunca mude o sentido clínico).
    `correcoes` aceita grafia global {"radia": "irradia"} e por corte {"02": {"o": "no"}, "05": {"de": "da"}}
    (valor dict = por corte; "de"->"da" só podia valer num corte). `cortada` = a palavra passa do corte mais que `tol`."""
    correcoes = correcoes or {}
    glob = {k: v for k, v in correcoes.items() if isinstance(v, str)}
    W = []
    for c, t0, d in tl:
        if eh_cartao(c):
            continue
        loc = correcoes.get(c["id"]) if isinstance(correcoes.get(c["id"]), dict) else {}
        for w in c["words"]:
            txt = loc.get(w["w"], glob.get(w["w"], w["w"]))
            s = t0 + w["s"] - c["source_in"]
            e = min(t0 + w["e"] - c["source_in"], t0 + d)
            W.append(dict(w=txt, s=round(max(s, t0), 3), e=round(e, 3), clip=c["id"],
                          cortada=(w["s"] < c["source_in"] - tol or w["e"] > c["source_out"] + tol)))
    return W


def conferir_cortes(tl, tol: float = TOL_CORTE, medidos_por_energia=()) -> None:
    """Para se alguma palavra passa do corte mais que `tol` (sílaba comida). `medidos_por_energia`: ids cuja
    entrada foi medida no vale de energia (a 1ª palavra do Whisper pode começar antes; só a saída é conferida).
    O QA re-transcreve o render de qualquer jeito: o Whisper estica palavras sobre o silêncio."""
    for c, _, _ in falas(tl):
        if not c["words"]:
            continue
        ini = 0.0 if c["id"] in medidos_por_energia else c["source_in"] - min(w["s"] for w in c["words"])
        passa = max(0.0, max(w["e"] for w in c["words"]) - c["source_out"], ini)
        if passa > tol:
            raise AssertionError(f"corte {c['id']} comeu sílaba ({passa:.3f} s > {tol}): ajuste source_in/out "
                                 f"(edl.vale_de_energia) e re-transcreva o render")


def tempo_da_palavra(W: list[dict], palavra: str, depois: float = 0.0) -> float:
    """Instante (timeline) da palavra; compara normalizado, então 'potássio,' acha 'potássio'."""
    alvo = norm(palavra)
    for w in W:
        if w["s"] >= depois - 1e-3 and norm(w["w"]) == alvo:
            return w["s"]
    raise ValueError(f"palavra não encontrada: {palavra!r} depois de {depois}")


def vale_de_energia(wav_16k_mono, t: float, janela: float = 0.12, passo: float = 0.005) -> float:
    """Instante de menor energia em [t - janela, t + janela] num WAV PCM 16 bits mono (o curador extrai em material/audio/).
    Use para mover a entrada/saída do corte para o silêncio entre sílabas."""
    import wave
    with wave.open(str(wav_16k_mono)) as f:
        sr = f.getframerate(); assert f.getsampwidth() == 2 and f.getnchannels() == 1, "precisa de PCM 16 bits mono"
        a = max(0, int((t - janela) * sr)); b = int((t + janela) * sr)
        f.setpos(a); raw = f.readframes(b - a)
    x = struct.unpack(f"<{len(raw) // 2}h", raw)
    n = max(1, int(0.01 * sr)); h = max(1, int(passo * sr))
    best, bt = None, t
    for k in range(0, max(1, len(x) - n), h):
        e = sum(v * v for v in x[k:k + n])
        if best is None or e < best:
            best, bt = e, (a + k + n / 2) / sr
    return round(bt, 3)


def salvar_edl(edl: list[dict], path) -> None:
    Path(path).write_text(json.dumps(edl, ensure_ascii=False, indent=1))


def resumo(edl: list[dict]) -> str:
    tl, fim = timeline(edl)
    linhas = [(f"{c['id']:>4} {'cartão':>6} {'':>15}  {d:5.2f}s  {t0 + d:6.2f}  {' / '.join(c.get('linhas', []))}" if eh_cartao(c) else
               f"{c['id']:>4} {c['bruto']:>6} {c['source_in']:7.2f}-{c['source_out']:7.2f}  {d:5.2f}s  {t0 + d:6.2f}  {c['texto']}")
              for c, t0, d in tl]
    return "\n".join(linhas + [f"total da fala: {fim_da_fala(tl):.2f} s" + (f" · com cartões: {fim:.2f} s" if fim != fim_da_fala(tl) else "")])


def extrair_wav_16k(video, dest) -> Path:
    """Áudio mono 16 kHz para vale_de_energia e re-transcrição."""
    dest = Path(dest)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(video), "-vn", "-ac", "1", "-ar", "16000", "-c:a", "pcm_s16le", str(dest)], check=True)
    return dest
