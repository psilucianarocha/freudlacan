from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.units import mm
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, PageBreak, KeepTogether
)
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.enums import TA_LEFT, TA_CENTER, TA_RIGHT, TA_JUSTIFY
from reportlab.platypus.flowables import Flowable
import os

W, H = A4

# ── NOVA PALETA ───────────────────────────────────────────────────────────────
OLIVE_DARK   = colors.HexColor("#3A4A1E")   # oliveira escura (títulos, headers)
OLIVE        = colors.HexColor("#55682F")   # Folha de Oliveira (cor primária Freud)
OLIVE_MID    = colors.HexColor("#8A9A5B")   # verde sage (secundária)
OLIVE_LIGHT  = colors.HexColor("#EEF2E4")   # fundo verde suave
OLIVE_CREAM  = colors.HexColor("#F5F0E8")   # creme claro (fundo geral)

COFFEE_DARK  = colors.HexColor("#3E2318")   # café escuro (títulos Lacan)
COFFEE       = colors.HexColor("#6F4637")   # Grão de Café (cor primária Lacan)
COFFEE_MID   = colors.HexColor("#A0644E")   # café médio
COFFEE_LIGHT = colors.HexColor("#F2E8E3")   # fundo café suave

CREAM        = colors.HexColor("#F7F2EA")   # creme principal
CREAM_DARK   = colors.HexColor("#E8DFD0")   # creme escuro / bordas
PARCHMENT    = colors.HexColor("#EDE5D5")   # pergaminho

TEXT_DARK    = colors.HexColor("#1E1A14")   # texto principal
TEXT_MID     = colors.HexColor("#4A3F30")   # texto secundário
TEXT_LIGHT   = colors.HexColor("#8C7B65")   # texto terciário
LINE_COLOR   = colors.HexColor("#C8BDA8")   # linhas

WHITE        = colors.white
GOLD         = colors.HexColor("#8A6A2A")
GOLD_LIGHT   = colors.HexColor("#F5EDD6")

# ── ESTILOS ───────────────────────────────────────────────────────────────────
def mk(name, **kw):
    d = dict(fontName="Helvetica", fontSize=11, leading=18,
             textColor=TEXT_DARK, alignment=TA_JUSTIFY, spaceAfter=0)
    d.update(kw)
    return ParagraphStyle(name, **d)

ST = {
    "part_label":  mk("pl", fontSize=9, leading=13, textColor=TEXT_LIGHT,
                       alignment=TA_CENTER, spaceAfter=3, spaceBefore=0),
    "part_title":  mk("pt", fontName="Helvetica-Bold", fontSize=25, leading=31,
                       textColor=TEXT_DARK, alignment=TA_CENTER, spaceAfter=8),
    "part_sub":    mk("ps", fontSize=12, leading=19, textColor=TEXT_MID,
                       alignment=TA_CENTER, spaceAfter=0),
    "section":     mk("sec", fontName="Helvetica-Bold", fontSize=16, leading=21,
                       textColor=TEXT_DARK, spaceAfter=5, spaceBefore=14,
                       alignment=TA_LEFT),
    "sub":         mk("sub", fontName="Helvetica-Bold", fontSize=12, leading=17,
                       textColor=TEXT_MID, spaceAfter=4, spaceBefore=8,
                       alignment=TA_LEFT),
    "body":        mk("body", spaceAfter=7),
    "body_sm":     mk("bsm", fontSize=10, leading=15, textColor=TEXT_MID, spaceAfter=5),
    "intro":       mk("intro", fontSize=12, leading=20, textColor=TEXT_MID, spaceAfter=7),
    "label_olive": mk("lo", fontName="Helvetica-Bold", fontSize=11, leading=15,
                       textColor=OLIVE, spaceAfter=3, alignment=TA_LEFT),
    "label_coffee":mk("lc", fontName="Helvetica-Bold", fontSize=11, leading=15,
                       textColor=COFFEE, spaceAfter=3, alignment=TA_LEFT),
    "toc_title":   mk("tt", fontName="Helvetica-Bold", fontSize=12, leading=17,
                       textColor=TEXT_DARK, spaceAfter=2, alignment=TA_LEFT),
    "toc_sub":     mk("ts", fontSize=10, leading=14, textColor=TEXT_MID,
                       spaceAfter=1, alignment=TA_LEFT),
    "source":      mk("src", fontName="Helvetica-Oblique", fontSize=9, leading=12,
                       textColor=TEXT_LIGHT, alignment=TA_RIGHT, spaceAfter=0),
}

# ── FLOWABLES ─────────────────────────────────────────────────────────────────

class HRule(Flowable):
    def __init__(self, color=LINE_COLOR, t=0.5, w=None):
        Flowable.__init__(self)
        self.color = color; self.t = t; self._w = w
        self.height = t + 3
    def wrap(self, aw, ah):
        self.width = self._w or aw
        return self.width, self.height
    def draw(self):
        self.canv.setStrokeColor(self.color)
        self.canv.setLineWidth(self.t)
        self.canv.line(0, self.t/2, self.width, self.t/2)

class QuoteBlock(Flowable):
    def __init__(self, text, author, who="freud", w=None):
        Flowable.__init__(self)
        self.text = text; self.author = author; self.who = who
        self._w = w; self.pad = 14
        self.color  = OLIVE  if who == "freud" else COFFEE
        self.bg     = OLIVE_LIGHT if who == "freud" else COFFEE_LIGHT
    def wrap(self, aw, ah):
        self.w = self._w or aw
        inner = self.w - self.pad*2 - 8
        from reportlab.lib.utils import simpleSplit
        lt = simpleSplit(self.text, "Helvetica-Oblique", 11, inner)
        la = simpleSplit(self.author, "Helvetica", 8, inner)
        self.h = self.pad*2 + 18 + len(lt)*17 + 5 + len(la)*12
        return self.w, self.h
    def draw(self):
        c = self.canv
        c.setFillColor(self.bg)
        c.roundRect(0, 0, self.w, self.h, 5, fill=1, stroke=0)
        c.setFillColor(self.color)
        c.roundRect(0, 0, 5, self.h, 2, fill=1, stroke=0)
        c.setFont("Helvetica-Bold", 24)
        c.drawString(self.pad + 2, self.h - self.pad - 2, "\u201c")
        from reportlab.platypus import Paragraph
        ps_t = ParagraphStyle("qt", fontName="Helvetica-Oblique", fontSize=11,
                               leading=17, textColor=TEXT_DARK)
        ps_a = ParagraphStyle("qa", fontName="Helvetica", fontSize=8,
                               leading=12, textColor=TEXT_LIGHT, alignment=TA_RIGHT)
        inner = self.w - self.pad*2 - 8
        pt = Paragraph(self.text, ps_t)
        pa = Paragraph(self.author, ps_a)
        _, th = pt.wrap(inner, 999)
        _, ah = pa.wrap(inner, 999)
        pt.drawOn(c, self.pad + 8, self.h - self.pad - 16 - th)
        pa.drawOn(c, self.pad + 8, self.pad)

class CompareTable(Flowable):
    def __init__(self, topic, fl, ft, ll, lt, w=None):
        Flowable.__init__(self)
        self.topic = topic
        self.fl, self.ft, self.ll, self.lt = fl, ft, ll, lt
        self._w = w; self.pad = 11
    def wrap(self, aw, ah):
        self.w = self._w or aw
        col = (self.w - 14) / 2 - self.pad * 2
        from reportlab.lib.utils import simpleSplit
        lf = simpleSplit(self.fl, "Helvetica-Bold", 8, col)
        tf = simpleSplit(self.ft, "Helvetica", 10, col)
        ll = simpleSplit(self.ll, "Helvetica-Bold", 8, col)
        tl = simpleSplit(self.lt, "Helvetica", 10, col)
        self.col_h = max(len(lf)*11+4+len(tf)*15, len(ll)*11+4+len(tl)*15) + self.pad*2
        self.h = 24 + self.col_h + 6
        return self.w, self.h
    def draw(self):
        c = self.canv
        col_w = (self.w - 14) / 2
        # Header bar
        c.setFillColor(PARCHMENT)
        c.roundRect(0, self.col_h+6, self.w, 24, 4, fill=1, stroke=0)
        c.setFillColor(TEXT_MID)
        c.setFont("Helvetica-Bold", 8)
        c.drawCentredString(self.w/2, self.col_h+15, self.topic.upper())
        # Freud col
        c.setFillColor(OLIVE_LIGHT)
        c.roundRect(0, 0, col_w, self.col_h, 4, fill=1, stroke=0)
        c.setFillColor(OLIVE)
        c.roundRect(0, self.col_h-4, col_w, 4, 0, fill=1, stroke=0)
        # Lacan col
        c.setFillColor(COFFEE_LIGHT)
        c.roundRect(col_w+14, 0, col_w, self.col_h, 4, fill=1, stroke=0)
        c.setFillColor(COFFEE)
        c.roundRect(col_w+14, self.col_h-4, col_w, 4, 0, fill=1, stroke=0)
        # Col headers
        c.setFillColor(OLIVE); c.setFont("Helvetica-Bold", 10)
        c.drawCentredString(col_w/2, self.col_h-17, "FREUD")
        c.setFillColor(COFFEE)
        c.drawCentredString(col_w+14+col_w/2, self.col_h-17, "LACAN")
        # Content
        inner = col_w - self.pad*2
        from reportlab.platypus import Paragraph
        ps_lo = ParagraphStyle("l1", fontName="Helvetica-Bold", fontSize=8, leading=11, textColor=OLIVE_MID)
        ps_lc = ParagraphStyle("l2", fontName="Helvetica-Bold", fontSize=8, leading=11, textColor=COFFEE_MID)
        ps_b  = ParagraphStyle("b",  fontName="Helvetica", fontSize=10, leading=15,
                                textColor=TEXT_DARK, alignment=TA_JUSTIFY)
        for (lbl, txt, psl, x0) in [
            (self.fl, self.ft, ps_lo, self.pad),
            (self.ll, self.lt, ps_lc, col_w+14+self.pad),
        ]:
            pl = Paragraph(lbl.upper(), psl)
            pt = Paragraph(txt, ps_b)
            _, lh = pl.wrap(inner, 999)
            _, th = pt.wrap(inner, 999)
            pl.drawOn(c, x0, self.col_h - 24 - lh)
            pt.drawOn(c, x0, self.col_h - 24 - lh - th - 3)
        # VS badge
        cx = self.w/2; cy = self.col_h/2
        c.setFillColor(CREAM); c.circle(cx, cy, 11, fill=1, stroke=0)
        c.setStrokeColor(LINE_COLOR); c.setLineWidth(0.5); c.circle(cx, cy, 11, fill=0, stroke=1)
        c.setFillColor(TEXT_LIGHT); c.setFont("Helvetica-Bold", 7)
        c.drawCentredString(cx, cy-3, "VS")

class InsightBox(Flowable):
    def __init__(self, label, text, w=None):
        Flowable.__init__(self)
        self.label = label; self.text = text; self._w = w; self.pad = 12
    def wrap(self, aw, ah):
        self.w = self._w or aw
        inner = self.w - self.pad*2 - 8
        from reportlab.lib.utils import simpleSplit
        tl = simpleSplit(self.label, "Helvetica-Bold", 9, inner)
        tb = simpleSplit(self.text, "Helvetica", 10, inner)
        self.h = self.pad*2 + len(tl)*13 + 3 + len(tb)*15
        return self.w, self.h
    def draw(self):
        c = self.canv
        c.setFillColor(GOLD_LIGHT)
        c.roundRect(0, 0, self.w, self.h, 4, fill=1, stroke=0)
        c.setFillColor(GOLD)
        c.roundRect(0, 0, 4, self.h, 2, fill=1, stroke=0)
        from reportlab.platypus import Paragraph
        ps_l = ParagraphStyle("il", fontName="Helvetica-Bold", fontSize=9, leading=13, textColor=GOLD)
        ps_b = ParagraphStyle("ib", fontName="Helvetica", fontSize=10, leading=15,
                               textColor=TEXT_DARK, alignment=TA_JUSTIFY)
        inner = self.w - self.pad*2 - 8
        pl = Paragraph(self.label, ps_l)
        pb = Paragraph(self.text, ps_b)
        _, lh = pl.wrap(inner, 999)
        _, bh = pb.wrap(inner, 999)
        pl.drawOn(c, self.pad+7, self.h - self.pad - lh)
        pb.drawOn(c, self.pad+7, self.pad)

class HighlightBox(Flowable):
    def __init__(self, title, text, who="freud", w=None):
        Flowable.__init__(self)
        self.title = title; self.text = text; self._w = w; self.pad = 13
        self.color = OLIVE if who == "freud" else COFFEE
        self.bg    = OLIVE_LIGHT if who == "freud" else COFFEE_LIGHT
    def wrap(self, aw, ah):
        self.w = self._w or aw
        inner = self.w - self.pad*2
        from reportlab.lib.utils import simpleSplit
        lt = simpleSplit(self.title, "Helvetica-Bold", 10, inner)
        lb = simpleSplit(self.text, "Helvetica", 10, inner)
        self.h = self.pad*2 + len(lt)*14 + 5 + len(lb)*15
        return self.w, self.h
    def draw(self):
        c = self.canv
        c.setFillColor(self.bg)
        c.roundRect(0, 0, self.w, self.h, 4, fill=1, stroke=0)
        c.setStrokeColor(self.color); c.setLineWidth(0.8)
        c.roundRect(0, 0, self.w, self.h, 4, fill=0, stroke=1)
        from reportlab.platypus import Paragraph
        ps_t = ParagraphStyle("ht", fontName="Helvetica-Bold", fontSize=10, leading=14, textColor=self.color)
        ps_b = ParagraphStyle("hb", fontName="Helvetica", fontSize=10, leading=15,
                               textColor=TEXT_DARK, alignment=TA_JUSTIFY)
        inner = self.w - self.pad*2
        pt = Paragraph(self.title, ps_t); pb = Paragraph(self.text, ps_b)
        _, th = pt.wrap(inner, 999); _, bh = pb.wrap(inner, 999)
        pt.drawOn(c, self.pad, self.h - self.pad - th)
        pb.drawOn(c, self.pad, self.pad)

class TriGrid(Flowable):
    def __init__(self, w=None):
        Flowable.__init__(self); self._w = w
    def wrap(self, aw, ah):
        self.w = self._w or aw; self.h = 118
        return self.w, self.h
    def draw(self):
        c = self.canv; thirds = self.w / 3
        data = [
            ("REAL",       colors.HexColor("#F0E8E0"), COFFEE_DARK,
             "O impossível.", "O que não cessa de", "não se escrever.", "O trauma."),
            ("SIMBÓLICO",  OLIVE_LIGHT, OLIVE_DARK,
             "A linguagem e a lei.", "O Outro.", "Estrutura que precede", "o sujeito."),
            ("IMAGINÁRIO", PARCHMENT, colors.HexColor("#6B5B3E"),
             "As imagens.", "O Eu.", "Ilusão de unidade", "e completude."),
        ]
        for i, (lbl, bg, fg, *lines) in enumerate(data):
            x = i * thirds
            c.setFillColor(bg)
            c.roundRect(x+4, 0, thirds-8, self.h, 6, fill=1, stroke=0)
            c.setFillColor(fg)
            c.roundRect(x+4, self.h-5, thirds-8, 5, 3, fill=1, stroke=0)
            c.setFont("Helvetica-Bold", 9); c.setFillColor(fg)
            c.drawCentredString(x+thirds/2, self.h-19, lbl)
            c.setFont("Helvetica", 9); c.setFillColor(TEXT_MID)
            for j, line in enumerate(lines):
                c.drawCentredString(x+thirds/2, self.h-34-j*13, line)

# ── CALLBACKS DE PÁGINA ───────────────────────────────────────────────────────

def build_cover(c, doc):
    c.saveState()
    # Fundo principal — oliveira escura
    c.setFillColor(OLIVE_DARK)
    c.rect(0, 0, W, H, fill=1, stroke=0)
    # Faixa superior — café
    c.setFillColor(COFFEE_DARK)
    c.rect(0, H-55*mm, W, 55*mm, fill=1, stroke=0)
    # Linha de acento — sage
    c.setFillColor(OLIVE_MID)
    c.rect(0, H-57*mm, W, 3, fill=1, stroke=0)
    # Linha lateral esquerda — olive
    c.setFillColor(OLIVE)
    c.rect(18*mm, 52*mm, 2.5, H-110*mm, fill=1, stroke=0)
    # Linha lateral direita — café
    c.setFillColor(COFFEE)
    c.rect(W-20.5*mm, 52*mm, 2.5, H-110*mm, fill=1, stroke=0)
    # Eyebrow
    c.setFillColor(OLIVE_MID)
    c.setFont("Helvetica", 8)
    c.drawCentredString(W/2, H-26*mm, "GUIA INTRODUTÓRIO  ·  PSICANÁLISE")
    # Título
    c.setFillColor(CREAM)
    c.setFont("Helvetica-Bold", 40)
    c.drawCentredString(W/2, H-48*mm, "Entre Freud")
    c.setFont("Helvetica", 40)
    c.drawCentredString(W/2, H-61*mm, "e Lacan")
    # Linha separadora
    c.setStrokeColor(OLIVE_MID); c.setLineWidth(1)
    c.line(W/2-44*mm, H-68*mm, W/2+44*mm, H-68*mm)
    # Subtítulo
    c.setFillColor(CREAM_DARK)
    c.setFont("Helvetica", 12)
    c.drawCentredString(W/2, H-77*mm, "Bases epistemológicas, conceitos e diferenças clínicas")
    c.drawCentredString(W/2, H-84*mm, "a partir de Lacan: A Revolução Negada")
    # Círculos decorativos
    c.setFillColorRGB(0, 0, 0, 0)
    c.setStrokeColor(OLIVE_MID); c.setLineWidth(0.6)
    for r in [48, 33, 18]:
        c.circle(W*0.16, H*0.42, r, fill=0, stroke=1)
    c.setStrokeColor(COFFEE_MID)
    for r in [48, 33, 18]:
        c.circle(W*0.84, H*0.42, r, fill=0, stroke=1)
    c.setFillColor(OLIVE_LIGHT); c.setFont("Helvetica-Bold", 10)
    c.drawCentredString(W*0.16, H*0.42+2, "FREUD")
    c.setFillColor(COFFEE_LIGHT)
    c.drawCentredString(W*0.84, H*0.42+2, "LACAN")
    c.setFont("Helvetica", 8)
    c.setFillColor(OLIVE_MID); c.drawCentredString(W*0.16, H*0.42-12, "1856–1939")
    c.setFillColor(COFFEE_MID); c.drawCentredString(W*0.84, H*0.42-12, "1901–1981")
    # Faixa inferior
    c.setFillColor(COFFEE_DARK)
    c.rect(0, 0, W, 28*mm, fill=1, stroke=0)
    c.setFillColor(OLIVE_MID); c.setFont("Helvetica", 8)
    c.drawCentredString(W/2, 18*mm, "Baseado em: Dutra, Colares & Mezza (orgs.) — Lacan: A Revolução Negada. Editora CRV, 2021.")
    c.drawCentredString(W/2, 12*mm, "Para uso exclusivo em formação em psicanálise")
    c.restoreState()

def on_later_page(c, doc):
    c.saveState()
    c.setStrokeColor(LINE_COLOR); c.setLineWidth(0.5)
    c.line(20*mm, 18*mm, W-20*mm, 18*mm)
    c.setFillColor(TEXT_LIGHT); c.setFont("Helvetica", 8)
    c.drawString(20*mm, 13*mm, "Entre Freud e Lacan  ·  Guia Introdutório")
    c.drawRightString(W-20*mm, 13*mm, str(doc.page))
    c.restoreState()

# ── HISTÓRIA ──────────────────────────────────────────────────────────────────

def build_story():
    items = []
    def sp(n=1): return Spacer(1, n*5*mm)
    def hr(col=LINE_COLOR, t=0.5): return HRule(color=col, t=t)
    def p(txt, style="body"): return Paragraph(txt, ST[style])
    def q(text, author, who="freud"): return QuoteBlock(text, author, who=who)
    def insight(label, text): return InsightBox(label, text)
    def hl(title, text, who="freud"): return HighlightBox(title, text, who=who)
    def cmp(topic, fl, ft, ll, lt): return CompareTable(topic, fl, ft, ll, lt)

    # CAPA (desenhada pelo callback)
    items.append(PageBreak())

    # ── SUMÁRIO ──────────────────────────────────────────────────────────────
    items += [sp(2), p("Sumário", "part_title"), sp(0.5), hr(OLIVE, 1.2), sp(0.5)]
    toc = [
        ("Apresentação", "Sobre o livro-base e este guia"),
        ("Parte I — Epistemologia", "Dois paradigmas, não duas teorias"),
        ("Parte II — Inconsciente Freudiano × Lacaniano", "Do aparelho psíquico ao conceito forjado"),
        ("Parte III — Representação × Significante", "A doutrina que apaga a descoberta freudiana"),
        ("Parte IV — O Sujeito", "Do Eu central ao sujeito barrado"),
        ("Parte V — Narcisismo × Estádio do Espelho", "Energia libidinal e identificação imaginária"),
        ("Parte VI — Isso, Eu e Supereu × RSI", "A segunda tópica e o nó borromeano"),
        ("Parte VII — Neurose e Recalque", "Conflito psíquico vs. saber não-sabido"),
        ("Parte VIII — Transferência", "Da descarga libidinal ao progresso do saber"),
        ("Parte IX — Pulsão e Gozo", "Da exigência somática à substância gozante"),
        ("Referências", "Obra-base e leituras recomendadas"),
    ]
    for title, desc in toc:
        items += [p(f"<b>{title}</b>", "toc_title"), p(desc, "toc_sub"), hr(), sp(0.3)]
    items.append(PageBreak())

    # ── APRESENTAÇÃO ─────────────────────────────────────────────────────────
    items += [sp(), p("Apresentação", "part_title"), hr(OLIVE, 1.2), sp()]
    items += [
        p("Este guia é baseado no livro <i>Lacan: A Revolução Negada</i> (Editora CRV, 2021), organizado "
          "por Flávia Dutra, Karime Colares e Martín Mezza — fruto do seminário de desambiguação "
          "Freud-Lacan realizado no âmbito da APOLa (Abertura Para Outro Lacan). A proposta central "
          "do livro e deste guia é clara: temos mais a ganhar com a <i>distinção</i> entre as teorias "
          "de Freud e Lacan do que com a busca de suas semelhanças.", "intro"),
        p("O chamado 'freudolacanismo' — leitura dominante que trata Lacan como mero continuador de "
          "Freud — apaga o que há de mais revolucionário no ensino lacaniano. Cada seção deste guia "
          "apresenta um par conceitual (Freud × Lacan) demonstrando que, na maioria das vezes, não se "
          "trata de ampliação ou atualização, mas de <b>ruptura epistemológica</b>.", "intro"),
        sp(0.5),
        q("Temos mais a ganhar com a distinção entre as teorias de Freud e Lacan que com a busca de "
          "suas semelhanças. Com essa distinção pode-se atenuar os efeitos de apagamento da teoria "
          "de Lacan que o emergentismo acarreta.",
          "— Flávia Dutra, Apresentação. In: Lacan: A Revolução Negada (2021)", "freud"),
        sp()]
    items.append(PageBreak())

    # ── PARTE I — EPISTEMOLOGIA ───────────────────────────────────────────────
    items += [sp(), p("PARTE I", "part_label"), p("Bases Epistemológicas", "part_title"),
              p("Dois paradigmas, não duas teorias", "part_sub"), sp(), hr(OLIVE, 1.5), sp()]
    items += [
        p("O ponto de partida: paradigma, não teoria", "section"),
        p("A tese central de <i>Lacan: A Revolução Negada</i> é que o ensino de Lacan constitui um "
          "<b>novo paradigma</b> em psicanálise — não uma nova teoria como as de Klein ou Winnicott, "
          "mas uma ruptura de fundamentos. Martín Mezza usa a analogia da física: confundir os dois é "
          "como tratar Einstein como continuador de Newton.", "body"),
        p("A aparente aceitação de Lacan pela comunidade psicanalítica se deu via 'freudolacanismo' — "
          "operação que veste Lacan com roupas freudianas. O resultado é que a figura de Lacan foi "
          "aceita, mas seu pensamento não.", "body"),
        sp(0.5),
        q("O fundamento último de tão virulenta rejeição tem por causas a sua epistemologia e a radical "
          "descontinuidade com Freud; e a sua aceitação final depende da política articulada por Miller "
          "que toma a decisão de travesti-lo com as roupas freudianas.",
          "— Martín Mezza, Lacan: A Revolução Negada (2021)", "lacan"),
        sp(),
        p("Freud: positivismo e ciência natural", "section"),
        p("Freud formou-se na tradição positivista vienense. Seu modelo de psiquismo importa conceitos "
          "da física (energia, quantidade, descarga) e da anatomia cerebral. O <i>Projeto para uma "
          "Psicologia Científica</i> (1895) é o documento mais explícito dessa ambição. A teoria da "
          "representação, o aparelho psíquico como modelo espacial e as pulsões como exigências "
          "somáticas mantêm esse espírito mesmo nas obras tardias.", "body"),
        sp(0.5),
        hl("Modelo freudiano", "Psiquismo como aparelho de energia e representações. Influência de "
           "Schopenhauer e da física newtoniana. O psíquico tem um 'fora' e um 'dentro' delimitados.", "freud"),
        sp(),
        p("Lacan: estruturalismo e a virada linguística", "section"),
        p("Lacan bebe em fontes radicalmente distintas: Saussure, Hegel, Heidegger, Lévi-Strauss, "
          "topologia matemática. Propõe que não há realidade <i>pré-discursiva</i>: o que tomamos por "
          "'coisas' é sempre uma leitura possibilitada por uma teoria. A fórmula 'Lacan é freudiano, "
          "mas Freud não é lacaniano' — confirmada pelo próprio Lacan — capta essa assimetria.", "body"),
        sp(0.5),
        q("Lacan é freudiano, mas Freud não é lacaniano? Totalmente verdadeiro. "
          "Freud não tinha ideia do que Lacan encontrou.",
          "— Jacques Lacan, citado em Mezza. In: Lacan: A Revolução Negada (2021)", "lacan"),
        sp(),
        KeepTogether([cmp(
            "Posição epistemológica",
            "Ciência natural", "Influência do positivismo. Psiquismo como aparelho de energia e representações. Realidade pré-discursiva.",
            "Estruturalismo linguístico", "Influência de Saussure, Hegel e topologia. Não há realidade pré-discursiva. A teoria produz o objeto.")]),
        sp(0.5),
        insight("Ponto central do livro",
                "Confundir os dois paradigmas não é apenas erro teórico — tem consequências clínicas "
                "diretas. A escolha entre operar com o modelo freudiano ou com o lacaniano define a "
                "escuta, a intervenção e a direção do tratamento."),
    ]
    items.append(PageBreak())

    # ── PARTE II — INCONSCIENTE ───────────────────────────────────────────────
    items += [sp(), p("PARTE II", "part_label"), p("Inconsciente Freudiano × Lacaniano", "part_title"),
              p("Do aparelho psíquico ao conceito forjado", "part_sub"), sp(), hr(COFFEE, 1.5), sp()]
    items += [
        p("O inconsciente em Freud: conteúdo e aparelho", "section"),
        p("Na primeira tópica, o inconsciente é um sistema do aparelho psíquico composto por "
          "conteúdos recalcados — representações das pulsões regidas pelo processo primário (condensação, "
          "deslocamento, atemporalidade). Na segunda tópica, o Isso passa a desempenhar esse papel. "
          "Em ambos os casos, o modelo é espacial: o inconsciente está nas 'profundezas', e o analista "
          "busca seus conteúdos como quem vasculha escombros.", "body"),
        sp(0.5),
        q("O Isso corresponde a um continente fechado que abarca uma série de coisas, feito um caldeirão "
          "cheio de conteúdos. É o mais profundo do ser.",
          "— Leitura crítica de Flávia Dutra sobre o modelo freudiano. In: Lacan: A Revolução Negada (2021)", "freud"),
        sp(),
        p("O inconsciente em Lacan: conceito, não substância", "section"),
        p("Para Lacan, o inconsciente é um <b>conceito</b> forjado — não descreve uma realidade "
          "preexistente. É estruturado como uma linguagem: não tem origem espacial nem conteúdo "
          "guardado. Opera na superfície da fala, nos equívocos, nos tropeços e nos intervalos entre "
          "significantes.", "body"),
        sp(0.5),
        q("O Inconsciente é um conceito forjado sobre o rastro do que opera para constituir o sujeito. "
          "É toda a estrutura da linguagem o que a experiência psicanalítica descobre no inconsciente.",
          "— Jacques Lacan, Seminário XI (1964), citado em Dutra. In: Lacan: A Revolução Negada (2021)", "lacan"),
        sp(),
        KeepTogether([cmp(
            "O Inconsciente",
            "Sistema / conteúdo", "Representações recalcadas. Processo primário. Localizado nas 'profundezas' do aparelho. Conteúdo a ser descoberto.",
            "Estrutura / conceito", "Estruturado como linguagem. Sem profundidade espacial. Opera nos intervalos da cadeia significante.")]),
        sp(0.5),
        insight("Implicação clínica",
                "Se o inconsciente é conteúdo a ser descoberto (Freud), o analista busca 'o que está "
                "por baixo'. Se é estrutura que opera (Lacan), o analista escuta o que emerge nos "
                "equívocos — sem pressupor algo escondido a ser encontrado."),
    ]
    items.append(PageBreak())

    # ── PARTE III — REPRESENTAÇÃO × SIGNIFICANTE ──────────────────────────────
    items += [sp(), p("PARTE III", "part_label"), p("Representação × Significante", "part_title"),
              p("A teoria que apaga a descoberta freudiana", "part_sub"), sp(), hr(OLIVE, 1.5), sp()]
    items += [
        p("A representação em Freud", "section"),
        p("A teoria freudiana da representação (<i>Vorstellung</i>) tem raízes em Schopenhauer. Em Freud, "
          "representações-coisa (inconscientes) se vinculam a representações-palavra (pré-conscientes). "
          "O modelo pressupõe um 'real concreto' fora da linguagem. Para Martín Mezza, paradoxalmente, "
          "é essa teoria que faz Freud apagar sua própria descoberta: ao biologizar o inconsciente e "
          "pressupor uma realidade pré-linguística, recua do que havia encontrado.", "body"),
        sp(0.5),
        q("A doutrina da representação tem um papel destacadíssimo em desconhecer as incidências das "
          "relações simbólicas no homem e, consequentemente, em levar a descoberta psicanalítica "
          "ao esquecimento e a experiência, à ruína, ao fracasso.",
          "— Martín Mezza, Representação × Significante. In: Lacan: A Revolução Negada (2021)", "freud"),
        sp(),
        p("O significante em Lacan", "section"),
        p("O significante lacaniano é 'vazio' e 'abstrato': não precisa de um real concreto ao qual se "
          "referir. Define-se por oposição a outros significantes. O sujeito é efeito da cadeia — "
          "'Isso fala, isso pensa' sem um Eu, sem aparelho psíquico como representação do mundo.", "body"),
        sp(0.5),
        q("Meu ensino é simplesmente a linguagem, absolutamente nenhuma outra coisa. "
          "No início, no meio e no fim — não há outra coisa mais que a linguagem.",
          "— Jacques Lacan, citado em Mezza. In: Lacan: A Revolução Negada (2021)", "lacan"),
        sp(),
        KeepTogether([cmp(
            "Representação vs. Significante",
            "Representação (Vorstellung)", "Carregada de real concreto. Liga-se a objetos do mundo exterior. Inconsciente como representações recalcadas.",
            "Significante", "Abstrato, sem referência a um real concreto. Define-se por oposição. Sujeito como efeito da cadeia.")]),
        sp(0.5),
        insight("Por que essa diferença importa",
                "Confundir significante com representação é um dos principais obstáculos para "
                "compreender Lacan. Se o analista opera com representações, busca 'o que está por trás'. "
                "Se opera com significantes, escuta as relações entre elementos."),
    ]
    items.append(PageBreak())

    # ── PARTE IV — SUJEITO ────────────────────────────────────────────────────
    items += [sp(), p("PARTE IV", "part_label"), p("O Sujeito", "part_title"),
              p("Do Eu central ao sujeito barrado", "part_sub"), sp(), hr(COFFEE, 1.5), sp()]
    items += [
        p("O Eu em Freud: instância mediadora e autônoma", "section"),
        p("Na segunda tópica, o Eu surge como parte do Isso modificada pelo mundo exterior. Controla a "
          "motilidade, exerce a censura e realiza o recalque. A psicanálise pós-freudiana (Anna Freud, "
          "escola americana) levou essa linha ao extremo: toda análise conduz ao 'reforço do Eu'. "
          "Lacan critica esse modelo como cumplicidade com a 'ilusão do homem moderno'.", "body"),
        sp(0.5),
        q("O homem moderno pensa que tudo que aconteceu no universo foi feito para convergir para essa "
          "coisa que pensa, criação da vida, ser precioso, único, cume das criaturas, que é ele mesmo.",
          "— Jacques Lacan, Seminário I (1953-54), citado em Colares. In: Lacan: A Revolução Negada (2021)", "freud"),
        sp(),
        p("O sujeito em Lacan: efeito do significante", "section"),
        p("Lacan propõe que o sujeito deve ser concebido como <b>efeito do significante</b> — não é "
          "agente, não é o Eu, não preexiste à linguagem. Flávia Dutra mostra que a equivalência "
          "moderna entre sujeito, agente e Eu (o 'quiasma da agência') é exatamente o que precisa "
          "ser subvertido. O sujeito lacaniano está sempre 'em imisção de Outridade'.", "body"),
        sp(0.5),
        q("O sujeito está descentrado com relação ao indivíduo. Um fenômeno inconsciente ocorre sempre "
          "entre dois sujeitos. Não há o si mesmo; não há autonomia.",
          "— Jacques Lacan, Seminário II (1954-55), citado em Colares. In: Lacan: A Revolução Negada (2021)", "lacan"),
        sp(),
        KeepTogether([cmp(
            "O Sujeito / Eu",
            "Eu central e autônomo", "Instância de mediação com capacidade de recalque, censura e decisão. Pode ser fortalecido pela análise.",
            "Sujeito barrado ($)", "Efeito do significante. Sem autonomia, sem centro. Aparece nos intervalos. Em imisção de Outridade.")]),
        sp(0.5),
        insight("Consequência clínica",
                "Fortalecer o Eu (direção pós-freudiana) é, para Lacan, reforçar uma alienação "
                "fundamental. A análise lacaniana não visa expandir o território consciente — visa "
                "uma outra relação do sujeito com o Outro e com seu gozo."),
    ]
    items.append(PageBreak())

    # ── PARTE V — NARCISISMO × ESPELHO ────────────────────────────────────────
    items += [sp(), p("PARTE V", "part_label"), p("Narcisismo × Estádio do Espelho", "part_title"),
              p("Energia libidinal e identificação imaginária", "part_sub"), sp(), hr(OLIVE, 1.5), sp()]
    items += [
        p("O narcisismo em Freud", "section"),
        p("Em <i>Introdução ao Narcisismo</i> (1914), Freud propõe o Eu como primeiro objeto libidinal. "
          "O desenvolvimento normal iria do autoerotismo ao narcisismo e ao amor objetal. Karime Colares "
          "destaca os três pilares do modelo: energia libidinal como força quantitativa, distinção "
          "interior/exterior do aparelho, e o Eu como instância autônoma.", "body"),
        sp(0.5),
        hl("Modelo energético freudiano", "A libido é energia da função sexual que investe o Eu (narcisismo) "
           "ou objetos externos (amor objetal). O Eu é o reservatório libidinal primário.", "freud"),
        sp(),
        p("O estádio do espelho em Lacan", "section"),
        p("O estádio do espelho (1936/1949) rompe com o narcisismo freudiano. Para Lacan, o Eu não é "
          "instância energética interna: constitui-se pela identificação com uma imagem <i>exterior</i>. "
          "A criança se reconhece no espelho antes de ter controle motor — o Eu nasce fora, no Outro "
          "especular. Isso torna impossível qualquer 'reforço do Eu' como meta analítica.", "body"),
        sp(0.5),
        q("Um eu é sempre um eu, por mais aperfeiçoado que seja. Presentifica uma função imaginária, "
          "até mesmo o eu do analista. Não seria possível aspirar a um 'reforço do eu'.",
          "— Jacques Lacan, Seminário I (1953-54), citado em Colares. In: Lacan: A Revolução Negada (2021)", "lacan"),
        sp(),
        KeepTogether([cmp(
            "Narcisismo / Estádio do Espelho",
            "Narcisismo (Freud)", "Eu como primeiro objeto libidinal. Libido como energia quantificável que investe o Eu ou objetos externos.",
            "Estádio do espelho (Lacan)", "Eu como identificação imaginária com imagem exterior. Constitui-se fora, no Outro. Sem substância energética.")]),
    ]
    items.append(PageBreak())

    # ── PARTE VI — ISSO/EU/SUPEREU × RSI ─────────────────────────────────────
    items += [sp(), p("PARTE VI", "part_label"), p("Isso, Eu e Supereu × RSI", "part_title"),
              p("A segunda tópica e o nó borromeano", "part_sub"), sp(), hr(COFFEE, 1.5), sp()]
    items += [
        p("A segunda tópica freudiana e seus limites", "section"),
        p("Em sua última conferência pública (Caracas, 1980), Lacan critica diretamente a segunda tópica "
          "freudiana: é 'malfeita', um 'arremedo'. O saco flácido que representa o Isso implica pulsões "
          "como esferas a serem expulsas pelos orifícios do corpo — 'que ideia absurda', diz Lacan. "
          "Os problemas teóricos derivam de sua base energética e espacial.", "body"),
        sp(0.5),
        q("É preciso dizê-lo: o que Freud desenhou com sua tópica, chamada segunda, é malfeito. "
          "Que ideia absurda esboçar isso assim! Digamos que não é o que Freud fez de melhor.",
          "— Jacques Lacan, Conferência de Caracas (1980), citado em Colares. In: Lacan: A Revolução Negada (2021)", "lacan"),
        sp(),
        p("RSI: Real, Simbólico e Imaginário", "section"),
        p("Lacan propõe seus próprios 'três' como uma topologia — o nó borromeano: três argolas que se "
          "sustentam mutuamente, de modo que soltar qualquer uma desfaz o conjunto. Não são regiões do "
          "psiquismo, mas <i>registros</i> — modos de abordagem da experiência que não existem separados.", "body"),
        sp(0.5), TriGrid(), sp(),
        p("O <b>Simbólico</b> é o registro da linguagem, da lei e do Outro com maiúscula — precede o "
          "sujeito. O <b>Imaginário</b> é o registro das imagens, do Eu e das identificações. O "
          "<b>Real</b> não é a realidade (sempre simbolizada): é o que <i>resiste</i> à simbolização, "
          "o impossível, o que retorna sempre ao mesmo lugar.", "body"),
        sp(0.5),
        KeepTogether([cmp(
            "Segunda tópica / RSI",
            "Isso, Eu e Supereu", "Instâncias espaciais com base energética. O Isso como caldeirão de pulsões. Três partes de uma esfera fechada.",
            "Real, Simbólico, Imaginário", "Três registros topológicos. Nó borromeano. Não são regiões: são modos de relação com a linguagem e o gozo.")]),
        sp(0.5),
        insight("Na clínica",
                "Perguntar-se em qual registro predomina o material do paciente — imaginário "
                "(rivalidade, imagem), simbólico (posição, nome, lei) ou real (trauma que não se narra, "
                "sintoma que não cede) — orienta o tipo de intervenção possível."),
    ]
    items.append(PageBreak())

    # ── PARTE VII — NEUROSE E RECALQUE ────────────────────────────────────────
    items += [sp(), p("PARTE VII", "part_label"), p("Neurose e Recalque", "part_title"),
              p("Conflito psíquico vs. saber não-sabido", "part_sub"), sp(), hr(OLIVE, 1.5), sp()]
    items += [
        p("A neurose em Freud: conflito e anatomia", "section"),
        p("Para Freud, todas as perturbações neuróticas têm etiologia mista: pulsões hiperintensas "
          "refratárias ao domínio do Eu, ou traumas prematuros que o Eu imaturo não pode dominar. "
          "O conflito psíquico é o critério central. Mezza aponta como 'a anatomia é o destino' funciona "
          "em Freud como a rocha contra a qual colidiu sua descoberta.", "body"),
        sp(0.5),
        q("A anatomia é o destino. Essa foi a rocha contra a qual Freud colidiu a sua descoberta. "
          "A noção de castração funcionou como a dobradiça que permitiu fechar a porta para aquilo "
          "que apontava o umbigo do sonho.",
          "— Martín Mezza, Neurose em Freud e em Lacan. In: Lacan: A Revolução Negada (2021)", "freud"),
        sp(),
        p("O recalque em Freud e o saber não-sabido em Lacan", "section"),
        p("Mariana Latorre percorre a história do conceito de recalque (<i>Verdrängung</i>) — emprestado "
          "de Herbart via Meynert — e mostra como Lacan o relê. Para Freud, o recalque expulsa "
          "representações da consciência; elas retornam como sintoma. Lacan transforma o conceito: "
          "não é força reprimida, mas <b>saber não-sabido</b> — funcionamento significante acéfalo, "
          "sem agente, sem intenção.", "body"),
        sp(0.5),
        q("A imisção de Outridade é o mais característico da estrutura da linguagem para a psicanálise. "
          "O inconsciente não é aquilo que está escondido: é aquilo que é do sujeito e não é do sujeito.",
          "— Jacques Lacan, citado em Latorre. In: Lacan: A Revolução Negada (2021)", "lacan"),
        sp(),
        KeepTogether([cmp(
            "Recalque / Saber não-sabido",
            "Recalque (Freud)", "Mecanismo de expulsão de representações da consciência. Conteúdo que retorna como sintoma. Base energética.",
            "Saber não-sabido (Lacan)", "Funcionamento significante sem agente. Não é força reprimida: é estrutura que opera acefalmente.")]),
    ]
    items.append(PageBreak())

    # ── PARTE VIII — TRANSFERÊNCIA ────────────────────────────────────────────
    items += [sp(), p("PARTE VIII", "part_label"), p("Transferência", "part_title"),
              p("Da descarga libidinal ao progresso do saber", "part_sub"), sp(), hr(COFFEE, 1.5), sp()]
    items += [
        p("A transferência em Freud: libido e resistência", "section"),
        p("A transferência em Freud está ligada à neutralidade do analista e à resistência do paciente. "
          "O modelo importa da física newtoniana energia e matéria: a libido catexiza representações e "
          "busca descarga. O analista funciona como tela em branco sobre a qual o paciente projeta "
          "padrões afetivos antigos. A transferência é motor e obstáculo do tratamento.", "body"),
        sp(0.5),
        q("Todo ser humano adquire uma determinada especificidade para o exercício de sua vida amorosa. "
          "Isso resulta num clichê que se repete de maneira regular na trajetória da vida.",
          "— Sigmund Freud, citado em Carrere. In: Lacan: A Revolução Negada (2021)", "freud"),
        sp(),
        p("A transferência em Lacan: sujeito suposto saber", "section"),
        p("Lacan desloca o conceito: a transferência não é relação entre duas pessoas nem fenômeno "
          "de descarga libidinal. É a relação do sujeito com o <b>sujeito suposto saber</b> — posição "
          "simbólica que o analista ocupa. O fim de análise implica a destituição desse lugar: o "
          "paciente descobre que o saber supostamente ali não existia.", "body"),
        sp(0.5),
        q("A noção de transferência se manteve praticamente inalterada na psicanálise hegemônica. "
          "O entendimento de transferência como vínculo afetivo está em concordância com Freud, "
          "mas não com Lacan.",
          "— Pedro Carrere, A noção de transferência. In: Lacan: A Revolução Negada (2021)", "lacan"),
        sp(),
        KeepTogether([cmp(
            "Transferência",
            "Descarga libidinal (Freud)", "Repetição de clichês afetivos. Motor e resistência do tratamento. Analista como tela neutra.",
            "Sujeito suposto saber (Lacan)", "Posição simbólica. O analista ocupa um lugar no discurso. Fim de análise = destituição desse lugar.")]),
    ]
    items.append(PageBreak())

    # ── PARTE IX — PULSÃO E GOZO ──────────────────────────────────────────────
    items += [sp(), p("PARTE IX", "part_label"), p("Pulsão e Gozo", "part_title"),
              p("Da exigência somática à substância gozante", "part_sub"), sp(), hr(OLIVE, 1.5), sp()]
    items += [
        p("A pulsão em Freud: exigência do corpo", "section"),
        p("Freud define a pulsão (Trieb) como exigência de trabalho imposta ao psiquismo pelo organismo "
          "— com fonte somática, alvo (satisfação), impulso e objeto variável. O objeto é sempre "
          "substituto de um objeto primordialmente perdido.", "body"),
        sp(0.5),
        hl("Pulsão freudiana",
           "Vier aspectos: fonte (somática), impulso (Drang), alvo (satisfação), objeto (variável). "
           "A pulsão vem do corpo e demanda descarga.", "freud"),
        sp(),
        p("A pulsão em Lacan: convocação da linguagem ao corpo", "section"),
        p("O caminho de Lacan com a pulsão é <i>inverso</i> ao de Freud: o que em Freud era uma "
          "exigência do somático ao psíquico, em Lacan é uma convocação da linguagem ao corpo. "
          "A pulsão é efeito de 'um dizer que há no Outro' — como um eco que bate no corpo e volta. "
          "O alvo não é a satisfação, mas o <i>trajeto de ida e volta</i> em torno do objeto <i>a</i>.", "body"),
        sp(0.5),
        q("O caminho de Lacan com a pulsão é inverso ao de Freud: o que em Freud era uma exigência "
          "do somático ao psíquico, em Lacan se coloca como uma convocação da linguagem ao corpo. "
          "O que para Freud vem do corpo, para Lacan vem da linguagem.",
          "— Flávia Dutra, Pulsão e Gozo. In: Lacan: A Revolução Negada (2021)", "lacan"),
        sp(),
        p("O gozo: um conceito novo", "section"),
        p("Flávia Dutra é enfática: gozo não é equivalente lacaniano da satisfação pulsional freudiana. "
          "É um <b>conceito novo</b>, elaborado com Hegel, Descartes e Aristóteles — não com Freud. "
          "O gozo é uma <i>substância gozante</i> (ousia aristotélica): não pode ser atribuído a um "
          "sujeito, não admite mais ou menos, não tem utilidade. É sempre do Outro, nunca de alguém. "
          "'Isso goza' — não o indivíduo.", "body"),
        sp(0.5),
        q("Gozo não substitui pulsão, não se coloca numa relação de exclusão com a pulsão. "
          "Gozo é um conceito novo. E Lacan, em sua elaboração, dialoga com Hegel, Descartes, "
          "Aristóteles e Marx, não com Freud.",
          "— Flávia Dutra, Pulsão e Gozo. In: Lacan: A Revolução Negada (2021)", "lacan"),
        sp(),
        KeepTogether([cmp(
            "Pulsão / Gozo",
            "Pulsão freudiana", "Exigência do somático ao psíquico. Fonte biológica, alvo de satisfação, objeto variável. Vem do corpo.",
            "Pulsão + Gozo lacanianos", "Convocação da linguagem ao corpo. Circuito em torno do objeto a. Gozo: substância gozante, nunca de ninguém.")]),
        sp(0.5),
        insight("A direção do tratamento",
                "Se o gozo é reduzido à satisfação pulsional, a análise visa 'fazer as pazes com o "
                "gozo'. Para Lacan, o gozo é da ordem do impossível e do Outro — não pode ser "
                "apropriado pelo sujeito. Isso muda radicalmente a meta do tratamento."),
    ]
    items.append(PageBreak())

    # ── REFERÊNCIAS ───────────────────────────────────────────────────────────
    items += [sp(), p("Referências Fundamentais", "part_title"), hr(LINE_COLOR, 1), sp()]
    items += [p("Obra-base deste guia", "sub"),
        p("<b>DUTRA, F.; COLARES, K.; MEZZA, M. (orgs.)</b> <i>Lacan: A Revolução Negada.</i> "
          "Curitiba: Editora CRV, 2021. ISBN 978-65-251-1529-0.", "body_sm"),
        p("Obra coletiva com artigos de Flávia Dutra, Karime Colares, Martín Mezza, Alfredo "
          "Eidelsztein, Carina Rodriguez Sciutto, Haydée Montesano, Mariana Latorre e Pedro Carrere.", "body_sm"),
        sp(0.5)]

    refs_freud = [
        ("A Interpretação dos Sonhos (1900)", "Primeira tópica, sonho, processo primário."),
        ("Introdução ao Narcisismo (1914)", "Eu como objeto libidinal primário."),
        ("O Recalque (1915)", "Pilar do edifício psicanalítico."),
        ("O Eu e o Id (1923)", "Segunda tópica: Isso, Eu e Supereu."),
        ("Inibição, Sintoma e Angústia (1926)", "Conflito psíquico, sintoma e angústia."),
    ]
    refs_lacan = [
        ("O Estádio do Espelho (1949)", "Formação do Eu pela identificação imaginária. In: Escritos."),
        ("Função e Campo da Fala e da Linguagem (1953)", "A virada linguística — 'Discurso de Roma'."),
        ("A Direção do Tratamento (1958)", "Técnica, transferência e posição do analista."),
        ("Escritos (1966)", "Coletânea fundamental."),
        ("Seminário XI — Os Quatro Conceitos (1964)", "Inconsciente, repetição, transferência, pulsão."),
        ("Seminário XX — Encore (1972-73)", "Gozo, Real e os limites do simbólico."),
    ]
    items += [p("Freud — textos essenciais", "sub")]
    for title, desc in refs_freud:
        items += [p(f"<b>{title}</b>", "label_olive"), p(desc, "body_sm")]
    items += [sp(0.5), p("Lacan — textos essenciais", "sub")]
    for title, desc in refs_lacan:
        items += [p(f"<b>{title}</b>", "label_coffee"), p(desc, "body_sm")]

    items += [sp(2), hr(LINE_COLOR), sp(0.5),
        p("Este guia foi elaborado a partir de <i>Lacan: A Revolução Negada</i> (CRV, 2021). "
          "Trechos foram parafraseados para fins educativos, respeitando os direitos autorais. "
          "Para leitura aprofundada, adquira o livro original.", "body_sm")]
    return items

# ── BUILD ─────────────────────────────────────────────────────────────────────
OUTPUT = "/home/claude/entre_freud_e_lacan_paleta_olive.pdf"
doc = SimpleDocTemplate(
    OUTPUT, pagesize=A4,
    leftMargin=20*mm, rightMargin=20*mm, topMargin=22*mm, bottomMargin=25*mm,
    title="Entre Freud e Lacan",
    author="Baseado em: Lacan: A Revolução Negada (2021)",
)
doc.build(build_story(), onFirstPage=build_cover, onLaterPages=on_later_page)
print(f"Gerado: {OUTPUT}")
print(f"Tamanho: {os.path.getsize(OUTPUT):,} bytes")
