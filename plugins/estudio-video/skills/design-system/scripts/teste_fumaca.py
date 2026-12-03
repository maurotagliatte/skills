"""Smoke test da lib: monta um projeto HyperFrames mínimo com dados falsos numa pasta temporária e roda o lint.

    python3 -I teste_fumaca.py [pasta]      (padrão: <tmp>/estudio-ds-smoke)

Roda com o projeto achado a partir da pasta atual (.estudio-video/) ou com o padrão neutro. O lint do HyperFrames
roda se achar a CLI (HYPERFRAMES_CLI, app do Mac, `hyperframes` no PATH ou `npx hyperframes`); senão é pulado.

Gera footage sintética (testsrc + seno) e SFX sintéticos com ffmpeg; não toca em nenhum Reel real.
"""
import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))
from estudio_ds import Pagina, edl, legenda, enquadramento as enq, componentes as comp, chat, cta, marcas, sons, midia, tokens as T, classificacao as K, elementos as EL  # noqa: E402

raiz = Path(sys.argv[1] if len(sys.argv) > 1 else Path(tempfile.gettempdir()) / "estudio-ds-smoke")
if raiz.exists():
    shutil.rmtree(raiz)
(raiz / "assets/footage").mkdir(parents=True)
(raiz / "assets/audio").mkdir(parents=True)
(raiz / "assets/img").mkdir(parents=True)

ff = lambda *a: subprocess.run(["ffmpeg", "-v", "error", "-y", *a], check=True)
# bruto falso 576x1024 (como os do WhatsApp) -> normalizado
ff("-f", "lavfi", "-i", "testsrc2=size=576x1024:rate=30:duration=60", "-f", "lavfi", "-i", "sine=f=220:sample_rate=44100:duration=60",
   "-c:v", "libx264", "-pix_fmt", "yuv420p", "-c:a", "aac", "-shortest", str(raiz / "bruto.mp4"))
midia.normalizar(raiz / "bruto.mp4", raiz / "assets/footage/R01.mp4")
midia.copiar_fontes(raiz)
# SFX sintéticos: ataque em 0,1 s, cauda longa de silêncio (deve ser cortada)
for nome in ["pop_a", "pop_b", "woosh_a", "woosh_b", "woosh_c", "slide", "beep_a", "beep_b", "drop", "riser", "enviado", "notif", "digit", "bipe",
             "ok", "risco", "impacto"]:
    src = raiz / f"src_{nome}.wav"
    ff("-f", "lavfi", "-i", "sine=f=880:duration=0.25", "-af", "adelay=100|100,apad=pad_dur=1.5", "-ar", "48000", str(src))
    sons.preparar(src, nome, raiz / "assets/audio")
reg = json.loads((raiz / "assets/audio/sons.json").read_text())
assert abs(reg["pop_a"]["sync"] - 0.1) < 0.02, reg["pop_a"]
assert reg["pop_a"]["dur"] < 0.5, reg["pop_a"]  # cauda cortada
ff("-f", "lavfi", "-i", "sine=f=110:duration=60", "-ar", "48000", "-ac", "2", str(raiz / "assets/audio/musica.wav"))

# transcrição falsa no formato do faster-whisper (6 frases, uma por componente)
FRASES = ["Você sabe como uma menina de 24 anos morre numa maratona?",
          "Quando é que eu vou saber que o paciente pode parar?",
          "O potássio ficou alto, alterou o coração, o paciente parou.",
          "A gente passa por uma onda T apiculada, um QRS alargado e uma parada.",
          "A gente usa gluconato de cálcio. Ele não baixa o potássio, mas estabiliza a membrana.",
          "Depois vem furosemida, salbutamol e glicoinsulina.",
          "Se você não colocar no prontuário vai confundir infarto com dor muscular.",
          "É semana de Black Friday e o prontuário não tem desconto.",
          "Você não deve resumir, você deve destrinchar a descrição da dor.",
          "Existe a dor em aperto e existe a dor de 15 dias que podem ser no mesmo lugar.",
          "A gente tem que conversar e passar para o próximo plantonista que precisa saber.",
          "O paciente chegou, fez analgesia, reavaliou e a dor persiste."]
ws, t = [], 0.3
for w in " ".join(FRASES).split():
    ws.append(dict(word=" " + w, start=round(t, 2), end=round(t + 0.26, 2))); t += 0.32 if w[-1] not in ".?" else 0.8
(raiz / "R01.json").write_text(json.dumps(dict(segments=[dict(start=0, end=t, text=" ".join(FRASES), words=ws)])))
W0 = {"R01": edl.carregar_palavras(raiz / "R01.json")}
CARD = 3.0
E = edl.montar_edl([dict(id=f"{i + 1:02d}", bruto="R01", frase=f, pergunta=f"p{i}", componente=f"k{i}") for i, f in enumerate(FRASES)]
                   + [dict(id="CTA", tipo="cartao", dur=CARD, linhas=["Saber o que fazer"])], W0)
assert E[0]["pergunta"] == "p0" and E[0]["componente"] == "k0", "montar_edl perdeu chaves extras"
assert E[-1]["tipo"] == "cartao" and E[-1]["dur"] == CARD
# cortes seguidos do mesmo bruto não se sobrepõem
ov = edl.montar_edl([dict(id="a", bruto="R01", ini=ws[0]["start"], fim=ws[2]["end"]),
                     dict(id="b", bruto="R01", ini=ws[3]["start"], fim=ws[5]["end"], folga_in=0.3)], W0)
assert ov[1]["source_in"] >= ov[0]["source_out"], ov
tl_all, total_edl = edl.timeline(E)
tl = edl.falas(tl_all)
fim = edl.fim_da_fala(tl_all)
assert abs(total_edl - fim - CARD) < 1 / 30
W = edl.palavras_na_timeline(tl_all, {"02": {"quando": "Quando"}, "glicoinsulina.": "glicoinsulina."})
assert not [w for w in W if w["cortada"]], "corte comeu sílaba"
edl.conferir_cortes(tl_all)
print(edl.resumo(E))
# escala por rosto: rosto pequeno (WhatsApp) fica no punch fixo; rosto de iPhone (600 px) vai para ~650 px
assert enq.escala_do_corte(0, 0, rosto=dict(cx=540, cy=900, w=300, h=300)) == T.PUNCH[0]
assert enq.escala_do_corte(1, 1, rosto=dict(cx=540, cy=900, w=600, h=600)) == round(650 / 600 * T.PUNCH_ROSTO, 3)

rostos = {c["id"]: dict(cx=540 + 30 * (i % 3), cy=1100 + 20 * (i % 2), w=450, h=450) for i, c in enumerate(E)}
p = Pagina(raiz)
topos, enquad = [], {}
for n, (c, t0, d) in enumerate(tl):
    sc = enq.escala_do_corte(n, c["punch"])
    tr = enq.transform(rostos[c["id"]], sc)
    p.video(f"assets/footage/{c['bruto']}.mp4", t0, d, c["source_in"], enq.css_transform(*tr))
    topos.append((t0, t0 + d, enq.topo_legenda(rostos[c["id"]], tr)))
    assert not enq.legenda_sobre_rosto(rostos[c["id"]], tr, topos[-1][2])
    enquad[c["id"]] = dict(tx=tr[0], ty=tr[1], sc=tr[2], rosto=rostos[c["id"]], topo=topos[-1][2])
    if n == 0:  # marca rastreada falsa no peito
        pts = [[c["source_in"] + k / 30, 300, 1500, 20, 0.8] for k in range(int(d * 30))]
        marcas.disco_rastreado(p, "d0", t0, d, c["source_in"], pts, tr, pedido=True)   # só com pedido do aprovador
    if n == 1:  # objeto na mão (rastreio por EDL) com deslocamento até o corpo + marca de fundo fixa
        pts = [[c["source_in"] + k / 30, 320 + k, 1450, 70, 1.0] for k in range(int(d * 30))]
        # transmissor na mão: visível por padrão; sem pedido=True a função não desenha nada
        assert marcas.desfoque_rastreado(p, "tx1", t0, d, c["source_in"], pts, tr, largura=300, altura=270, desloc=(-45, -30)) is None
        marcas.desfoque_fixo(p, "gel1", t0 + .5, d - .5, 960, 1100, 150, 400, entra=True)
topo_em = lambda t: next((tp for a, b, tp in topos if a - 1e-3 <= t < b), 1290)
G = legenda.agrupar(W, {"maratona": 0, "parar": 0, "potássio": 0, "apiculada": 0, "gluconato": 2, "membrana": 0, "glicoinsulina": 0},
                    italico={"parar"}, fim=fim)
p.legenda(G, topo_em)

wt = lambda pal, depois=0: edl.tempo_da_palavra(W, pal, depois)
ini = [t0 for c, t0, d in tl] + [fim]
comp.barra(p, "k1", ini[0] + 0.2, ini[1] - 0.1, "MARATONA", "42 km", "24 anos", "primeira prova", t_marca=wt("morre"))
comp.monitor(p, "k2", ini[1], ini[2] - 0.1, "quando?", wt("parar?"))
comp.cadeia(p, "k3", ini[2], ini[3] - 0.1, [("K⁺ ↑", wt("potássio")), ("coração", wt("coração,")), ("parada", wt("parou."))])
comp.ecg(p, "k4", ini[3], ini[4] - 0.1, ("sinusal", "T apiculada · QRS largo", "PCR"), wt("apiculada,"), wt("parada."))
comp.check_x(p, "k5", ini[4], ini[5] - 0.1, "gluconato de cálcio", wt("gluconato"),
             [(False, "não baixa o K⁺", wt("não")), (True, "estabiliza a membrana", wt("estabiliza"))])
comp.pilulas(p, "k6", ini[5], ini[6] - 0.1, "para baixar o K⁺", [(x, wt(x + ("," if x == "furosemida" else "")))
                                                        for x in ("furosemida", "salbutamol")] + [("glicoinsulina", wt("glicoinsulina."))])
# generalizados dos Reels Black Friday (um por frase 7-12)
T0 = {c["id"]: t0 for c, t0, d in tl}; TF = {c["id"]: t0 + d for c, t0, d in tl}
comp.tarja(p, "k0", 0.0, ini[0] + 1.2, "INFARTO", "dor muscular", t_forte=0.6, top=470)  # quadro 0
comp.tarja_papel(p, "k7", T0["07"], TF["07"], "se você não colocar no", "prontuário", t_destaque=wt("prontuário"), t_tremer=wt("confundir"))
comp.etiqueta_riscada(p, "k8", T0["08"], TF["08"] + .6, "SEMANA DE", "BLACK FRIDAY", t_titulo=wt("Black"), t_risco=wt("desconto."))
comp.pilula(p, "k7b", wt("prontuário", T0["07"]), TF["07"], "O PRONTUÁRIO", top=480)
comp.checklist(p, "k9", T0["09"], TF["09"], "Prontuário", [
    dict(txt="dor torácica", marcas=[("risco", wt("resumir,"))]),
    dict(txt="descrição da dor", t=wt("destrinchar"), t_txt=wt("descrição"), marcas=[("?", wt("destrinchar") + .3), ("ok", wt("dor."))]),
    dict(t=wt("destrinchar"), vazio=300)])
comp.duas_colunas(p, "k10", T0["10"], TF["10"], [dict(titulo="DOR 1", sub="clássica", itens=[("em aperto", wt("aperto"), True)]),
                                                 dict(titulo="DOR 2", itens=[("há 15 dias", wt("15"))])],
                  t_col2=wt("existe", wt("aperto")), t_juntar=wt("mesmo"))
comp.passagem(p, "k11", T0["11"], TF["11"], t_conversa=wt("conversar"), t_fim_conversa=wt("passar"), t_destaque=wt("próximo"), t_ok=wt("saber."))
comp.linha_do_tempo(p, "k12", T0["12"], TF["12"], [("chegou", wt("chegou,")), ("analgesia", wt("analgesia,")),
                                                   ("reavaliou", wt("reavaliou"), "ok"), ("dor persiste", wt("persiste."), "x")])
comp.titulo_capitulos(p, "kcap", T0["09"], TF["10"], None, [("Prontuário", T0["09"] + .3), ("Dor", T0["10"] + .3)], top=170)
p.som(T0["09"], "glitch", .3)   # sem glitch.wav: a Pagina avisa e pula (não quebra o draft)
p.estilo(".ck, .dd { top:420px !important; }")  # abaixo do chip de capítulo, como na versão C

# central de elementos: SVGs PROVISÓRIOS do teste numa pasta própria (os reais vêm do Figma para assets/elementos/)
EP = raiz / "elementos-teste"
(EP / "base").mkdir(parents=True); (EP / "serie-exemplo-evento").mkdir(); (EP / "series").mkdir()
(EP / "base/postit-teste.svg").write_text(
    '<?xml version="1.0"?>\n<svg width="360" height="340" viewBox="0 0 360 340" fill="none" xmlns="http://www.w3.org/2000/svg">'
    '<g clip-path="url(#clip0_1_2)"><rect width="360" height="340" rx="6" fill="#FBD0CB"/>'
    '<text id="titulo" fill="#2D2729" font-family="Literata" font-size="44" font-weight="600"><tspan x="30" y="80">Título</tspan></text>'
    '<text data-campo="linhas" fill="#2D2729" font-family="Plus Jakarta Sans" font-size="34"><tspan x="30" y="150">linha 1</tspan>'
    '<tspan x="30" y="200">linha 2</tspan><tspan x="30" y="250">linha 3</tspan></text></g>'
    '<defs><clipPath id="clip0_1_2"><rect width="360" height="340" fill="white"/></clipPath></defs></svg>')
(EP / "base/rota-teste.svg").write_text(
    '<svg width="800" height="260" viewBox="0 0 800 260" fill="none" xmlns="http://www.w3.org/2000/svg">'
    '<path d="M20 200 C 200 20, 400 240, 780 60" stroke="#F4736B" stroke-width="10" stroke-linecap="round"/>'
    '<circle cx="780" cy="60" r="18" fill="#D0303F"/><text id="destino" fill="#FDFAF6" font-family="Jakarta" font-size="36">'
    '<tspan x="560" y="140">destino</tspan></text></svg>')
(EP / "serie-exemplo-evento/regancho-bf.svg").write_text(
    '<svg width="860" height="230" viewBox="0 0 860 230" fill="none" xmlns="http://www.w3.org/2000/svg">'
    '<rect width="860" height="230" rx="22" fill="#D0303F"/><text id="sobre" fill="#FDFAF6" font-family="Plus Jakarta Sans" '
    'font-size="34" font-weight="800" letter-spacing="0.2em"><tspan x="60" y="80">SEMANA</tspan></text>'
    '<text id="pergunta" fill="#FDFAF6" font-family="Literata" font-size="46" font-weight="600"><tspan x="60" y="160">pergunta</tspan></text></svg>')
(EP / "elementos.json").write_text(json.dumps({"elementos": [
    dict(id="postit-teste", nome="Post-it (teste)", serie="base", figma_node_id="0:0", arquivo_svg="base/postit-teste.svg",
         campos_editaveis=["titulo", "linhas"], uso="momento de estudo", animacao_sugerida="cair com rotação"),
    dict(id="rota-teste", nome="Rota (teste)", serie="base", figma_node_id="0:1", arquivo_svg="base/rota-teste.svg",
         campos_editaveis=[{"id": "destino"}], uso="caminho do paciente", animacao_sugerida="desenhar traço"),
    dict(id="regancho-bf", nome="Re-gancho BF (teste)", serie="exemplo-evento", figma_node_id="0:2",
         arquivo_svg="serie-exemplo-evento/regancho-bf.svg", campos_editaveis=["sobre", "pergunta"], uso="re-gancho", animacao_sugerida="carimbo"),
    dict(id="sumido", nome="sem arquivo", serie="base", arquivo_svg="base/nao-existe.svg")]}, ensure_ascii=False))
shutil.copy(AQUI.parent / "assets/elementos/series/exemplo-evento.json", EP / "series/")
assert [e["id"] for e in EL.procurar("estudo", pasta=EP)] == ["postit-teste"]
SER = EL.serie("exemplo-evento", pasta=EP)
assert EL.conferir_serie(SER, pasta=EP) == ["etiqueta-bf: fora do manifesto", "carimbo-bf: fora do manifesto"], EL.conferir_serie(SER, pasta=EP)
EL.usar(p, "postit-teste", T0["05"] + .2, TF["05"], campos={"titulo": "Prontuário", "linhas": ["dor", "evolução"]}, top=660, pasta=EP)
EL.usar(p, "rota-teste", T0["11"], TF["11"], campos={"destino": "plantão"}, top=700, pasta=EP)
EL.usar(p, "postit-teste", T0["06"] + .2, TF["06"], campos={"titulo": "2ª vez"}, top=660, pasta=EP, som=None)   # mesmo elemento 2x
assert EL.usar(p, "nao-tem", 1, 2, pasta=EP) is None and EL.usar(p, "sumido", 1, 2, pasta=EP) is None
assert any("'sumido': SVG" in a for a in p.avisos) and any("'nao-tem' não está" in a for a in p.avisos)
EL.regancho(p, SER, T0["04"], T0["04"] + 3.6, pasta=EP, top=700)   # top 700: o ecg ocupa a faixa de cima no teste
EL.marcar_regancho(p, T0["08"], "repete o P&B da abertura no clímax")
SER_SEM = dict(SER, regancho=dict(SER["regancho"], elemento="regancho-inexistente"))   # SVG ainda não chegou: tarja provisória
assert EL.regancho(p, SER_SEM, T0["11"], T0["11"] + 3.6, pasta=EP, top=1000) == "#rg-tp-2"

CHAT = 4.0
ult = tl[-1][0]
frame = midia.quadro(raiz / "assets/footage/R01.mp4", ult["source_out"] - 0.05, raiz / "assets/img/final.jpg")
tr_fim = enq.transform(rostos[ult["id"]], enq.escala_do_corte(len(tl) - 1, ult["punch"]))
# chat sobre o último quadro (só para exercitar o componente; num Reel real ele tem cena própria)
p.el(f'<img src="assets/img/final.jpg" style="{enq.css_transform(*tr_fim)}">', fim, CHAT, base=3, id="chat-bg", cls="v", tipo="cena")
chat.chat(p, "chat0", fim, fim + CHAT, [("eu", fim + 0.2, "Me zoa sem dó.", 0.6), ("ia", fim + 1.2, "[[Caralho|C@r#lho]], é só um **cappuccino**.", 0.8)])
# classificação (etapa 1b) -> direção do CTA: topo + identificação/evento + compartilhar + Black Friday = carimbo, sem turma
(raiz / "classificacao.json").write_text(json.dumps(dict(funil="topo", tipos=["identificacao", "evento"], objetivo="compartilhar",
                                                         evento="black-friday", palavras=["passagem de plantão"],
                                                         serie="exemplo-evento")))
CL = K.carregar(raiz)
D = K.direcao(CL)
assert D["cta"]["botao"] is None and D["cta"]["url"] is None and D["cta"]["carimbo"]["selo"] == "BLACK FRIDAY", D
assert D["kpi"] == "compart_por_mil"
assert K.conferir_cta(CL, ["Saber o que fazer", "turma fundadora · 10 vagas"])[0]["grav"] == "bloqueio"   # venda no topo
assert K.validar(dict(funil="topo", tipos=["estudo"], objetivo="converter"))                             # não combina
assert not K.conferir_cta(K.completar(dict(funil="meio", tipos=["estudo"], objetivo="salvar")), ["Salve para o próximo plantão."])
cta.cta(p, fim + CHAT, CARD, "Nessa Black Friday, não economize<br>na <em>passagem de plantão</em>.", transform=enq.css_transform(*tr_fim),
        fim_fala=fim + CHAT - .02, **D["cta"])
woosh = [x for x in p.sons if x["nome"] == "woosh_c"][0]
p.som(ini[4], "riser", .4)
total = round(fim + CHAT + CARD, 3)
p.musica("assets/audio/musica.wav", media_start=sons.trecho_de_energia(raiz / "assets/audio/musica.wav", 12), volume=.11)
p.salvar(total, extra=dict(edl=[{k: v for k, v in c.items() if k != "words"} for c in E], enquadramento=enquad))
print("página:", raiz / "index.html", "total", total, "legendas", len(G), "sons", len(p.sons))
assert woosh["inicio"] >= fim + CHAT - .02 + .03 - 1e-6, woosh   # o woosh_c do CTA começa depois da fala
assert not [x for x in p.sons if x["nome"] == "glitch"], "som sem .wav deveria ter sido pulado"
assert any("glitch.wav" in a for a in p.avisos)
assert not [a for a in p.avisos if a.startswith("[")], p.avisos          # o CTA bate com a classificação
assert [x for x in p.sons if x["nome"] == "impacto"] and [x for x in p.sons if x["nome"] == "pop_b" and x["t"] > fim + CHAT]
TLJ = json.loads((raiz / "build/timeline.json").read_text())
assert TLJ["cta"]["carimbo"] == "BLACK FRIDAY" and TLJ["classificacao"]["objetivo"] == "compartilhar"
html = (raiz / "index.html").read_text()
assert "Prontuário" in html and ">evolução</tspan>" in html and "Título" not in html, "campos do post-it"
assert 'url(#el-postit-teste-clip0_1_2)' in html and 'url(#el-postit-teste-2-clip0_1_2)' in html, "ids do SVG não ficaram únicos"
assert 'pathLength="1"' in html and ".trc" in html, "traço da rota sem stroke-dashoffset"
assert "por que você</div>" in html and "não deve economizar?" in html and "<?xml" not in html   # re-gancho em 2 linhas (linha + destaque)
assert TLJ["classificacao"]["serie"] == "exemplo-evento" and {"postit-teste", "regancho-bf"} <= {e["id"] for e in TLJ["elementos"]}
assert not [a for a in p.avisos if "re-gancho entre" in a or "sem re-gancho" in a], p.avisos
rga, rgm = EL.conferir_reganchos(TLJ["eventos"], TLJ["total"])
assert not rga and len(rgm["reganchos"]) == 3, (rga, rgm)
assert EL.conferir_reganchos([dict(t=40, tipo="cta")], 44)[0][0]["grav"] == "alto"
assert 'tl.fromTo("#k0",{scale:1.06}' in html, "componente do quadro 0 deveria nascer visível"

def cli_hyperframes():
    if os.environ.get("HYPERFRAMES_CLI"):
        return os.environ["HYPERFRAMES_CLI"].split()
    app = Path.home() / "Library/Application Support/HyperFrames/runtimes/cli"   # CLI embutida no app do Mac
    if (app / "hyperframes.mjs").exists():
        return [str(app / "node"), str(app / "hyperframes.mjs")]
    if shutil.which("hyperframes"):
        return ["hyperframes"]
    if shutil.which("npx"):
        return ["npx", "-y", "hyperframes"]
    return None


HFC = cli_hyperframes()
if HFC is None:
    print("lint pulado: CLI do HyperFrames não achada (defina HYPERFRAMES_CLI)")
    sys.exit(0)
r = subprocess.run([*HFC, "lint", str(raiz), "--json"], capture_output=True, text=True)
print("lint exit", r.returncode)
print(r.stdout[-4000:] or r.stderr[-4000:])
sys.exit(r.returncode)
