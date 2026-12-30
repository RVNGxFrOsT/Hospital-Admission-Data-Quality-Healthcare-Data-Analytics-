"""Layout helpers for the PDF report (reportlab): fonts, styles, page furniture, tables, figures, callouts."""
from pathlib import Path
import io
from PIL import Image as PILImage
from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT, TA_CENTER, TA_RIGHT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas
from reportlab.platypus import (BaseDocTemplate, PageTemplate, Frame, Paragraph, Spacer, Image, Table, TableStyle,
                                KeepTogether, NextPageTemplate, PageBreak, Preformatted, CondPageBreak)
from reportlab.platypus.tableofcontents import TableOfContents

ROOT = Path(__file__).resolve().parents[1]
VIS = ROOT / "visuals"
CACHE = Path("/tmp/report_img"); CACHE.mkdir(exist_ok=True)

NAVY, TEAL, AMBER, CORAL = (colors.HexColor(c) for c in ("#14507A", "#1B998B", "#E9A23B", "#D1495B"))
SKY, SLATE, INK, LIGHT, PALE = (colors.HexColor(c) for c in ("#7FB7D9", "#5B6770", "#1F2933", "#C9D1D9", "#F3F7FA"))

FD = "/usr/share/fonts/truetype/crosextra/"
pdfmetrics.registerFont(TTFont("Body", FD + "Carlito-Regular.ttf")); pdfmetrics.registerFont(TTFont("Body-B", FD + "Carlito-Bold.ttf"))
pdfmetrics.registerFont(TTFont("Body-I", FD + "Carlito-Italic.ttf")); pdfmetrics.registerFont(TTFont("Body-BI", FD + "Carlito-BoldItalic.ttf"))
pdfmetrics.registerFontFamily("Body", normal="Body", bold="Body-B", italic="Body-I", boldItalic="Body-BI")
pdfmetrics.registerFont(TTFont("Mono", "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"))

PAGE_W, PAGE_H = A4; M_L = M_R = 20 * mm; M_T = 24 * mm; M_B = 21 * mm; CW = PAGE_W - M_L - M_R

def S(name, **kw):
    base = dict(fontName="Body", fontSize=10.5, leading=15, textColor=INK, alignment=TA_LEFT)
    base.update(kw); return ParagraphStyle(name, **base)
ST = {
    "body": S("body", spaceAfter=6), "small": S("small", fontSize=9, leading=12.5, textColor=SLATE),
    "H1": S("H1", fontName="Body-B", fontSize=24, leading=28, textColor=NAVY, spaceAfter=4, spaceBefore=0),
    "H2": S("H2", fontName="Body-B", fontSize=15, leading=19, textColor=NAVY, spaceBefore=12, spaceAfter=5, keepWithNext=1),
    "H3": S("H3", fontName="Body-B", fontSize=11.5, leading=15, textColor=INK, spaceBefore=8, spaceAfter=3, keepWithNext=1),
    "lead": S("lead", fontSize=12.5, leading=18, textColor=SLATE, spaceAfter=10),
    "bullet": S("bullet", leftIndent=14, bulletIndent=2, spaceAfter=3),
    "cap": S("cap", fontName="Body-I", fontSize=9, leading=12, textColor=SLATE, spaceBefore=2, spaceAfter=2),
    "th": S("th", fontName="Body-B", fontSize=9, leading=11.5, textColor=colors.white),
    "td": S("td", fontSize=9, leading=11.8), "tdr": S("tdr", fontSize=9, leading=11.8, alignment=TA_RIGHT), "tdc": S("tdc", fontSize=9, leading=11.8, alignment=TA_CENTER),
    "thr": S("thr", fontName="Body-B", fontSize=9, leading=11.5, textColor=colors.white, alignment=TA_RIGHT), "thc": S("thc", fontName="Body-B", fontSize=9, leading=11.5, textColor=colors.white, alignment=TA_CENTER),
    "toc1": S("toc1", fontName="Body-B", fontSize=11.5, leading=19, textColor=NAVY, leftIndent=0), "toc2": S("toc2", fontSize=10, leading=14.5, leftIndent=14, textColor=INK),
    "code": ParagraphStyle("code", fontName="Mono", fontSize=7.4, leading=9.6, textColor=INK),
    "callout_t": S("callout_t", fontName="Body-B", fontSize=10.5, leading=14, spaceAfter=1), "callout": S("callout", fontSize=10, leading=14),
}

def P(text, style="body"): return Paragraph(text, ST[style])
def H1(text): return Paragraph(text, ST["H1"])
def H2(text): return Paragraph(text, ST["H2"])
def H3(text): return Paragraph(text, ST["H3"])
def bullets(items, style="bullet"): return [Paragraph(t, ST[style], bulletText="•") for t in items]

class Rule(Spacer):
    """Coloured accent rule under a section heading."""
    def __init__(self, color=AMBER, width=40 * mm, thick=3):
        super().__init__(1, 8); self.c, self.w, self.t = color, width, thick
    def draw(self): self.canv.setStrokeColor(self.c); self.canv.setLineWidth(self.t); self.canv.line(0, 3, self.w, 3)

def section(title, lead=None):
    out = [PageBreak(), H1(title), Rule()]
    if lead: out.append(P(lead, "lead"))
    return out

def callout(title, text, color=NAVY, bg=PALE):
    inner = [Paragraph(f'<font color="{color.hexval().replace("0x", "#")}">{title}</font>', ST["callout_t"]), Paragraph(text, ST["callout"])]
    t = Table([["", inner]], colWidths=[3 * mm, CW - 3 * mm])
    t.setStyle(TableStyle([("BACKGROUND", (0, 0), (0, 0), color), ("BACKGROUND", (1, 0), (1, 0), bg), ("LEFTPADDING", (1, 0), (1, 0), 9), ("RIGHTPADDING", (1, 0), (1, 0), 9),
                           ("TOPPADDING", (0, 0), (-1, -1), 7), ("BOTTOMPADDING", (0, 0), (-1, -1), 8), ("VALIGN", (0, 0), (-1, -1), "TOP"), ("LEFTPADDING", (0, 0), (0, 0), 0), ("RIGHTPADDING", (0, 0), (0, 0), 0)]))
    return KeepTogether([t, Spacer(1, 8)])

def kpi_cards(items, ncols=3, accent=NAVY):
    """items: list of (big value, label, optional small note)."""
    w = CW / ncols; rows, row = [], []
    for v, lab, note in items:
        cell = [Paragraph(f'<font size="22" color="{accent.hexval().replace("0x", "#")}"><b>{v}</b></font>', S("k", leading=26, alignment=TA_LEFT)),
                Paragraph(f"<b>{lab}</b>", S("kl", fontSize=9.5, leading=12)), Paragraph(note, S("kn", fontSize=8.5, leading=11, textColor=SLATE))]
        row.append(cell)
        if len(row) == ncols: rows.append(row); row = []
    if row: rows.append(row + [""] * (ncols - len(row)))
    t = Table(rows, colWidths=[w] * ncols)
    t.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, -1), PALE), ("BOX", (0, 0), (-1, -1), 4, colors.white), ("INNERGRID", (0, 0), (-1, -1), 4, colors.white),
                           ("LINEABOVE", (0, 0), (-1, -1), 2.5, accent), ("TOPPADDING", (0, 0), (-1, -1), 8), ("BOTTOMPADDING", (0, 0), (-1, -1), 8), ("LEFTPADDING", (0, 0), (-1, -1), 9), ("VALIGN", (0, 0), (-1, -1), "TOP")]))
    return t

def table(rows, widths, aligns=None, header=True, zebra=True, bold_first_col=False, keep=True):
    """rows: list of lists (strings or Paragraph flowables); widths in mm; aligns: list of 'L','R','C'."""
    n = len(rows[0]); aligns = aligns or ["L"] * n; data = []
    for ri, r in enumerate(rows):
        out = []
        for ci, c in enumerate(r):
            if not isinstance(c, str): out.append(c); continue
            a = aligns[ci]
            if header and ri == 0: out.append(Paragraph(c, ST["th" + {"L": "", "R": "r", "C": "c"}[a]]))
            else:
                txt = f"<b>{c}</b>" if bold_first_col and ci == 0 else c
                out.append(Paragraph(txt, ST["td" + {"L": "", "R": "r", "C": "c"}[a]]))
        data.append(out)
    t = Table(data, colWidths=[w * mm for w in widths], repeatRows=1 if header else 0)
    style = [("VALIGN", (0, 0), (-1, -1), "MIDDLE"), ("TOPPADDING", (0, 0), (-1, -1), 4.2), ("BOTTOMPADDING", (0, 0), (-1, -1), 4.2), ("LEFTPADDING", (0, 0), (-1, -1), 6), ("RIGHTPADDING", (0, 0), (-1, -1), 6),
             ("LINEBELOW", (0, 0), (-1, -1), .4, LIGHT)]
    if header: style += [("BACKGROUND", (0, 0), (-1, 0), NAVY), ("LINEBELOW", (0, 0), (-1, 0), 1.2, NAVY)]
    if zebra: style += [("ROWBACKGROUNDS", (0, 1 if header else 0), (-1, -1), [colors.white, PALE])]
    t.setStyle(TableStyle(style))
    return KeepTogether([t]) if keep and len(rows) <= 16 else t

_fig_no = [0]
def figure(name, caption, takeaway=None, width=CW, max_h=135 * mm):
    """Chart image (resized for a small PDF) + numbered caption + optional one-line 'so what'."""
    _fig_no[0] += 1
    src = VIS / f"{name}.png"; im = PILImage.open(src).convert("RGB")
    if im.width > 1900: im = im.resize((1900, int(im.height * 1900 / im.width)), PILImage.LANCZOS)
    dst = CACHE / f"{name}.jpg"; im.save(dst, quality=88, optimize=True)
    w = width; h = w * im.height / im.width
    if h > max_h: h = max_h; w = h * im.width / im.height
    parts = [Image(str(dst), width=w, height=h), Paragraph(f"<b>Figure {_fig_no[0]}.</b> {caption}", ST["cap"])]
    if takeaway: parts.append(Paragraph(f'<font color="#14507A"><b>What it shows:</b></font> {takeaway}', ST["small"]))
    parts.append(Spacer(1, 9)); return KeepTogether(parts)

def code(text): 
    t = Table([[Preformatted(text.strip("\n"), ST["code"])]], colWidths=[CW])
    t.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, -1), colors.HexColor("#F6F8FA")), ("BOX", (0, 0), (-1, -1), .6, LIGHT), ("LEFTPADDING", (0, 0), (-1, -1), 8), ("TOPPADDING", (0, 0), (-1, -1), 6), ("BOTTOMPADDING", (0, 0), (-1, -1), 6)]))
    return KeepTogether([t, Spacer(1, 8)])

class NumberedCanvas(canvas.Canvas):
    """Draws the running header and 'Page X of Y' footer on every page except the cover."""
    title_short = "Hospital Admissions Data Quality & Analytics Report"
    def __init__(self, *a, **k): super().__init__(*a, **k); self._saved = []
    def showPage(self): self._saved.append(dict(self.__dict__)); self._startPage()
    def save(self):
        n = len(self._saved)
        for st in self._saved: self.__dict__.update(st); self._decorate(n); super().showPage()
        super().save()
    def _decorate(self, n):
        pg = self._pageNumber
        if pg == 1: return
        self.setStrokeColor(LIGHT); self.setLineWidth(.6); self.line(M_L, PAGE_H - 16 * mm, PAGE_W - M_R, PAGE_H - 16 * mm); self.line(M_L, 15 * mm, PAGE_W - M_R, 15 * mm)
        self.setFont("Body", 8.5); self.setFillColor(SLATE)
        self.drawString(M_L, PAGE_H - 13.5 * mm, self.title_short); self.drawRightString(PAGE_W - M_R, PAGE_H - 13.5 * mm, "Synthetic data · demonstration of method")
        self.drawString(M_L, 10.5 * mm, "Uday Arora · Version 2.0 · 15 December 2026"); self.drawRightString(PAGE_W - M_R, 10.5 * mm, f"Page {pg} of {n}")
        self.setFillColor(AMBER); self.rect(M_L, 15 * mm - 1.2, 18 * mm, 1.6, stroke=0, fill=1)

class ReportDoc(BaseDocTemplate):
    def __init__(self, path, cover_fn, **kw):
        super().__init__(path, pagesize=A4, leftMargin=M_L, rightMargin=M_R, topMargin=M_T, bottomMargin=M_B, title="Hospital Admissions Data Quality & Analytics Report",
                         author="Uday Arora", subject="Data understanding, cleaning, EDA, SQL and advanced analysis", **kw)
        fr = Frame(M_L, M_B, CW, PAGE_H - M_T - M_B, id="f", leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0)
        cover_fr = Frame(M_L, 20 * mm, CW, 100 * mm, id="c", leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0)
        self.addPageTemplates([PageTemplate("Cover", frames=[cover_fr], onPage=cover_fn), PageTemplate("Body", frames=[fr])])
        self._seq = 0
    def afterFlowable(self, f):
        if isinstance(f, Paragraph) and f.style.name in ("H1", "H2"):
            import hashlib; lvl = 0 if f.style.name == "H1" else 1
            key = "sec_" + hashlib.md5(f.getPlainText().encode()).hexdigest()[:10]
            self.canv.bookmarkPage(key); self.canv.addOutlineEntry(f.getPlainText(), key, lvl, closed=False)
            self.notify("TOCEntry", (lvl, f.getPlainText(), self.page, key))

def make_toc():
    toc = TableOfContents(); toc.dotsMinLevel = 0
    toc.levelStyles = [ST["toc1"], ST["toc2"]]; return toc
