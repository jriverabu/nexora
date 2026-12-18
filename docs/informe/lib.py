# -*- coding: utf-8 -*-
"""Formal report layout (APA 7 look): Times New Roman, plain tables with horizontal rules, numbered captions."""
from reportlab.lib.pagesizes import LETTER
from reportlab.lib.units import mm
from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.enums import TA_LEFT, TA_CENTER
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (BaseDocTemplate, PageTemplate, Frame, Paragraph, Spacer, PageBreak, Table, TableStyle,
                                Flowable, KeepTogether, NextPageTemplate, CondPageBreak, Image, KeepInFrame)
from reportlab.platypus.tableofcontents import TableOfContents

F = "C:/Windows/Fonts/"
pdfmetrics.registerFont(TTFont("Body", F + "times.ttf"))
pdfmetrics.registerFont(TTFont("Body-B", F + "timesbd.ttf"))
pdfmetrics.registerFont(TTFont("Body-I", F + "timesi.ttf"))
pdfmetrics.registerFont(TTFont("Body-BI", F + "timesbi.ttf"))
pdfmetrics.registerFontFamily("Body", normal="Body", bold="Body-B", italic="Body-I", boldItalic="Body-BI")
pdfmetrics.registerFont(TTFont("UI", F + "arial.ttf"))
pdfmetrics.registerFont(TTFont("UI-B", F + "arialbd.ttf"))
pdfmetrics.registerFont(TTFont("UI-I", F + "ariali.ttf"))
pdfmetrics.registerFont(TTFont("Mono", F + "consola.ttf"))
pdfmetrics.registerFontFamily("Mono", normal="Mono", bold="Mono", italic="Mono", boldItalic="Mono")

INK = colors.HexColor("#111111")
SOFT = colors.HexColor("#444444")
FAINT = colors.HexColor("#8A8A8A")
RULE = colors.HexColor("#BDBDBD")
PAPER = colors.HexColor("#F2F2F2")
ACCENT = colors.HexColor("#1F3A5F")
SLATE = colors.HexColor("#4A6E8E")
MOSS = colors.HexColor("#6F8577")
SAND = colors.HexColor("#E5E5E5")
GOLD = colors.HexColor("#8C8C8C")

PAGE_W, PAGE_H = LETTER
LM = RM = TM = BM = 25.4 * mm
CW = PAGE_W - LM - RM

S = {}
S["body"] = ParagraphStyle("body", fontName="Body", fontSize=11.5, leading=17, textColor=INK, alignment=TA_LEFT,
                           firstLineIndent=12.7 * mm, spaceAfter=0)
S["body0"] = ParagraphStyle("body0", parent=S["body"], firstLineIndent=0)
S["h1"] = ParagraphStyle("h1", fontName="Body-B", fontSize=13, leading=17, alignment=TA_CENTER, spaceBefore=14, spaceAfter=10, textColor=INK, keepWithNext=1)
S["h2"] = ParagraphStyle("h2", fontName="Body-B", fontSize=12, leading=16, alignment=TA_LEFT, spaceBefore=12, spaceAfter=6, textColor=INK, keepWithNext=1)
S["h3"] = ParagraphStyle("h3", fontName="Body-BI", fontSize=11.5, leading=16, alignment=TA_LEFT, spaceBefore=8, spaceAfter=4, textColor=INK, keepWithNext=1)
S["cap1"] = ParagraphStyle("cap1", fontName="Body-B", fontSize=11, leading=14, spaceBefore=10, spaceAfter=0, keepWithNext=1)
S["cap2"] = ParagraphStyle("cap2", fontName="Body-I", fontSize=11, leading=14, spaceAfter=4, keepWithNext=1)
S["note"] = ParagraphStyle("note", fontName="Body", fontSize=9.6, leading=12.4, spaceBefore=3, spaceAfter=12, textColor=INK)
S["cell"] = ParagraphStyle("cell", fontName="Body", fontSize=9.8, leading=12.2, textColor=INK)
S["cellh"] = ParagraphStyle("cellh", parent=S["cell"], fontName="Body-B")
S["bul"] = ParagraphStyle("bul", parent=S["body0"], leftIndent=18, bulletIndent=6, spaceAfter=2)
S["ref"] = ParagraphStyle("ref", fontName="Body", fontSize=11, leading=15, leftIndent=12.7 * mm, firstLineIndent=-12.7 * mm, spaceAfter=7, textColor=INK)
S["mono"] = ParagraphStyle("mono", fontName="Mono", fontSize=8.6, leading=11.5, textColor=INK)
S["toc0"] = ParagraphStyle("toc0", fontName="Body-B", fontSize=11, leading=16, spaceBefore=4)
S["toc1"] = ParagraphStyle("toc1", fontName="Body", fontSize=10.6, leading=14.4, leftIndent=14)
S["toc2"] = ParagraphStyle("toc2", fontName="Body", fontSize=10.2, leading=13.6, leftIndent=30)
S["lof"] = ParagraphStyle("lof", fontName="Body", fontSize=10.2, leading=12.8)
S["center"] = ParagraphStyle("center", fontName="Body", fontSize=12, leading=18, alignment=TA_CENTER)

REG = {}   # label -> "Tabla N" / "Figura N"
_count = {"t": 0, "f": 0}


def reset_counters():
    _count["t"] = 0
    _count["f"] = 0


def P(text, style="body"):
    return Paragraph(text, S[style])


def B(items):
    return [Paragraph(t, S["bul"], bulletText="•") for t in items]


def ref(label):
    return REG.get(label, "Tabla ?")


class Mark(Flowable):
    """Zero-size flowable that registers a TOC / list entry."""
    def __init__(self, level, text):
        super().__init__(); self.toc_level, self.toc_text = level, text; self.keepWithNext = 1

    def wrap(self, aw, ah):
        return 0, 0

    def draw(self):
        pass


def H(text, level=0):
    """level 0 = numbered section, 1 = subsection, 2 = sub-subsection."""
    st = {0: "h1", 1: "h2", 2: "h3"}[level]
    out = []
    if level == 0:
        out.append(CondPageBreak(60 * mm))
    out += [Paragraph(text, S[st]), Mark(level, text)]
    return out


def table(rows, widths, title, label, note=None, align=None):
    """APA-style table: number and title above, horizontal rules only, optional note below."""
    _count["t"] += 1
    n = _count["t"]
    REG[label] = f"Tabla {n}"
    data = []
    for i, r in enumerate(rows):
        data.append([Paragraph(str(c), S["cellh"] if i == 0 else S["cell"]) if isinstance(c, str) else c for c in r])
    t = Table(data, colWidths=widths, repeatRows=1)
    t.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "TOP"), ("LEFTPADDING", (0, 0), (-1, -1), 4), ("RIGHTPADDING", (0, 0), (-1, -1), 4),
                           ("TOPPADDING", (0, 0), (-1, -1), 2.6), ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
                           ("LINEABOVE", (0, 0), (-1, 0), 1, INK), ("LINEBELOW", (0, 0), (-1, 0), 0.6, INK),
                           ("LINEBELOW", (0, -1), (-1, -1), 1, INK)]))
    out = [Paragraph(f"Tabla {n}", S["cap1"]), Paragraph(title, S["cap2"]), Mark(5, f"Tabla {n}. {title}"), t]
    out.append(Paragraph(f"<i>Nota.</i> {note}", S["note"]) if note else Spacer(1, 12))
    return out


def figure(flow, title, label, note=None):
    _count["f"] += 1
    n = _count["f"]
    REG[label] = f"Figura {n}"
    out = [Paragraph(f"Figura {n}", S["cap1"]), Paragraph(title, S["cap2"]), Mark(6, f"Figura {n}. {title}"), flow]
    out.append(Paragraph(f"<i>Nota.</i> {note}", S["note"]) if note else Spacer(1, 12))
    return out


# ------------------------------------------------------------------ diagram primitives (used by dg.py)
def _box(c, x, y, w, h, fill, stroke=None, r=3, lw=0.8):
    c.setFillColor(fill); c.setStrokeColor(stroke or fill); c.setLineWidth(lw)
    c.roundRect(x, y, w, h, r, fill=1, stroke=1 if stroke else 0)


def _txt(c, x, y, s, font="UI", size=8, color=INK, align="c"):
    c.setFillColor(color); c.setFont(font, size)
    {"c": c.drawCentredString, "l": c.drawString, "r": c.drawRightString}[align](x, y, s)


def _arrow(c, x1, y1, x2, y2, color=SOFT, lw=0.9, head=4.2):
    import math
    c.setStrokeColor(color); c.setFillColor(color); c.setLineWidth(lw)
    c.line(x1, y1, x2, y2)
    a = math.atan2(y2 - y1, x2 - x1)
    p = c.beginPath(); p.moveTo(x2, y2)
    p.lineTo(x2 - head * math.cos(a - 0.45), y2 - head * math.sin(a - 0.45))
    p.lineTo(x2 - head * math.cos(a + 0.45), y2 - head * math.sin(a + 0.45))
    p.close(); c.drawPath(p, fill=1, stroke=0)


class Diagram(Flowable):
    def __init__(self, h, fn, width=None):
        super().__init__(); self.h, self.fn, self.w = h, fn, width

    def wrap(self, aw, ah):
        self.width = self.w or aw
        return self.width, self.h

    def draw(self):
        self.fn(self.canv, self.width, self.h)


class Listing(TableOfContents):
    """Table of contents or list of tables / figures, filtered by entry level."""
    def __init__(self, levels, style):
        super().__init__()
        self.keep = levels
        self.levelStyles = [style] if len(levels) == 1 else [S["toc0"], S["toc1"], S["toc2"]]
        self.dotsMinLevel = 0

    def notify(self, kind, stuff):
        if kind == "TOCEntry" and stuff[0] in self.keep:
            lvl = stuff[0] if len(self.keep) > 1 else 0
            super().notify(kind, (lvl, stuff[1], stuff[2]))


class Doc(BaseDocTemplate):
    def __init__(self, path, **kw):
        super().__init__(path, pagesize=LETTER, leftMargin=LM, rightMargin=RM, topMargin=TM, bottomMargin=BM,
                         title="Nexora: plataforma de cotización de productos paramétricos. Informe técnico",
                         author="Computación Gráfica 2026-2S", subject="Informe técnico del proyecto Nexora", **kw)
        fr = Frame(LM, BM, CW, PAGE_H - TM - BM, id="f", leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0)
        self.addPageTemplates([PageTemplate(id="cover", frames=[fr]), PageTemplate(id="body", frames=[fr], onPage=self._num)])

    def _num(self, c, d):
        c.saveState(); c.setFont("Body", 11); c.setFillColor(INK)
        c.drawRightString(PAGE_W - RM, PAGE_H - 15 * mm, str(d.page)); c.restoreState()

    def afterFlowable(self, fl):
        if hasattr(fl, "toc_level"):
            self.notify("TOCEntry", (fl.toc_level, fl.toc_text, self.page))
