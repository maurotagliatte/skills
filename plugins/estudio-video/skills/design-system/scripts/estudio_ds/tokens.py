"""Tokens do design system de vídeo. Os valores vêm do projeto (.estudio-video/projeto.json, ver projeto.py);
aqui ficam só os nomes por PAPEL (fundo, texto, destaque...), para o código não saber de que cliente é.

Mudou um token do cliente? Mude no projeto.json dele e registre o porquê no ERROS.md do projeto.
Mudou uma regra que vale para todo projeto? Mude o PADRAO em projeto.py e o references/tokens.md do plugin.
"""
from . import projeto as _P

CFG = _P.atual()
_F, _C, _L, _E, _S, _R = (CFG[k] for k in ("formato", "cores", "legenda", "enquadramento", "safe", "ritmo"))

FPS = int(_F["fps"])
W, H = int(_F["largura"]), int(_F["altura"])

# paleta por papel
FUNDO = _C["fundo"]            # papel/fundo claro dos cartões
TEXTO = _C["texto"]            # texto escuro, fundo dos cartões escuros
DESTAQUE = _C["destaque"]      # só 1-2 palavras-tese por vídeo, botão do CTA, elemento "quente"; nunca puro sobre o vídeo
REALCE = _C["realce"]          # marca-texto, rótulo, pílula
ACENTO = _C["acento"]          # acento em fundo escuro, traço de gráfico, botão
BRANCO = _C["branco"]
OK = _C["ok"]                  # check dos componentes
CARTAO = _C["cartao"]          # cartão translúcido sobre o vídeo
APOIO = _C["apoio"]            # texto de apoio (linha secundária)
PROMO = _C["promo"]            # só no carimbo_promo(paleta="promo"), quando o fundo é quente
DESTAQUE_CLARO = _C["destaque_claro"]
DESTAQUE_SUAVE = _C["destaque_suave"]
DESTAQUE_SOMBRA = _C["destaque_sombra"]
LINHA = _C["linha"]
APOIO_CLARO = _C["apoio_claro"]
TEXTO_SUAVE = _C["texto_suave"]
BOLHA = _C["bolha"]
COSTURA = _C["costura"]

# fontes por papel: o CSS usa "Titulo" (serifada/display) e "Texto" (sem serifa)
SERIF = "Titulo"
SANS = "Texto"
FONTE_TITULO = CFG["fontes"]["titulo"]["familia"]   # nome real (SVG exportado do Figma)
FONTE_TEXTO = CFG["fontes"]["texto"]["familia"]

# legenda em 2 níveis (sem caixa, palavra-chave grande)
LEG_NORMAL_PX = _L["normal_px"]
LEG_LINHA_PEQUENA_PX = _L["linha_pequena_px"]
LEG_GRANDE_MAX_PX = _L["grande_max_px"]
LEG_MARGEM_X = _L["margem_x"]
LEG_LARGURA = W - 2 * LEG_MARGEM_X
LEG_ENTRADA_S = _L["entrada_s"]
LEG_MAX_PALAVRAS = _L["max_palavras"]
LEG_TOPO_MIN, LEG_TOPO_MAX = _L["topo_min"], _L["topo_max"]  # topo da legenda: abaixo do queixo, acima da UI

# enquadramento
ROSTO_Y_ALVO = _E["rosto_y_alvo"]
PUNCH = tuple(_E["punch"])          # alternado a cada jump cut
PUNCH_MAX = _E["punch_max"]         # acima disso footage de baixa resolução fica mole
ROSTO_ALVO_PX = _E["rosto_alvo_px"]
ROSTO_MAX_PX = _E["rosto_max_px"]
PUNCH_ROSTO = _E["punch_rosto"]
ESCALA_ROSTO = tuple(_E["escala_rosto"])

# safe zones (Reels/TikTok): texto essencial fora destas faixas
SAFE_TOPO = _S["topo"]
SAFE_BASE = _S["base"]
SAFE_DIREITA = _S["direita"]
COMPONENTES_Y = tuple(_S["componentes_y"])

# marcas de terceiros
COBRIR_TRANSMISSOR = bool(CFG["marcas"]["cobrir_objeto_na_mao"])
MARCA_BLUR_PX = CFG["marcas"]["blur_px"]

# ritmo e som
MAX_SEM_MUDANCA_S = _R["max_sem_mudanca_s"]
REGANCHO_INTERVALO_S = tuple(_R["regancho_intervalo_s"])
SFX_POR_MIN_MAX = _R["sfx_por_min_max"]
DURACAO_MAX_S = float(_F["duracao_max_s"])
LUFS_ALVO = float(_F["lufs"])
TRUE_PEAK = float(_F["true_peak"])

CSS_VARS = (":root { " + " ".join(f"--{k.replace('_', '-')}:{v};" for k, v in _C.items()) + " }")


def font_face(caminho_fontes: str = "assets/fonts") -> str:
    """@font-face das famílias do projeto, com o nome do papel ("Titulo"/"Texto") e com o nome real (SVG do Figma)."""
    out = []
    for papel, alias in (("titulo", SERIF), ("texto", SANS)):
        f = CFG["fontes"][papel]
        for a in f.get("arquivos", []):
            for nome in dict.fromkeys((alias, f["familia"])):
                out.append(f'@font-face {{ font-family:"{nome}"; src:url("{caminho_fontes}/{a["arquivo"]}"); '
                           f'font-weight:{a.get("peso", "400")}; font-style:{a.get("estilo", "normal")}; }}')
    return "\n".join(out) + "\n"
