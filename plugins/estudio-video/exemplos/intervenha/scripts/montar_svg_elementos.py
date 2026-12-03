"""Monta os SVGs finais dos elementos a partir dos exports do Figma (raw/) e grava em assets/elementos/."""
import math, re, sys
from pathlib import Path

S = Path(__file__).parent
RAW = S / "raw"
DEST = Path(__file__).resolve().parents[1] / "elementos"   # .estudio-video/elementos (era a pasta do plugin no Mac)

# ---------- carimbo-bf (export Figma, textura regenerada com o mesmo gerador do script do Figma) ----------
def textura():
    seed = 7
    def rnd():
        nonlocal seed
        seed = (seed * 9301 + 49297) % 233280
        return seed / 233280
    out = []
    for i in range(46):
        a = rnd() * math.pi * 2; r = 40 + rnd() * 112; s = 2 + rnd() * 5
        h = s * (0.6 + rnd() * 0.6); rnd()  # 5º sorteio = opacidade (no Figma ficou fixa em 0,75)
        cx = 150 + math.cos(a) * r; cy = 150 + math.sin(a) * r - s / 2 + h / 2
        if math.hypot(cx - 150, cy - 150) > 138:
            continue  # fora do disco (removidas no Figma também)
        out.append(f'<ellipse id="falha_{i+1}" cx="{cx:.3f}" cy="{cy:.3f}" rx="{s/2:.3f}" ry="{h/2:.3f}" fill="#FDFAF6"/>')
    return "\n".join(out)

CARIMBO_CORPO = f'''<circle id="aro" cx="150" cy="150" r="145.5" fill="#FDFAF6" stroke-width="9" stroke="#D0303F"/>
<circle id="aro-interno" cx="150" cy="150" r="123.5" stroke-width="3" stroke-linecap="round" stroke="#D0303F" stroke-dasharray="2 7"/>
<g id="texto">
<text id="linha-1" fill="#D0303F" style="white-space: pre" xml:space="preserve" font-family="Plus Jakarta Sans" font-size="22" font-weight="800" letter-spacing="0.24em"><tspan x="93.1545" y="112.476">EDI&#xc7;&#xc3;O</tspan></text>
<text id="linha-2" fill="#D0303F" style="white-space: pre" xml:space="preserve" font-family="Plus Jakarta Sans" font-size="30" font-weight="800" letter-spacing="0.04em"><tspan x="49.5756" y="152.74">INTERVENHA</tspan></text>
<rect id="fio" x="75" y="163.5" width="150" height="3" fill="#D0303F"/>
<text id="linha-3" fill="#D0303F" style="white-space: pre" xml:space="preserve" font-family="Literata" font-size="27" font-style="italic" font-weight="600" letter-spacing="-0.01em"><tspan x="47.555" y="202.232">vers&#xe3;o medicina</tspan></text>
</g>
<g id="textura" opacity="0.75">
{textura()}
</g>'''
# (o x de linha-2 vem do export com 33 px; com 30 px o Figma recentrou: recalculado abaixo pelo PNG? não — usa text-anchor)

def carimbo_svg():
    corpo = CARIMBO_CORPO
    # o export é anterior ao ajuste da fonte (33 -> 30 px): centraliza as 3 linhas por text-anchor para não depender do x
    corpo = re.sub(r'(<text id="linha-\d"[^>]*?)>(<tspan) x="[\d.]+"', r'\1 text-anchor="middle">\2 x="150"', corpo)
    return ('<svg width="300" height="300" viewBox="0 0 300 300" fill="none" xmlns="http://www.w3.org/2000/svg">\n'
            f'<g id="carimbo-bf" data-figma-node="146:12">\n{corpo}\n</g>\n</svg>\n')

# ---------- etiqueta-bf ----------
def etiqueta_svg():
    logo = (S / "dl" / "logo.svg").read_text()
    logo = re.sub(r"^<svg[^>]*>", "", logo.strip()).rsplit("</svg>", 1)[0]
    logo = logo.replace('id="tmp-export-logo"', 'id="logo-intervenha"')
    carimbo = carimbo_svg()
    carimbo = re.sub(r"^<svg[^>]*>\s*", "", carimbo).rsplit("</svg>", 1)[0]
    carimbo = carimbo.replace('id="carimbo-bf" data-figma-node="146:12"', 'id="carimbo" data-elemento="carimbo-bf"')
    # ids do carimbo embutido não podem colidir com os da etiqueta
    carimbo = re.sub(r'id="(aro|aro-interno|texto|fio|textura|falha_\d+)"', r'id="carimbo-\1"', carimbo)
    carimbo = carimbo.replace('id="linha-1"', 'id="carimbo-linha-1"').replace('id="linha-2"', 'id="carimbo-linha-2"').replace('id="linha-3"', 'id="carimbo-linha-3"')
    return f'''<svg width="643" height="985" viewBox="0 0 643 985" fill="none" xmlns="http://www.w3.org/2000/svg">
<g id="etiqueta-bf" data-figma-node="146:67">
<g id="corpo-etiqueta" filter="url(#etq_sombra)">
<path d="M390.903 112.5C398.329 112.501 405.451 115.451 410.702 120.702L534.299 244.299C539.55 249.55 542.5 256.672 542.5 264.098V844.5C542.5 859.964 529.964 872.5 514.5 872.5H90.5005C75.0365 872.5 62.5005 859.964 62.5005 844.5V264.098C62.5006 256.672 65.4507 249.55 70.7017 244.299L194.299 120.702C199.55 115.451 206.672 112.501 214.098 112.5H390.903ZM302.5 160.5C290.35 160.5 280.5 170.35 280.5 182.5C280.5 194.651 290.35 204.5 302.5 204.5C314.651 204.5 324.5 194.651 324.5 182.5C324.5 170.35 314.651 160.5 302.5 160.5Z" fill="#D0303F"/>
</g>
<circle id="ilhos" cx="302.5" cy="182.5" r="31.5" stroke-width="5" stroke="#EDE3DC"/>
<path id="costura" d="M97.5005 274.506V821.5C97.5005 830.337 104.664 837.5 113.5 837.5H491.5C500.337 837.5 507.5 830.337 507.5 821.501V274.128C507.5 269.884 505.815 265.815 502.814 262.814L392.187 152.187C389.186 149.186 385.117 147.5 380.873 147.5H233.756C229.734 147.5 225.859 149.015 222.904 151.744L102.648 262.749C99.3667 265.778 97.5005 270.04 97.5005 274.506Z" stroke-width="3" stroke="#FDFAF6" stroke-opacity="0.35" stroke-dasharray="12 10"/>
<g id="conteudo">
<text id="titulo-1" fill="#FDFAF6" style="white-space: pre" xml:space="preserve" font-family="Plus Jakarta Sans" font-size="104" font-weight="800" letter-spacing="0.02em"><tspan x="121.622" y="426.932">BLACK</tspan></text>
<text id="titulo-2" fill="#FBD0CB" style="white-space: pre" xml:space="preserve" font-family="Plus Jakarta Sans" font-size="104" font-weight="800" letter-spacing="0.02em"><tspan x="110.933" y="530.932">FRIDAY</tspan></text>
<rect id="fio" x="152.5" y="558.5" width="300" height="3" fill="#FDFAF6" fill-opacity="0.5"/>
<svg x="152.5" y="579.5" width="300" height="72.545" viewBox="0 0 300 73">{logo}</svg>
<text id="ano" fill="#FDFAF6" style="white-space: pre" xml:space="preserve" font-family="Plus Jakarta Sans" font-size="30" font-weight="bold" letter-spacing="0.3em"><tspan x="251.457" y="703.74">2026</tspan></text>
</g>
<path id="barbante" d="M582.5 2.50049C512.5 6.50049 452.5 2.50049 402.5 22.5005C312.5 62.5005 282.5 122.5 282.5 182.5C278.5 112.5 232.5 52.5005 152.5 24.5005C102.5 8.50049 52.5005 12.5005 2.50049 2.50049" stroke-width="5" stroke-linecap="round" stroke="#EDE3DC"/>
<g transform="matrix(0.9781476 0.2079117 -0.2079117 0.9781476 332.5 652.5)">
{carimbo}
</g>
</g>
<defs>
<filter id="etq_sombra" x="12.5005" y="80.5005" width="580" height="860" filterUnits="userSpaceOnUse" color-interpolation-filters="sRGB">
<feFlood flood-opacity="0" result="BackgroundImageFix"/>
<feColorMatrix in="SourceAlpha" type="matrix" values="0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 127 0" result="hardAlpha"/>
<feOffset dy="18"/>
<feGaussianBlur stdDeviation="25"/>
<feColorMatrix type="matrix" values="0 0 0 0 0.12 0 0 0 0 0.09 0 0 0 0 0.08 0 0 0 0.35 0"/>
<feBlend mode="normal" in2="BackgroundImageFix" result="effect1_dropShadow"/>
<feBlend mode="normal" in="SourceGraphic" in2="effect1_dropShadow" result="shape"/>
</filter>
</defs>
</svg>
'''

# ---------- exports diretos (raw/) com pós-processamento ----------
RAWS = {  # id: (arquivo raw, pasta, nó Figma)
    "banner-papel": ("banner-papel-2-linhas.svg", "base", "145:18"),
    "banner-papel-curto": ("banner-papel-1-linha.svg", "base", "145:14"),
    "postit-estudo": ("bloco-estudo-postit.svg", "base", "145:24"),
    "postit-pauta": ("bloco-estudo-folha-pautada.svg", "base", "145:45"),
    "avatar-plantonista": ("avatar-plantonista.svg", "base", "145:74"),
    "avatar-dia-seguinte": ("avatar-dia-seguinte.svg", "base", "145:88"),
    "rota-plantao": ("rota-plantao.svg", "base", "146:148"),
    "regancho-bf": ("regancho-bf.svg", "serie-black-friday-2026", "146:185"),
}
REN = {'"campo-linha"': '"linha"', '"campo-destaque"': '"destaque"', '"campo-titulo"': '"titulo"'}

def pos(svg, eid, node):
    svg = svg.replace('<g id="ROOT"', f'<g id="{eid}" data-figma-node="{node}"', 1)
    for a, b in REN.items():
        svg = svg.replace(a, b)
    svg = re.sub(r'id="campo-item-(\d)"', r'id="item-\1"', svg)
    svg = svg.replace('<g id="destaque" clip-path', '<g id="grupo-destaque" clip-path')
    # opacidades que o export perdeu (pintura ligada a variável)
    svg = re.sub(r'(<rect id="fita"[^>]*?)(/>)', r'\1 fill-opacity="0.72"\2', svg)
    svg = re.sub(r'(<rect id="margem"[^>]*?)(/>)', r'\1 fill-opacity="0.8"\2', svg)
    svg = re.sub(r'(<path id="lapela(?:_2)?"[^>]*?)(/>)', r'\1 stroke-opacity="0.5"\2', svg)
    svg = re.sub(r'(<path id="olheira(?:_2)?"[^>]*?)(/>)', r'\1 stroke-opacity="0.6"\2', svg)
    if eid == "rota-plantao":
        svg = svg.replace('width="900" height="470" viewBox="0 0 900 470"', 'width="900" height="390" viewBox="0 0 900 390"')
        svg = svg.replace('stroke="#D0303F"/>\n<g id="pessoa-esquerda"', 'stroke="#D0303F" stroke-dasharray="22 16"/>\n<g id="pessoa-esquerda"', 1)
    # clip das linhas de item do post-it/pauta cortava nada útil; mantém. text editável já é <text id=...>
    return svg

def main():
    for eid, (arq, pasta, node) in RAWS.items():
        svg = pos((RAW / arq).read_text(), eid, node)
        out = DEST / pasta / f"{eid}.svg"; out.parent.mkdir(parents=True, exist_ok=True); out.write_text(svg)
        print("ok", out.relative_to(DEST))
    d = DEST / "serie-black-friday-2026"; d.mkdir(parents=True, exist_ok=True)
    (d / "carimbo-bf.svg").write_text(carimbo_svg()); print("ok serie-black-friday-2026/carimbo-bf.svg")
    (d / "etiqueta-bf.svg").write_text(etiqueta_svg()); print("ok serie-black-friday-2026/etiqueta-bf.svg")

main()
