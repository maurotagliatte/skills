"""CTA final sobre o último quadro desfocado. SEM tela de marca/logo no fim (padrão; `cta.tela_de_marca_no_fim`).

Frase ligada ao gancho (loop), linha de apoio, botão na cor de destaque pulsando e URL em destaque.
Use só o que está nas fontes de verdade do projeto (`pastas.fontes_de_verdade`): nada de preço, prazo ou brinde inventado.
O quadro de fundo sai de midia.quadro(footage, source_out - 0.05, "assets/img/final.jpg").

Lições (reel-gravacao-2611, bf-b, bf-c):
- O fundo nasce já desfocado e com opacidade 1; só o brilho desce (1 -> 0,55). Entrar com opacity 0 depois do
  último vídeo dava dip to black. O final.jpg não tem o desfoque rastreado da marca: nunca mostre o still nítido.
- Botão na cor de destaque (branco sobre gradiente claro dava 2,65-2,8:1 no `check`).
- `fim_fala`: o woosh_c começa ~0,34 s antes do ataque e mascarava a última palavra ("te render" virou "remover");
  com fim_fala, ele começa só depois da fala. Não ponha riser por baixo da última frase.
- `sub` e `botao` saem do ROTEIRO; o padrão (`cta` no projeto.json) só vale se for verdade na data de publicação:
  a função avisa quando o padrão é usado.
- O CTA segue a classificação do Reel (classificacao.json, skill classificacao): `classificacao.direcao(c)["cta"]`
  dá sub/botao/url/icone/carimbo. Vídeo de topo: sem botão, sem URL, sem oferta (a Pagina acusa ao salvar).
- `carimbo` (evento, ex.: Black Friday): componentes.carimbo_promo cai sobre o cartão depois que ele assenta, com
  sacudida do fundo e do cartão, flash e impacto + pop. O cartão desce para dar lugar ao carimbo.
"""
from __future__ import annotations

import html as _h

from . import componentes as _comp
from . import projeto as _P

CSS = """
#cta-bg { position:absolute; inset:0; overflow:hidden; }
#cta-bg img { position:absolute; left:0; top:0; width:1080px; height:1920px; object-fit:cover; transform-origin:0 0; filter:blur(14px) brightness(1); }
#cta { position:absolute; left:80px; right:80px; top:520px; padding:56px 56px 60px; border-radius:36px; background:var(--fundo); color:var(--texto);
  display:flex; flex-direction:column; gap:26px; box-shadow:0 30px 80px rgba(0,0,0,.35); }
#cta .h { font-family:"Titulo"; font-weight:600; font-size:76px; line-height:1.08; letter-spacing:-.025em; }
#cta .h em { font-style:italic; font-weight:500; color:var(--destaque); }
#cta .s { font:500 44px "Texto"; color:var(--apoio); }
#cta .btn { margin-top:14px; align-self:flex-start; padding:26px 40px; border-radius:60px; background:var(--destaque);
  color:#fff; font:800 46px "Texto"; box-shadow:0 10px 0 color-mix(in srgb, var(--destaque-sombra) 20%, transparent); }
#cta .url { font-family:"Titulo"; font-weight:600; font-size:64px; color:var(--destaque); }
#cta .ico { position:absolute; right:56px; top:-54px; width:118px; height:118px; border-radius:50%; background:var(--texto);
  display:flex; align-items:center; justify-content:center; box-shadow:0 14px 34px rgba(0,0,0,.3); }
#cta .ico path { stroke:var(--fundo); stroke-width:7; stroke-linejoin:round; fill:transparent; }
"""

ICONES = {  # ícone animado no canto do cartão (o preenchimento acende = "salvou")
    "salvar": '<svg width="58" height="70" viewBox="0 0 58 70"><path d="M6,6 H52 V64 L29,47 L6,64 Z"/></svg>',
}


_CTA = _P.atual()["cta"]
SUB_PADRAO = _CTA.get("sub")
BOTAO_PADRAO = _CTA.get("botao")
URL_PADRAO = _CTA.get("url")


CARIMBO_TOP, CARD_TOP_COM_CARIMBO = 330, 600


def cta(p, inicio: float, dur: float, frase_html: str, quadro_src: str = "assets/img/final.jpg",
        transform: str = "", sub: str | None = SUB_PADRAO, botao: str | None = BOTAO_PADRAO, url: str | None = URL_PADRAO,
        icone: str | None = None, fim_fala: float | None = None, carimbo: str | dict | None = None) -> None:
    """frase_html aceita <em> e <br> (ex.: 'Saber o que fazer<br>quando tudo <em>para</em>.').
    `transform` = o mesmo css_transform do último corte, para o fundo casar com o vídeo.
    `icone="salvar"`: marcador de salvar no canto do cartão, que se preenche (CTA de salvar, versão de estudo).
    `botao=None` tira o botão; `sub=None` e `url=None` tiram a linha (topo: sem URL). `fim_fala`: fim da última
    palavra (timeline); o woosh_c só começa depois dela. `carimbo`: texto do selo ("BLACK FRIDAY") ou dict de
    kwargs do componentes.carimbo_promo (selo_html, paleta, sobre...); cai em inicio + 0,55 s."""
    if (sub and sub == SUB_PADRAO) or (botao and botao == BOTAO_PADRAO):
        fv = ", ".join(_P.atual()["pastas"].get("fontes_de_verdade") or []) or "fontes de verdade do projeto"
        print(f"AVISO cta: sub/botão padrão; confirme no ROTEIRO e em {fv} se valem na data")
    p.estilo(CSS)
    p.el(f'<img src="{quadro_src}" style="{transform}">', inicio, dur, base=3, id="cta-bg", tipo="cta")
    ico = f'<div class="ico">{ICONES[icone]}</div>' if icone else ""
    btn = f'<div class="btn">{_h.escape(botao)}</div>' if botao else ""
    sb = f'<div class="s">{_h.escape(sub)}</div>' if sub else ""
    ur = f'<div class="url">{_h.escape(url)}</div>' if url else ""
    p.el(f'{ico}<div class="h">{frase_html}</div>{sb}{btn}{ur}', inicio, dur, base=4, id="cta", tipo="cta",
         style=f"top:{CARD_TOP_COM_CARIMBO}px" if carimbo else "")
    kc = None
    if carimbo:
        kc = dict(selo_html=carimbo) if isinstance(carimbo, str) else dict(carimbo)
        kc["selo_html"] = kc.pop("selo", None) or kc["selo_html"]
        kc.setdefault("top", CARIMBO_TOP)
    p.meta["cta"] = dict(frase=frase_html, sub=sub, botao=botao, url=url, carimbo=kc and kc["selo_html"])
    f = inicio
    p.anim(f'tl.fromTo("#cta-bg img",{{filter:"blur(14px) brightness(1)"}},{{filter:"blur(14px) brightness(0.55)",duration:.3}},{f:.3f});',
           f'tl.fromTo("#cta",{{opacity:0,y:80,scale:.92}},{{opacity:1,y:0,scale:1,duration:.45,ease:"back.out(1.5)"}},{f + 0.1:.3f});')
    tb = f + (1.05 if kc else 0.75)   # com carimbo, o botão vem depois do impacto
    if kc:
        _comp.carimbo_promo(p, "cta-carimbo", f + .55, inicio + dur, sacudir=["#cta-bg", "#cta"], **kc)
    if botao:
        p.anim(f'tl.fromTo("#cta .btn",{{scale:.8,opacity:0}},{{scale:1,opacity:1,duration:.3,ease:"back.out(2.5)"}},{tb:.3f});',
               f'tl.to("#cta .btn",{{scale:1.06,duration:.25,yoyo:true,repeat:{max(1, int((dur - (tb - f) - .65) / .25) // 2 * 2 - 1)},ease:"sine.inOut"}},{tb + .55:.3f});')
    if icone:
        p.anim(f'tl.fromTo("#cta .ico",{{opacity:0,scale:0,rotation:-20}},{{opacity:1,scale:1,rotation:0,duration:.35,ease:"back.out(2.5)"}},{f + 0.45:.3f});',
               f'tl.to("#cta .ico path",{{fill:"{T.DESTAQUE}",stroke:"{T.DESTAQUE}",duration:.2}},{f + 1.1:.3f});',
               f'tl.to("#cta .ico",{{scale:1.15,duration:.14,yoyo:true,repeat:1}},{f + 1.1:.3f});')
        p.evento(f + 1.1, "item", "cta-icone")
    p.som(f, "woosh_c", .55)
    if fim_fala is not None:
        p.sons[-1]["min_inicio"] = round(fim_fala + .03, 3)   # a Pagina aplica depois de resolver o sync
        p.evento(fim_fala + .03 + float(p.sync.get("woosh_c", {}).get("sync", 0.0)), "item", "cta-cartao-assenta")
    if botao:
        p.som(tb, "pop_a", .5)
        p.evento(tb, "item", "cta-botao")
