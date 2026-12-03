"""Página HyperFrames (index.html) montada a partir de vídeo, legenda, componentes e sons.

    from estudio_ds import Pagina
    p = Pagina(raiz)                       # raiz = videos/reel-<slug>/
    p.video("assets/footage/R01.mp4", t0, d, media_start=1.84, transform=css)
    p.el(html, start, dur, base=4)         # faixa escolhida sem sobreposição
    p.anim('tl.fromTo(...)')
    p.som(t_evento, "pop_a", .45)          # o ataque do SFX cai em t_evento (sync do sons.json)
    p.musica("assets/audio/musica.wav", media_start=8.55, volume=.11)
    p.salvar(total)                        # index.html + build/timeline.json (lido pelo QA)

Regras que vieram de bug (ERROS.md): o CSS é texto comum concatenado, nunca f-string (chaves duplicadas
quebraram a página); todo id é único; nada de tela de marca no fim.
"""
from __future__ import annotations

import json
import wave
from pathlib import Path

from . import tokens as T
from . import legenda as L
from . import classificacao as K
from . import elementos as E

GSAP = "https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"

CSS_BASE = T.font_face() + """
* { margin:0; padding:0; box-sizing:border-box; }
html, body { width:1080px; height:1920px; overflow:hidden; background:#000; }
#root { position:relative; width:1080px; height:1920px; overflow:hidden; }
.v { position:absolute; inset:0; width:1080px; height:1920px; object-fit:cover; }
"""

FAIXA_VIDEO, FAIXA_LEGENDA, FAIXA_CTA, FAIXA_COMP, FAIXA_MUSICA, FAIXA_SFX = 0, 2, 3, 4, 5, 6


class Pagina:
    def __init__(self, raiz, sons_json: str | Path | None = None, fps: int = T.FPS):
        self.raiz = Path(raiz)
        self.fps = fps
        self.els: list[str] = []
        self.js: list[str] = []
        self.css: list[str] = [L.CSS]
        self.sons: list[dict] = []
        self.audios: list[str] = []
        self.eventos: list[dict] = []   # tudo que muda na tela, para o QA medir o ritmo
        self._faixas: dict[int, list[tuple[float, float]]] = {}
        self._ids: set[str] = set()
        self.legendas: list[dict] = []
        self._sons_json = Path(sons_json) if sons_json else self.raiz / "assets/audio/sons.json"
        self.sync = self._ler_sync()
        self.avisos: list[str] = []
        self.meta: dict = {}            # o cta.cta grava aqui os textos do CTA (conferidos com o classificacao.json)

    def _ler_sync(self) -> dict:
        sj = self._sons_json
        return json.loads(sj.read_text()) if sj.exists() else {}

    def aviso(self, msg: str) -> None:
        if msg not in self.avisos:
            self.avisos.append(msg)
            print("AVISO", msg)

    # ---------- faixas ----------
    def faixa(self, base: int, start: float, dur: float) -> int:
        """Primeira faixa >= base livre em [start, start+dur): evita clipes sobrepostos na mesma faixa."""
        k = base
        while any(a < start + dur - 1e-4 and start < b - 1e-4 for a, b in self._faixas.get(k, [])):
            k += 1
        self._faixas.setdefault(k, []).append((start, start + dur))
        return k

    def _id(self, i: str) -> str:
        if i in self._ids:
            raise ValueError(f"id repetido: {i}")
        self._ids.add(i)
        return i

    def evento(self, t: float, tipo: str, desc: str = "") -> None:
        self.eventos.append(dict(t=round(t, 3), tipo=tipo, desc=desc))

    # ---------- elementos ----------
    def video(self, src: str, start: float, dur: float, media_start: float, transform: str = "",
              com_audio: bool = True, fade: float = 0.015, id: str | None = None, volume: float | None = None) -> str:
        """`volume` (data-volume, 1 = 0 dB) iguala tomadas gravadas em níveis diferentes."""
        i = self._id(id or f"v{len([e for e in self.eventos if e['tipo'] == 'corte'])}")
        k = self.faixa(FAIXA_VIDEO, start, dur)
        if k >= FAIXA_LEGENDA:
            raise ValueError("vídeos sobrepostos demais: confira a EDL")
        # início e fim arredondados ANTES de subtrair: 6.6667 + 1.1667 = 7.8334 passava do próximo corte (7.8333)
        # e o lint acusava duplicate_audio_track entre cortes colados
        s4, e4 = round(start, 4), round(start + dur, 4)
        self.els.append(f'<video id="{i}" class="clip v" src="{src}" data-start="{s4:.4f}" data-duration="{e4 - s4:.4f}" '
                        f'data-media-start="{media_start:.3f}" data-fade-in="{fade}" data-fade-out="{fade}" '
                        f'data-has-audio="{"true" if com_audio else "false"}"{"" if com_audio else " muted"}'
                        f'{f" data-volume={chr(34)}{volume}{chr(34)}" if volume is not None else ""} '
                        f'data-track-index="{k}" style="{transform}"></video>')
        self.evento(start, "corte", src)
        return i

    def el(self, html: str, start: float, dur: float, base: int = FAIXA_COMP, id: str | None = None,
           cls: str = "", style: str = "", tipo: str = "componente") -> str:
        """Envolve `html` num clipe com faixa livre. Devolve o seletor (#id)."""
        i = self._id(id or f"k{len(self.els)}")
        k = self.faixa(base, start, dur)
        self.els.append(f'<div id="{i}" class="clip {cls}" data-start="{start:.3f}" data-duration="{dur:.3f}" '
                        f'data-track-index="{k}" style="{style}">{html}</div>')
        self.evento(start, tipo, i)
        return f"#{i}"

    def anim(self, *linhas: str) -> None:
        self.js.extend(linhas)

    def estilo(self, css: str) -> None:
        if css not in self.css:
            self.css.append(css)

    def legenda(self, grupos: list[dict], topo_por_tempo=None) -> None:
        """topo_por_tempo(t) -> topo em px (use enquadramento.topo_legenda por corte); padrão 1290."""
        for n, g in enumerate(grupos):
            topo = topo_por_tempo(g["s"]) if topo_por_tempo else 1290
            d = max(g["e"] - g["s"], 0.25)
            k = self.faixa(FAIXA_LEGENDA, g["s"], d)
            if k != FAIXA_LEGENDA:  # legenda nunca sobrepõe legenda
                raise ValueError(f"legendas sobrepostas em {g['s']:.2f}s")
            self._id(f"c{n}")
            self.els.append(L.html_grupo(n, g, topo, k))
            self.js.extend(L.js_grupo(n, g))
            self.evento(g["s"], "legenda-grande" if "big" in g else "legenda", g.get("big") or g.get("txt"))
            self.legendas.append(dict(s=g["s"], e=g["e"], topo=topo, texto=g.get("txt") or f'{g["small"]} [{g["big"]}]'))

    def legenda_reescrita(self, blocos: list[dict], topo_por_tempo=None, base: int | None = None) -> None:
        """Legenda reescrita (não literal) em blocos: [dict(s, e, linhas=[dict(txt, t)])]. `**x**` = destaque.
        Mesmas regras de faixa da legenda literal (nunca sobrepõe outra legenda)."""
        self.estilo(L.CSS_REESCRITA)
        for n, b in enumerate(blocos):
            topo = topo_por_tempo(b["s"]) if topo_por_tempo else 1290
            d = max(b["e"] - b["s"], 0.25)
            k = self.faixa(FAIXA_LEGENDA, b["s"], d)
            if k != FAIXA_LEGENDA:
                raise ValueError(f"legendas sobrepostas em {b['s']:.2f}s")
            self._id(f"r{n}")
            self.els.append(L.html_bloco(n, b, topo, k, base))
            self.js.extend(L.js_bloco(n, b))
            for ln in b["linhas"]:  # linha com **destaque** é palavra grande para o ritmo (qa_auto)
                self.evento(max(ln.get("t", b["s"]), b["s"]), "legenda-grande" if "**" in ln["txt"] else "legenda", ln["txt"])
            self.legendas.append(dict(s=b["s"], e=b["e"], topo=topo, texto=" / ".join(ln["txt"] for ln in b["linhas"])))

    # ---------- som ----------
    def som(self, t: float, nome: str, volume: float, sync: float | None = None, dur: float | None = None) -> None:
        """Agenda um SFX para que o ATAQUE caia em t. `nome` = arquivo em assets/audio/<nome>.wav."""
        conhecido = sync is not None or nome in self.sync
        s = sync if sync is not None else float(self.sync.get(nome, {}).get("sync", 0.0))
        self.sons.append(dict(t=round(t, 3), inicio=round(max(0.0, t - s), 3), nome=nome, volume=volume, dur=dur,
                              **({} if conhecido else {"_sync_pendente": True})))

    def musica(self, src: str, media_start: float, volume: float = 0.11, fade_in: float = 0.3, fade_out: float = 0.8,
               start: float = 0.0, dur: float | None = None) -> None:
        self._musica = dict(src=src, media_start=media_start, volume=volume, fade_in=fade_in, fade_out=fade_out,
                            start=start, dur=dur)

    def _dur_wav(self, nome: str) -> float | None:
        p = self.raiz / f"assets/audio/{nome}.wav"
        if not p.exists():
            return None
        with wave.open(str(p)) as w:
            return w.getnframes() / w.getframerate()

    def _resolver_sons(self) -> list[dict]:
        """Relê o sons.json (o video-som pode tê-lo gravado depois do construtor: no bf-c todos os SFX saíram com
        sync 0) e pula, com aviso, som sem .wav (o draft sai sem SFX em vez de quebrar)."""
        self.sync = self._ler_sync() or self.sync
        if self.sons and not self._sons_json.exists():
            self.aviso(f"sem {self._sons_json}: SFX sem sync (o ataque não cai no evento); rode o video-som (sons.preparar)")
        ok = []
        for s in self.sons:
            if s.pop("_sync_pendente", False):
                if s["nome"] in self.sync:
                    sy = float(self.sync[s["nome"]].get("sync", 0.0))
                    s["inicio"] = round(max(0.0, s["t"] - sy), 3)
                elif self._sons_json.exists():
                    self.aviso(f"{s['nome']} não está no sons.json: sync 0")
            if s.get("min_inicio") is not None and s["inicio"] < s["min_inicio"]:  # cta(fim_fala=): não mascara a fala
                dd = s["min_inicio"] - s["inicio"]
                s["inicio"] = round(s["inicio"] + dd, 3); s["t"] = round(s["t"] + dd, 3)
            if self._dur_wav(s["nome"]) is None:
                self.aviso(f"assets/audio/{s['nome']}.wav não existe: som pulado")
                continue
            ok.append(s)
        self.sons = ok   # o timeline.json (QA) lista só o que está na página
        return ok

    # ---------- saída ----------
    def montar(self, total: float) -> str:
        aud = []
        livre = max([FAIXA_MUSICA] + [k + 1 for k in self._faixas])  # áudio em faixas próprias, depois das visuais
        m = getattr(self, "_musica", None)
        if m:
            d = m["dur"] or total - m["start"]
            km = self.faixa(livre, m["start"], d)
            aud.append(f'<audio id="mus" class="clip" src="{m["src"]}" data-start="{m["start"]:.3f}" data-media-start="{m["media_start"]:.3f}" '
                       f'data-duration="{d:.3f}" data-volume="{m["volume"]}" data-fade-in="{m["fade_in"]}" data-fade-out="{m["fade_out"]}" '
                       f'data-track-index="{km}"></audio>')
        base_sfx = max([FAIXA_SFX] + [k + 1 for k in self._faixas])
        vistos, unicos = set(), []
        for s in sorted(self._resolver_sons(), key=lambda x: x["inicio"]):  # mesmo som no mesmo instante = duplicata (lint)
            chave = (s["nome"], s["inicio"])
            if chave not in vistos:
                vistos.add(chave); unicos.append(s)
        for n, s in enumerate(unicos):
            d = min(s["dur"] or self._dur_wav(s["nome"]) or 0.0, total - s["inicio"])
            if d <= 0:
                continue
            k = self.faixa(base_sfx, s["inicio"], d)
            aud.append(f'<audio id="sfx{n}" class="clip" src="assets/audio/{s["nome"]}.wav" data-start="{s["inicio"]:.3f}" '
                       f'data-duration="{d:.3f}" data-volume="{s["volume"]}" data-track-index="{k}"></audio>')
        css = CSS_BASE + T.CSS_VARS + "\n" + "\n".join(self.css)
        return ("<!doctype html>\n<html lang=\"pt-BR\" data-resolution=\"portrait\">\n<head>\n<meta charset=\"UTF-8\" />\n"
                "<meta name=\"viewport\" content=\"width=1080, height=1920\" />\n"
                f"<script src=\"{GSAP}\"></script>\n<style>\n{css}\n</style>\n</head>\n<body>\n"
                f"<div id=\"root\" data-composition-id=\"main\" data-start=\"0\" data-duration=\"{total:.3f}\" data-width=\"1080\" data-height=\"1920\">\n"
                + "\n".join(self.els) + "\n" + "\n".join(aud) + "\n</div>\n<script>\n"
                "const tl = gsap.timeline({ paused: true });\n" + "\n".join(self.js) + "\n"
                "window.__timelines = window.__timelines || {};\nwindow.__timelines[\"main\"] = tl;\ntl.seek(0);\n"
                "</script>\n</body>\n</html>\n")

    def salvar(self, total: float, extra: dict | None = None) -> Path:
        if total > T.DURACAO_MAX_S + 0.01:
            self.aviso(f"{total:.2f} s passa de {T.DURACAO_MAX_S} s")
        out = self.raiz / "index.html"
        out.write_text(self.montar(total))
        sfx = [s for s in self.sons if not s["nome"].startswith("voz")]
        if total > 0 and len(sfx) / total * 60 > T.SFX_POR_MIN_MAX:
            self.aviso(f"{len(sfx) / total * 60:.0f} SFX/min (máx. {T.SFX_POR_MIN_MAX}): tire o som dos itens menores")
        cls = None
        try:
            cls = K.carregar(self.raiz, obrigatorio=False)
        except ValueError as e:
            self.aviso(f"classificacao.json inválido: {e}")
        if cls is None:
            self.aviso("sem classificacao.json na raiz do Reel: o CTA não foi conferido com funil/objetivo (skill classificacao)")
        elif cls and self.meta.get("cta"):
            c = self.meta["cta"]
            for a in K.conferir_cta(cls, [c.get("frase"), c.get("sub"), c.get("botao"), c.get("url"), c.get("carimbo")]):
                self.aviso(f"[{a['grav']}] {a['msg']}")
        for a in E.conferir_reganchos(self.eventos, total)[0]:
            self.aviso(f"[{a['grav']}] {a['msg']}")
        if cls and cls.get("serie"):
            s = E.serie(cls["serie"], p=self)
            usados = {x["id"] for x in self.meta.get("elementos", [])}
            if s and not usados & set(E.ids_da_serie(s)):
                self.aviso(f"série {cls['serie']!r}: nenhum elemento fixo da série no vídeo ({', '.join(E.ids_da_serie(s))}); "
                           "o público reconhece a série por eles (references/central-de-elementos.md)")
        (self.raiz / "build").mkdir(exist_ok=True)
        tl = dict(total=round(total, 3), eventos=sorted(self.eventos, key=lambda e: e["t"]), legendas=self.legendas,
                  sons=sorted(self.sons, key=lambda s: s["inicio"]), classificacao=cls, **self.meta, **(extra or {}))
        (self.raiz / "build/timeline.json").write_text(json.dumps(tl, ensure_ascii=False, indent=1))
        return out
