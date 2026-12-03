"""Configuração do projeto (marca, paleta, fontes, CTA, classificação, som, elementos, pessoas).

Tudo que é de um cliente fica FORA do plugin, numa pasta `.estudio-video/` na raiz do repositório do projeto:

    .estudio-video/
      projeto.json        # este arquivo é lido aqui (só os campos que mudam; o resto vem do PADRAO abaixo)
      regras.md           # marca, voz, legenda, ética e decisões do cliente, em texto (os agentes leem)
      ERROS.md            # lições do cliente (as lições gerais vão para o ERROS.md do plugin)
      fontes/             # .ttf das famílias de `fontes`
      elementos/          # central de elementos (elementos.json, SVGs, series/)

Como a pasta é achada (a primeira que existir):
1. variável de ambiente ESTUDIO_VIDEO (pasta `.estudio-video` ou o próprio projeto.json);
2. `.estudio-video/projeto.json` subindo a partir da pasta atual (rode os scripts da raiz do projeto);
3. nenhuma: usa só o PADRAO (paleta neutra, sem CTA de venda) e avisa uma vez.

Os caminhos relativos do projeto.json (fontes.pasta, elementos.pasta, som.biblioteca, pastas.*) são relativos à
pasta `.estudio-video/`. Um `~` no início vira a pasta do usuário. Só stdlib.
"""
from __future__ import annotations

import copy
import json
import os
import sys
from pathlib import Path

NOME_PASTA = ".estudio-video"
NOME_ARQ = "projeto.json"

PADRAO: dict = {
    "projeto": {"nome": "Projeto", "descricao": "", "publico": "", "idioma": "pt-BR"},
    "pessoas": {
        "aprovador": "o responsável pelo projeto",   # escolhe o gancho e aprova o vídeo
        "revisor": None,                             # revisão de conteúdo (ex.: clínica, jurídica); None = sem etapa
        "apresentador": None,                        # quem aparece/grava
    },
    "pastas": {
        "videos": "../videos",                       # videos/reel-<slug>/, videos/kpis/
        "fontes_de_verdade": [],                     # arquivos com oferta/preço/datas que o CTA pode citar
    },
    "formato": {"fps": 30, "largura": 1080, "altura": 1920, "duracao_max_s": 45.0, "lufs": -14.0, "true_peak": -1.0},
    "cores": {
        "fundo": "#faf8f5", "texto": "#222222", "destaque": "#c62f3b", "realce": "#f6d6d2", "acento": "#ef7a6e",
        "branco": "#ffffff", "ok": "#3f8f6b", "cartao": "rgba(34,34,34,.84)", "apoio": "#66605c",
        "promo": "#ffd23f",
        # derivadas (tons que os componentes usam além da paleta principal)
        "destaque_claro": "#ff6b74", "destaque_suave": "#ff8a8f", "destaque_sombra": "#8a1a26",
        "linha": "#e9e1dc", "apoio_claro": "#d9cfca", "texto_suave": "#4a4245", "bolha": "#f1ece6",
        "costura": "#ede3dc",
    },
    "fontes": {
        "pasta": "fontes",
        # `familia` = nome real (o Figma exporta o SVG com ele); a página registra o papel como "Titulo"/"Texto"
        "titulo": {"familia": "Literata", "arquivos": [
            {"arquivo": "Literata.ttf", "peso": "200 900", "estilo": "normal"},
            {"arquivo": "Literata-Italic.ttf", "peso": "200 900", "estilo": "italic"}]},
        "texto": {"familia": "Plus Jakarta Sans", "arquivos": [
            {"arquivo": "PlusJakartaSans.ttf", "peso": "200 800", "estilo": "normal"}]},
    },
    "legenda": {"normal_px": 64, "linha_pequena_px": 56, "grande_max_px": 150, "margem_x": 130, "entrada_s": 0.22,
                "max_palavras": 3, "topo_min": 1240, "topo_max": 1360},
    "enquadramento": {"rosto_y_alvo": 900, "punch": [1.4, 1.52], "punch_max": 1.7, "rosto_alvo_px": 650,
                      "rosto_max_px": 750, "punch_rosto": 1.1, "escala_rosto": [1.0, 1.5]},
    "safe": {"topo": 250, "base": 1500, "direita": 950, "componentes_y": [170, 640]},
    "marcas": {"cobrir_objeto_na_mao": False, "blur_px": 24},
    "ritmo": {"max_sem_mudanca_s": 3.0, "regancho_intervalo_s": [10.0, 15.0], "sfx_por_min_max": 25},
    "cta": {
        # padrão do cartão final no fundo do funil; null = sem a linha. Só o que é verdade na data de publicação.
        "sub": None, "botao": None, "url": None,
        "tela_de_marca_no_fim": False,
    },
    "classificacao": {
        # sobrescreve por objetivo: {"frases": [...], "botao": ..., "url": ..., "icone": ...}
        "cta": {},
        "funil": {},          # sobrescreve textos de formato/cta por etapa do funil
        "tipo": {},           # sobrescreve formato/elementos/som por tipo
        "conceitos": {},      # eventos sazonais: {"black-friday": {"nome", "linguagem", "carimbo", "componentes", "sons"}}
        "venda_regex": r"turma|vagas?\b|candidat|inscri[çc]|inscrev|matr[ií]cul|mentoria|curso|link na bio|pre[çc]o|compre",
        "converter_regex": r"candidat|turma|vaga|inscrev|link|compr",
        "kpi_converter": ["conversoes_por_mil", "conversões (e cliques no link) por mil de alcance"],
    },
    "som": {
        "biblioteca": None,   # pasta raiz da biblioteca de SFX/músicas (None = sem biblioteca: use SFX gerados/baixados)
        "sfx": "Audio/SFX", "musicas": "Audio/Musicas",
        # nome -> [subpasta de sfx, modo de sync ("ataque"|"pico"), volume inicial]
        "mapa": {
            "pop_a": ["Interface/Pop Up", "ataque", .45], "pop_b": ["Interface/Pop Up", "ataque", .45],
            "woosh_a": ["Wooshes", "ataque", .5], "woosh_b": ["Wooshes", "ataque", .5], "woosh_c": ["Wooshes", "ataque", .55],
            "slide": ["Slides", "ataque", .45],
            "beep_a": ["Objetos/Sinais Sonoros", "ataque", .35], "beep_b": ["Objetos/Sinais Sonoros", "ataque", .45],
            "drop": ["Sci-Fi & Cyberpunk/Drops", "ataque", .5], "riser": ["Risers", "pico", .4],
            "notif": ["Interface/Notificação", "ataque", .3], "ok": ["Interface/Confirmação", "ataque", .45],
            "erro": ["Interface/Negação", "ataque", .6], "digit": ["Objetos/Teclado", "ataque", .3],
        },
    },
    "elementos": {"pasta": "elementos", "figma": {"arquivo": None, "pagina": None}},
    "figma": {"pranchas": None},   # arquivo do Figma onde vão as pranchas de gancho/storyboard
    "editor": {"motor": "hyperframes", "cli": None, "abrir_no": "app HyperFrames Studio (Mac) ou MP4 + contact sheet"},
}


def _mesclar(base: dict, extra: dict) -> dict:
    out = copy.deepcopy(base)
    for k, v in (extra or {}).items():
        if k.startswith("_"):
            continue
        if isinstance(v, dict) and isinstance(out.get(k), dict) and k not in ("mapa",):
            out[k] = _mesclar(out[k], v)
        else:
            out[k] = copy.deepcopy(v)
    return out


def achar(inicio: str | Path | None = None) -> Path | None:
    """Caminho do projeto.json do projeto (ou None)."""
    env = os.environ.get("ESTUDIO_VIDEO")
    if env:
        p = Path(env).expanduser()
        p = p / NOME_ARQ if p.is_dir() else p
        if not p.exists():
            raise FileNotFoundError(f"ESTUDIO_VIDEO={env}: {p} não existe")
        return p.resolve()
    d = Path(inicio or os.getcwd()).resolve()
    for pasta in (d, *d.parents):
        p = pasta / NOME_PASTA / NOME_ARQ
        if p.exists():
            return p
    return None


_CACHE: dict = {}


def carregar(inicio: str | Path | None = None) -> dict:
    """Configuração completa (PADRAO + projeto.json). `cfg["_pasta"]` = pasta .estudio-video (ou None)."""
    arq = achar(inicio)
    chave = str(arq)
    if chave in _CACHE:
        return _CACHE[chave]
    if arq is None:
        print(f"AVISO estudio_ds: nenhum {NOME_PASTA}/{NOME_ARQ} achado a partir de {Path(inicio or os.getcwd())} "
              f"nem em ESTUDIO_VIDEO; usando o padrão neutro", file=sys.stderr)
        cfg = copy.deepcopy(PADRAO)
        cfg["_pasta"] = None
    else:
        cfg = _mesclar(PADRAO, json.loads(arq.read_text(encoding="utf-8")))
        cfg["_pasta"] = str(arq.parent)
    _CACHE[chave] = cfg
    return cfg


def caminho(rel: str | None, cfg: dict | None = None) -> Path | None:
    """Resolve um caminho do projeto.json (relativo à pasta .estudio-video, ~ = home)."""
    if not rel:
        return None
    p = Path(str(rel)).expanduser()
    if p.is_absolute():
        return p
    cfg = cfg or atual()
    base = Path(cfg["_pasta"]) if cfg.get("_pasta") else Path(os.getcwd())
    return (base / p).resolve()


def atual() -> dict:
    """A configuração do projeto em uso (achada a partir da pasta atual). Lida uma vez por processo."""
    return carregar()


def pessoa(papel: str) -> str:
    """Nome de quem faz o papel (aprovador, revisor, apresentador) para mensagens e avisos."""
    v = atual()["pessoas"].get(papel)
    if isinstance(v, dict):
        return v.get("nome") or papel
    return v or papel
