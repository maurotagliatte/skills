"""Enquadramento por rosto: transform por corte para pôr o centro do rosto em y≈900, com punch alternado no jump cut.

Coordenadas do rosto em px da footage normalizada (1080x1920), como em material/rostos.json:
{"<id do corte ou bruto>": {"cx", "cy", "w", "h"}}. O transform usa transform-origin 0 0.
"""
from __future__ import annotations

from . import tokens as T


def transform(rosto: dict | None, escala: float, alvo_y: int = T.ROSTO_Y_ALVO) -> tuple[float, float, float]:
    """(tx, ty, escala) que centraliza o rosto em x=540, y=alvo_y sem mostrar borda preta."""
    if not rosto:
        rosto = dict(cx=T.W / 2, cy=T.H * 0.45, w=0, h=0)
    sc = escala
    tx = min(0.0, max(T.W - T.W * sc, T.W / 2 - rosto["cx"] * sc))
    ty = min(0.0, max(T.H - T.H * sc, alvo_y - rosto["cy"] * sc))
    return round(tx, 1), round(ty, 1), sc


def css_transform(tx: float, ty: float, sc: float) -> str:
    return f"transform-origin:0 0; transform:translate({tx:.1f}px,{ty:.1f}px) scale({sc});"


def escala_por_rosto(rosto: dict, punch: int = 0, alvo_px: int = T.ROSTO_ALVO_PX, fator_punch: float = T.PUNCH_ROSTO,
                     faixa: tuple[float, float] = T.ESCALA_ROSTO) -> float:
    """Escala que deixa o rosto com ~`alvo_px` de altura na tela (dentro de `faixa`), vezes `fator_punch` no punch.
    Para original de iPhone (selfie fechada, rosto 490-745 px): o punch fixo 1,4/1,52 deixaria o rosto com 700-1130 px
    e a faixa de componentes cobriria a testa (reel-gravacao-2611, bf-b, bf-c)."""
    base = min(faixa[1], max(faixa[0], alvo_px / rosto["h"]))
    return round(base * (fator_punch if punch else 1.0), 3)


def escala_do_corte(n: int, punch: int | None = None, extra: dict | None = None, corte_id: str = "",
                    rosto: dict | None = None, alvo_rosto_px: int | None = None) -> float:
    """Punch alternado 1,4/1,52 (footage pequena, WhatsApp 576x1024). `extra` força uma escala por corte (ex.: zoom
    que tira marca da borda). Com `rosto`: se o punch fixo deixaria o rosto maior que ROSTO_MAX_PX (original de
    iPhone), ou se `alvo_rosto_px` for dado, usa escala_por_rosto (rosto em ~650 px, punch x1,1)."""
    if extra and corte_id in extra:
        return extra[corte_id]
    p = n % 2 if punch is None else punch
    fixo = T.PUNCH[1] if p else T.PUNCH[0]
    if rosto and rosto.get("h"):
        if alvo_rosto_px:
            return escala_por_rosto(rosto, p, alvo_rosto_px)
        if rosto["h"] * T.PUNCH[0] > T.ROSTO_MAX_PX:
            return escala_por_rosto(rosto, p)
    return fixo


def para_tela(x: float, y: float, tx: float, ty: float, sc: float) -> tuple[float, float]:
    """Ponto da footage (1080x1920) -> ponto na tela."""
    return tx + x * sc, ty + y * sc


def topo_legenda(rosto: dict | None, tx_ty_sc: tuple[float, float, float], margem: int = 70) -> int:
    """Topo da legenda logo abaixo do queixo (no peito), dentro de [LEG_TOPO_MIN, LEG_TOPO_MAX].
    Se o rosto descer demais, a legenda fica no máximo e o QA deve conferir sobreposição no snapshot."""
    if not rosto or not rosto.get("h"):
        return 1290
    tx, ty, sc = tx_ty_sc
    queixo = ty + (rosto["cy"] + rosto["h"] / 2) * sc
    return int(min(T.LEG_TOPO_MAX, max(T.LEG_TOPO_MIN, queixo + margem)))


def legenda_sobre_rosto(rosto: dict | None, tx_ty_sc, topo: int) -> bool:
    """True se a caixa do rosto (na tela) invade a faixa da legenda: bloqueio de QA."""
    if not rosto or not rosto.get("h"):
        return False
    tx, ty, sc = tx_ty_sc
    boca = ty + (rosto["cy"] + rosto["h"] * 0.3) * sc
    return boca > topo


def zoom_minimo_para_tirar(ponto_y: float, rosto: dict, alvo_y: int = T.ROSTO_Y_ALVO, folga: int = 30,
                           maximo: float = T.PUNCH_MAX) -> float | None:
    """Menor escala que empurra um ponto abaixo do rosto (ex.: transmissor do microfone) para fora da base da tela.
    None se nem `maximo` resolve: use disco rastreado ou desfoque."""
    if ponto_y <= rosto["cy"]:
        return None
    s = (T.H + folga - alvo_y) / (ponto_y - rosto["cy"])
    s = max(s, T.PUNCH[0])
    return round(s, 3) if s <= maximo else None
