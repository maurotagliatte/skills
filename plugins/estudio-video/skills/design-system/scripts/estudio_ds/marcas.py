"""Cobertura de marcas de terceiros (bordado do hospital, logo em roupa, foto/marca no fundo).

OBJETO NA MÃO (transmissor de microfone etc.): por padrão NÃO se cobre (o desfoque rastreado num objeto que se move
com a mão chama mais atenção do que a marca e "parece esconder" algo). `disco_rastreado` e `desfoque_rastreado` só
desenham com `pedido=True`, e só quando o aprovador pedir (registre em DECISOES.md); sem isso avisam e não fazem nada
(`marcas.cobrir_objeto_na_mao` no projeto.json → tokens.COBRIR_TRANSMISSOR).
Desfoque de FUNDO (fotos de família na geladeira, logo parado no cenário) continua: `desfoque_fixo`.

Ordem de preferência para o que ainda se cobre (do que funcionou ao que ficou feio):
1. Enquadramento: zoom mínimo que tira a marca da borda (enquadramento.zoom_minimo_para_tirar). Sem artefato.
2. Disco rastreado: um disco na cor do tecido seguindo os pontos do rastreio (scripts/rastrear_marca.py).
   Só vale com placar >= 0,45 em todo o trecho, conferido na folha de recortes. Na blusa escura falhou.
3. Desfoque com máscara ELÍPTICA suave (o retângulo ficou feio). Em still: desfocar_elipse (Pillow).
   Em vídeo: desfoque_rastreado (backdrop-filter com máscara radial; confira no snapshot).

Pontos de rastreio: [[t_bruto, x, y, r, placar], ...] em px da footage normalizada 1080x1920.
Marca fixa: scripts/rastrear_marca.py fixo ... (molde do 1º quadro). Objeto na mão (transmissor que gira com a mão):
scripts/rastrear_marca.py edl ... (cor HSV + molde adaptativo, todos os cortes da EDL, folha com 1 linha por corte).
Marca de fundo que entra quando o celular inclina (geladeira no bf-b): desfoque_fixo, medido nos quadros BRUTOS com o
enquadramento aplicado, em todos os cortes vizinhos do mesmo bruto.
"""
from __future__ import annotations

from . import tokens as T
from .enquadramento import para_tela
from . import projeto as _P

CSS = """
.disco { position:absolute; left:0; top:0; border-radius:50%; }
.borrao { position:absolute; left:0; top:0; border-radius:50%; backdrop-filter:blur(16px); -webkit-backdrop-filter:blur(16px);
  -webkit-mask-image:radial-gradient(ellipse at center, #000 52%, transparent 72%); mask-image:radial-gradient(ellipse at center, #000 52%, transparent 72%); }
"""

PLACAR_MIN = 0.45


def placar_ok(pts) -> bool:
    return bool(pts) and min(q[4] for q in pts) >= PLACAR_MIN


def _seguir(p, sel, pts, t0, d, source_in, tr, raio_px):
    tx, ty, sc = tr
    for ts, x, y, *_ in pts:
        tt = t0 + ts - source_in
        if tt < t0 - 1e-3 or tt > t0 + d + 1e-3:
            continue
        X, Y = para_tela(x, y, tx, ty, sc)
        p.anim(f'tl.set("{sel}",{{x:{X - raio_px:.1f},y:{Y - raio_px:.1f}}},{max(tt, t0):.3f});')


def _pedido(id, pedido):
    if not pedido:
        print(f"AVISO {id}: objeto rastreado (transmissor na mão) fica VISÍVEL por padrão; disco/desfoque só com "
              f"pedido=True quando {_P.pessoa('aprovador')} pedir (DECISOES.md)")
    return pedido


def disco_rastreado(p, id, t0, d, source_in, pts, tr, cinza: int = 40, fator: float = 0.76, folga: int = 14,
                    pedido: bool = T.COBRIR_TRANSMISSOR):
    """Disco na cor do tecido (cinza 0-255) sobre o transmissor. tr = (tx, ty, sc) do corte.
    Só desenha com `pedido=True` (pedido do aprovador); sem isso devolve None."""
    if not _pedido(id, pedido):
        return None
    if not placar_ok(pts):
        raise ValueError(f"{id}: rastreio com placar < {PLACAR_MIN}; resolva por enquadramento ou desfoque")
    p.estilo(CSS)
    rs = sorted(q[3] for q in pts)
    diam = round(2 * rs[len(rs) // 2] * fator * tr[2]) + folga
    c = cinza
    sel = p.el("", t0, d, base=4, id=id, cls="disco", tipo="marca",
               style=f"width:{diam}px;height:{diam}px;background:radial-gradient(circle at 40% 35%, rgb({c + 18},{c + 18},{c + 20}), rgb({c},{c},{c + 2}) 70%);")
    _seguir(p, sel, pts, t0, d, source_in, tr, diam / 2)
    return sel


def _blur(px):
    return f"backdrop-filter:blur({px}px);-webkit-backdrop-filter:blur({px}px);"


def desfoque_rastreado(p, id, t0, d, source_in, pts, tr, largura: int = 160, altura: int = 120,
                       blur: int = T.MARCA_BLUR_PX, desloc: tuple[float, float] = (0, 0), pedido: bool = T.COBRIR_TRANSMISSOR):
    """Desfoque elíptico sobre o vídeo, seguindo os pontos (ou um ponto fixo: pts com 1 item).
    Só desenha com `pedido=True` (pedido do aprovador registrado em DECISOES.md); sem isso avisa e devolve None.
    `desloc` (dx, dy em px da footage) leva o ponto rastreado ao centro do objeto (no transmissor, o corpo fica
    -45, -30 da etiqueta amarela). Meça largura/altura do objeto: o miolo opaco é só ~73% da meia-largura da elipse."""
    if not _pedido(id, pedido):
        return None
    p.estilo(CSS)
    sel = p.el("", t0, d, base=4, id=id, cls="borrao", tipo="marca", style=f"width:{largura}px;height:{altura}px;{_blur(blur)}")
    tx, ty, sc = tr
    dx, dy = desloc
    for ts, x, y, *_ in pts:
        tt = max(t0 + ts - source_in, t0)
        if tt > t0 + d + 1e-3:
            continue
        X, Y = para_tela(x + dx, y + dy, tx, ty, sc)
        p.anim(f'tl.set("{sel}",{{x:{X - largura / 2:.1f},y:{Y - altura / 2:.1f}}},{tt:.3f});')
    return sel


def desfoque_fixo(p, id, t0, d, cx, cy, largura, altura, blur: int = T.MARCA_BLUR_PX, fade: float = 0.12,
                  entra: bool = False, sai: bool = False):
    """Elipse fixa NA TELA (cx, cy em px de tela) para marca de fundo que não se move (geladeira com fotos no bf-b).
    `entra`/`sai`: fade curto na entrada/saída quando a marca aparece/some no meio do corte."""
    p.estilo(CSS)
    sel = p.el("", t0, d, base=4, id=id, cls="borrao", tipo="marca",
               style=f"width:{largura}px;height:{altura}px;transform:translate({cx - largura / 2:.1f}px,{cy - altura / 2:.1f}px);{_blur(blur)}")
    if entra:
        p.anim(f'tl.fromTo("{sel}",{{opacity:0}},{{opacity:1,duration:{fade},immediateRender:false}},{t0:.3f});')
    if sai:
        p.anim(f'tl.to("{sel}",{{opacity:0,duration:{fade}}},{t0 + d - fade:.3f});')
    return sel


def desfocar_elipse(img_in, img_out, cx, cy, rx, ry, raio: int = 18, suavidade: int = 25):
    """Still: desfoca uma elipse com borda suave (Pillow). Guarde o original como *-orig.jpg ao lado.
    uv run --no-project --with pillow python -I ..."""
    from PIL import Image, ImageDraw, ImageFilter
    im = Image.open(img_in).convert("RGB")
    borrada = im.filter(ImageFilter.GaussianBlur(raio))
    m = Image.new("L", im.size, 0)
    ImageDraw.Draw(m).ellipse([cx - rx, cy - ry, cx + rx, cy + ry], fill=255)
    m = m.filter(ImageFilter.GaussianBlur(suavidade))
    Image.composite(borrada, im, m).save(img_out, quality=92)
