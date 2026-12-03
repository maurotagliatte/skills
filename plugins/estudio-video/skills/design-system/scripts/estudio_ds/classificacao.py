"""Classificação do vídeo (funil · tipo · objetivo) e a direção que ela dá: CTA, formato, elementos, som e KPI.

Campo opcional `serie` (slug de assets/elementos/series/<serie>.json): o Reel pertence a uma série e o editor
puxa dela os elementos fixos, o re-gancho e o fecho (estudio_ds.elementos, references/central-de-elementos.md).

O agente entende o objetivo do material e classifica com palavras-chave curtas; a classificação dirige CTA,
formato e elementos de edição. Textos, CTA por objetivo, conceitos de evento e palavras de venda podem ser
sobrescritos no bloco `classificacao` do projeto.json. Matriz legível: skills/classificacao/references/matriz.md
(espelho deste arquivo: mudou aqui, mude lá).

    from estudio_ds import classificacao as K
    c = K.carregar(RAIZ)                 # lê videos/reel-<slug>/classificacao.json (valida e completa)
    D = K.direcao(c)                     # D["cta"] são kwargs do cta.cta (sub, botao, url, icone, carimbo)
    cta.cta(p, FIM, CTA_DUR, frase, **D["cta"], fim_fala=...)

A Pagina, ao salvar, confere o CTA contra a classificação (venda em vídeo de topo = erro) e grava os dois no
build/timeline.json; o qa_auto repete a conferência. Só stdlib.
"""
from __future__ import annotations

import json
import re
from pathlib import Path

FUNIS = ("topo", "meio", "fundo")
TIPOS = ("identificacao", "humor", "estudo", "polemico", "evento")
OBJETIVOS = ("compartilhar", "comentar", "salvar", "curtir", "seguir", "converter")

# objetivo -> KPI principal (campo de videos/kpis/videos.csv, por mil de alcance; espelho em estrategia-kpi/scripts/kpis.py)
KPI = {
    "compartilhar": ("compart_por_mil", "compartilhamentos por mil de alcance"),
    "comentar": ("coment_chave_por_mil", "comentários com a palavra-chave por mil de alcance"),
    "salvar": ("salvos_por_mil", "salvamentos por mil de alcance"),
    "curtir": ("curtidas_por_mil", "curtidas por mil de alcance"),
    "seguir": ("seguidores_por_mil", "seguidores ganhos por mil de alcance"),
    "converter": ("conversoes_por_mil", "conversões (e cliques no link) por mil de alcance"),
}

# objetivos que cada etapa do funil aceita; fora disso, validar() acusa
FUNIL_OBJETIVOS = {
    "topo": ("compartilhar", "comentar", "curtir", "seguir"),
    "meio": ("salvar", "comentar", "seguir", "compartilhar"),
    "fundo": ("converter", "comentar"),
}

from . import projeto as _P

_K = _P.atual()["classificacao"]
_CTA_PROJ = _P.atual()["cta"]
KPI["converter"] = tuple(_K.get("kpi_converter") or KPI["converter"])


def _mescla(base: dict, extra: dict) -> dict:
    out = {k: dict(v) for k, v in base.items()}
    for k, v in (extra or {}).items():
        out[k] = dict(out.get(k, {}), **v)
    return out


# CTA por objetivo: a primeira frase é o padrão (sub do cartão); as outras são variações. Botão e URL só no fundo.
# O projeto sobrescreve por objetivo em classificacao.cta; o "converter" herda sub/botão/url do bloco `cta`.
CTA = _mescla({
    "compartilhar": dict(frases=["Encaminhe para quem precisa ver isso.", "Manda para aquele amigo que vive isso."],
                         botao=None, url=None, icone=None),
    "comentar": dict(frases=["Comenta aí: você faria igual?", "Comente a palavra-chave e eu te mando o material."],
                     botao=None, url=None, icone=None),
    "salvar": dict(frases=["Salve para usar depois."], botao=None, url=None, icone="salvar"),
    "curtir": dict(frases=["Curta se você já passou por isso."], botao=None, url=None, icone=None),
    "seguir": dict(frases=["Siga para ver o próximo."], botao=None, url=None, icone=None),
    "converter": dict(frases=[_CTA_PROJ.get("sub") or "a oferta real, com prazo"], botao=_CTA_PROJ.get("botao"),
                      url=_CTA_PROJ.get("url"), icone=None),
}, _K.get("cta"))

FUNIL = _mescla({
    "topo": dict(formato="gancho que qualquer pessoa do público entende sem contexto; caso ou dor reconhecível; nada de produto",
                 cta="CTA de audiência (encaminhar, comentar, seguir); sem produto, oferta, vagas, inscrição nem URL"),
    "meio": dict(formato="valor que se guarda: passo a passo em cadeia, roteiro, checklist; quem apresenta como referência",
                 cta="uma ação de valor (salvar, comentar palavra-chave); sem venda direta"),
    "fundo": dict(formato="prova + oferta real (só o que está nas fontes de verdade do projeto e vale na data)",
                  cta="oferta / inscrição, botão na cor de destaque e URL"),
}, _K.get("funil"))

TIPO = _mescla({
    "identificacao": dict(formato="par para par, dor em lista",
                          elementos=["checklist", "duas_colunas", "tarja (gancho A x B)", "pilula"],
                          som="pop, woosh, slide; música animada 110-125 bpm"),
    "humor": dict(formato="trend / punchline; o corte seco é a piada",
                  elementos=["chat.chat", "efeitos.virada", "tarja"],
                  som="notif, digit, bipe de censura, pop; música de trend leve"),
    "estudo": dict(formato="conteúdo em cadeia de perguntas, capítulos, analogia na tela",
                   elementos=["titulo_capitulos", "cadeia", "ecg", "check_x", "pilulas", "linha_do_tempo"],
                   som="slide, pops alternados, bipe, drop só no clímax"),
    "polemico": dict(formato="afirmação forte + discordância, contraste em pares; pergunta binária no fim",
                     elementos=["tarja (A x B)", "etiqueta_riscada", "duas_colunas"],
                     som="woosh, risco, 1 drop no ponto de discordância"),
    "evento": dict(formato="moldura da data no gancho e no CTA; aplica o conceito do evento (CONCEITOS); envelhece em dias",
                   elementos=["etiqueta_riscada", "carimbo_promo (no CTA)"],
                   som="impacto curto + pop no carimbo"),
}, _K.get("tipo"))

# conceitos sazonais: linguagem visual do evento. Evento sem conceito: proponha em DECISOES.md e pergunte ao aprovador.
CONCEITOS = _mescla({
    "black-friday": dict(nome="Black Friday", linguagem="promoção de TV: a etiqueta cai com impacto, sacudida e flash",
                         carimbo=dict(selo="BLACK FRIDAY", paleta="destaque"), componentes=["carimbo_promo", "etiqueta_riscada"],
                         sons=["impacto", "pop_b"]),
}, _K.get("conceitos"))

# palavras de venda: no topo, qualquer uma no CTA é erro; no meio, aviso. A URL do projeto conta como venda.
_url = re.escape(_CTA_PROJ["url"].split("/")[0]) if _CTA_PROJ.get("url") else None
VENDA = re.compile("|".join(x for x in (_K["venda_regex"], _url) if x), re.I)
ACAO = {
    "compartilhar": re.compile(r"encaminh|compartilh|\bmand[ae]\b|envi[ae]", re.I),
    "comentar": re.compile(r"coment", re.I),
    "salvar": re.compile(r"\bsalv[ae]", re.I),
    "curtir": re.compile(r"\bcurt[ae]", re.I),
    "seguir": re.compile(r"\bsig[ae]\b|\bseguir", re.I),
    "converter": re.compile(_K["converter_regex"], re.I),
}


def _lista(x) -> list[str]:
    if x is None:
        return []
    return [s.strip() for s in (x.split(",") if isinstance(x, str) else x) if s and s.strip()]


def validar(c: dict) -> list[str]:
    """Erros da classificação (lista vazia = ok)."""
    e = []
    if c.get("funil") not in FUNIS:
        e.append(f"funil {c.get('funil')!r} fora de {FUNIS}")
    tipos = _lista(c.get("tipos"))
    if not 1 <= len(tipos) <= 2:
        e.append(f"tipos: 1 ou 2 (veio {tipos})")
    e += [f"tipo {t!r} fora de {TIPOS}" for t in tipos if t not in TIPOS]
    ob = c.get("objetivo")
    if ob not in OBJETIVOS:
        e.append(f"objetivo {ob!r} fora de {OBJETIVOS} (um só)")
    elif c.get("funil") in FUNIL_OBJETIVOS and ob not in FUNIL_OBJETIVOS[c["funil"]]:
        e.append(f"objetivo {ob} não combina com funil {c['funil']} (aceita {FUNIL_OBJETIVOS[c['funil']]})")
    if "evento" in tipos and not c.get("evento"):
        e.append("tipo evento sem o campo `evento` (ex.: black-friday)")
    if c.get("serie") and not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", str(c["serie"])):
        e.append(f"serie {c['serie']!r}: slug do arquivo assets/elementos/series/<serie>.json (ex.: black-friday-2026)")
    return e


def completar(c: dict) -> dict:
    """Normaliza tipos, preenche rótulo e KPI principal."""
    c = dict(c)
    c["tipos"] = _lista(c.get("tipos"))
    if c.get("objetivo") in KPI:
        c["kpi_principal"], c["kpi_texto"] = KPI[c["objetivo"]]
    c["rotulo"] = " · ".join(x for x in [c.get("funil"), "+".join(c["tipos"]), c.get("objetivo"), c.get("evento")] if x)
    if c.get("serie"):
        c["rotulo"] += f" · série {c['serie']}"
    return c


def carregar(raiz, obrigatorio: bool = True) -> dict | None:
    """Lê <raiz>/classificacao.json, valida (ValueError se inválido) e completa. Sem arquivo: None ou erro."""
    arq = Path(raiz) / "classificacao.json"
    if not arq.exists():
        if obrigatorio:
            raise FileNotFoundError(f"{arq} não existe: o storytelling grava na etapa 1b (skill classificacao)")
        return None
    c = json.loads(arq.read_text())
    err = validar(c)
    if err:
        raise ValueError(f"{arq}: " + "; ".join(err))
    return completar(c)


def direcao(c: dict) -> dict:
    """O que a classificação manda fazer. `cta` = kwargs prontos para cta.cta."""
    c = completar(c)
    ob, fu = c["objetivo"], c["funil"]
    m = CTA[ob]
    cta = dict(sub=m["frases"][0], botao=m["botao"], url=m["url"], icone=m["icone"], carimbo=None)
    conceito = CONCEITOS.get(c.get("evento") or "")
    if conceito and "carimbo" in conceito:
        cta["carimbo"] = dict(conceito["carimbo"])
    if fu != "fundo":          # botão e URL de venda só no fundo, mesmo que o objetivo os tenha
        cta["botao"] = cta["url"] = None
    tipos = c["tipos"]
    return dict(rotulo=c["rotulo"], kpi=c["kpi_principal"], kpi_texto=c["kpi_texto"], cta=cta, cta_frases=m["frases"],
                regra_cta=FUNIL[fu]["cta"], formato=[FUNIL[fu]["formato"]] + [TIPO[t]["formato"] for t in tipos],
                elementos=[x for t in tipos for x in TIPO[t]["elementos"]], som=[TIPO[t]["som"] for t in tipos],
                conceito=conceito, venda_proibida=fu == "topo",
                serie=c.get("serie"))   # elementos fixos, re-gancho e fecho: estudio_ds.elementos.serie(D["serie"])


def conferir_cta(c: dict, textos: list[str]) -> list[dict]:
    """Confere os textos do CTA (frase, sub, botão, URL, carimbo) com a classificação.
    Devolve achados no formato do qa_auto: dict(grav, item="cta", msg)."""
    c = completar(c)
    txt = " · ".join(t for t in textos if t)
    limpo = re.sub(r"<[^>]+>", " ", txt)
    out = []
    venda = VENDA.findall(limpo)
    if venda and c["funil"] == "topo":
        out.append(dict(grav="bloqueio", item="cta", msg=f"CTA de venda ({', '.join(sorted(set(v.lower() for v in venda)))}) em vídeo de topo: "
                                                         f"troque pela ação de audiência ({CTA[c['objetivo']]['frases'][0]!r})"))
    elif venda and c["funil"] == "meio":
        out.append(dict(grav="médio", item="cta", msg=f"menção de venda ({', '.join(sorted(set(venda)))}) num vídeo de meio: uma ação só ({c['objetivo']})"))
    if c.get("objetivo") in ACAO and not ACAO[c["objetivo"]].search(limpo):
        out.append(dict(grav="alto", item="cta", msg=f"o CTA não pede a ação do objetivo '{c['objetivo']}' "
                                                     f"(KPI {c['kpi_principal']}); padrão: {CTA[c['objetivo']]['frases'][0]!r}"))
    return out
