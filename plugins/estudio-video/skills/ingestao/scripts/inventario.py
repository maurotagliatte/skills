"""Inventário dos brutos: ordena pela data de criação e cria links simbólicos NN_data_nome, sem mover originais.

    python3 -I inventario.py PASTA_BRUTOS PASTA_MATERIAL [--baixar]

Para se algum arquivo do iCloud não estiver baixado (dataless), a menos que receba --baixar. Duplicata = mesmo
tamanho, duração e hash parcial (meio + fim); "X 2.mov" perde para "X.mov" no desempate.

Data de criação, nesta ordem: mdls kMDItemContentCreationDate (macOS, cobre foto e vídeo) -> creation_time do
ffprobe -> EXIF DateTimeOriginal (via mdls kMDItemContentCreationDate em fotos; ffprobe também lê alguns) -> mtime.
ffprobe: duração, resolução, rotação, fps, áudio. Saída: PASTA_MATERIAL/inventario.json e PASTA_MATERIAL/brutos/NN_*.
Arquivo do WhatsApp perde metadados (mdls = hora do download): a data do nome do arquivo prevalece nesse caso.
Nomes do WhatsApp ("WhatsApp Video 2026-11-13 at 13.45.16 (2).mp4") têm a mesma hora em vários arquivos: o desempate
é o número entre parênteses e depois o nome, e o link curto R01, R02... vai no campo `id`.
"""
import datetime as dt
import json
import os
import re
import subprocess
import sys
from pathlib import Path

VIDEO = {".mp4", ".mov", ".m4v", ".mkv", ".avi", ".webm"}
FOTO = {".jpg", ".jpeg", ".png", ".heic", ".webp"}
AUDIO = {".wav", ".m4a", ".mp3", ".aac", ".aif", ".aiff"}


def _run(cmd):
    return subprocess.run(cmd, capture_output=True, text=True).stdout.strip()


PADROES_NOME = [  # data no nome do arquivo (WhatsApp, Android, iPhone exportado)
    (r"(\d{4}-\d{2}-\d{2}) at (\d{2})\.(\d{2})\.(\d{2})", lambda m: f"{m[1]} {m[2]}:{m[3]}:{m[4]}"),
    (r"(\d{4})(\d{2})(\d{2})[_-](\d{2})(\d{2})(\d{2})", lambda m: f"{m[1]}-{m[2]}-{m[3]} {m[4]}:{m[5]}:{m[6]}"),
]


def data_no_nome(p: Path):
    for rx, fmt in PADROES_NOME:
        m = re.search(rx, p.name)
        if m:
            try:
                return dt.datetime.strptime(fmt(m), "%Y-%m-%d %H:%M:%S").astimezone()
            except ValueError:
                pass
    return None


def data_criacao(p: Path):
    """Arquivo que passou pelo WhatsApp perde os metadados: o mdls vira a hora do download. Se o nome traz uma
    data que difere mais de 1 h da do mdls/mtime, vale a do nome (fonte "nome")."""
    q, fonte = _data_metadados(p)
    n = data_no_nome(p)
    if n and fonte in ("mdls", "mtime") and abs((q - n).total_seconds()) > 3600:
        return n, "nome"
    return q, fonte


def _data_metadados(p: Path):
    v = _run(["mdls", "-raw", "-name", "kMDItemContentCreationDate", str(p)])
    if v and v != "(null)":
        try:
            return dt.datetime.strptime(v, "%Y-%m-%d %H:%M:%S %z").astimezone(), "mdls"  # mdls vem em UTC
        except ValueError:
            pass
    v = _run(["ffprobe", "-v", "error", "-show_entries", "format_tags=creation_time:stream_tags=creation_time", "-of", "json", str(p)])
    try:
        d = json.loads(v or "{}")
        tags = [d.get("format", {}).get("tags", {})] + [s.get("tags", {}) for s in d.get("streams", [])]
        for t in tags:
            if t.get("creation_time"):
                return dt.datetime.fromisoformat(t["creation_time"].replace("Z", "+00:00")).astimezone(), "ffprobe"
    except Exception:
        pass
    exif = _run(["mdls", "-raw", "-name", "kMDItemExifDateTimeOriginal", str(p)])  # nem sempre existe
    if exif and exif != "(null)":
        try:
            return dt.datetime.strptime(exif, "%Y-%m-%d %H:%M:%S %z").astimezone(), "exif"
        except ValueError:
            pass
    return dt.datetime.fromtimestamp(p.stat().st_mtime).astimezone(), "mtime"


def sonda(p: Path) -> dict:
    d = json.loads(_run(["ffprobe", "-v", "error", "-show_format", "-show_streams", "-of", "json", str(p)]) or "{}")
    v = next((s for s in d.get("streams", []) if s.get("codec_type") == "video"), None)
    a = next((s for s in d.get("streams", []) if s.get("codec_type") == "audio"), None)
    out = dict(duracao=round(float(d.get("format", {}).get("duration", 0) or 0), 3), audio=bool(a))
    if v:
        rot = 0
        for sd in v.get("side_data_list", []) or []:
            if "rotation" in sd:
                rot = int(float(sd["rotation"]))
        rot = rot or int(v.get("tags", {}).get("rotate", 0) or 0)
        w, h = v.get("width"), v.get("height")
        if abs(rot) in (90, 270):
            w, h = h, w
        num, den = (v.get("avg_frame_rate") or "0/1").split("/")
        fps = round(float(num) / float(den), 3) if float(den) else 0
        rnum, rden = (v.get("r_frame_rate") or "0/1").split("/")
        rfps = round(float(rnum) / float(rden), 3) if float(rden) else 0
        out.update(largura=w, altura=h, rotacao=rot, fps=fps, vfr=abs(fps - rfps) > 0.5, vertical=bool(h and w and h > w),
                   codec=v.get("codec_name"))
        if v.get("codec_name") in ("mjpeg", "png") and out["duracao"] == 0:
            out["tipo"] = "foto"
    return out


def chave_whatsapp(p: Path):
    m = re.search(r"\((\d+)\)", p.name)
    return int(m.group(1)) if m else 0


def copia_finder(p: Path) -> int:
    """'IMG_5160 2.mov' / 'IMG_5160 3.mov' são cópias do Finder/Fotos: o original (sem sufixo) vem antes no desempate.
    Sem isso, ' ' < '.' em ASCII punha 'IMG_5160 2.mov' como original e o IMG_5160.mov como duplicata."""
    m = re.search(r" (\d+)$", p.stem)
    return int(m.group(1)) if m else 0


SF_DATALESS = 0x40000000  # iCloud: arquivo ainda não baixado (ls -lO mostra "dataless")


def nao_baixado(p: Path) -> bool:
    return bool(getattr(p.stat(), "st_flags", 0) & SF_DATALESS)


def hash_parcial(p: Path, bloco=4 << 20) -> str:
    """sha1 de tamanho + 4 MB do meio + últimos 4 MB. Pula o começo de propósito: o .mov de iPhone copiado pelo
    Fotos/Finder ("IMG_5160 2.mov") muda ~60 bytes no moov do início (creation_time do mvhd/tkhd, até ~230 KB),
    embora áudio e vídeo sejam idênticos (visto em 25/11, reel-gravacao-2611)."""
    import hashlib
    tam = p.stat().st_size
    h = hashlib.sha1(str(tam).encode())
    with open(p, "rb") as f:
        for pos in (tam // 2, max(tam - bloco, 0)):
            f.seek(pos)
            h.update(f.read(bloco))
    return h.hexdigest()[:16]


def main(a):
    a = [x for x in a if x != "--baixar"]
    if len(a) != 2:
        raise SystemExit(__doc__)
    src, mat = Path(a[0]).expanduser().resolve(), Path(a[1]).expanduser()
    (mat / "brutos").mkdir(parents=True, exist_ok=True)
    itens = []
    arquivos = [p for p in sorted(src.rglob("*")) if p.is_file() and not p.name.startswith(".") and p.suffix.lower() in VIDEO | FOTO | AUDIO]
    faltam = [p.name for p in arquivos if nao_baixado(p)]
    if faltam and "--baixar" not in sys.argv:
        # ffprobe/ffmpeg num arquivo "dataless" do iCloud ficam presos esperando o download, sem aviso.
        raise SystemExit(f"{len(faltam)} arquivo(s) do iCloud ainda não baixados: {', '.join(faltam)}\n"
                         f"Baixe antes (Finder > Baixar Agora, ou: for f in ...; do brctl download \"$f\"; done) "
                         f"ou rode com --baixar para esperar o download.")
    for p in arquivos:
        ext = p.suffix.lower()
        quando, fonte = data_criacao(p)
        tipo = "video" if ext in VIDEO else "foto" if ext in FOTO else "audio"
        itens.append(dict(original=str(p), nome=p.name, tipo=tipo, criado=quando.isoformat(), fonte_data=fonte, **sonda(p)))
    itens.sort(key=lambda x: (x["criado"], chave_whatsapp(Path(x["nome"])), copia_finder(Path(x["nome"])), x["nome"]))
    vistos = {}
    for n, it in enumerate(itens, 1):
        data = it["criado"][:16].replace("T", "_").replace(":", "")
        nome = re.sub(r"[^\w.\-]+", "-", it["nome"]).strip("-")
        link = mat / "brutos" / f"{n:02d}_{data}_{nome}"
        if link.is_symlink() or link.exists():
            link.unlink()
        os.symlink(it["original"], link)
        it.update(n=n, id=f"R{n:02d}" if it["tipo"] == "video" else f"F{n:02d}", link=str(link))
        # arquivo idêntico (já aconteceu na pasta da trend e em "IMG_5160 2.mov"): tamanho + duração + hash parcial
        chave = (os.path.getsize(it["original"]), it.get("duracao"), hash_parcial(Path(it["original"])))
        it["hash_parcial"] = chave[2]
        if chave in vistos:
            it["duplicado_de"] = vistos[chave]
        else:
            vistos[chave] = it["id"]
    (mat / "inventario.json").write_text(json.dumps(itens, ensure_ascii=False, indent=1))
    for it in itens:
        res = f'{it.get("largura")}x{it.get("altura")} rot{it.get("rotacao", 0)} {it.get("fps", "")}fps' if it["tipo"] == "video" else ""
        print(f'{it["id"]} {it["criado"][:19]} ({it["fonte_data"]}) {it["tipo"]:5} {it.get("duracao", 0):7.2f}s {res} '
              f'{"sem áudio " if it["tipo"] == "video" and not it["audio"] else ""}{"DUPLICADO de " + it["duplicado_de"] if "duplicado_de" in it else ""} {it["nome"]}')


if __name__ == "__main__":
    main(sys.argv[1:])
