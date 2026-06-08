"""
Roacle PDF Generator Template — copy this file and adapt for each deck.

USAGE:
  1. Change DECK_NAME and JERRY_DIR at the top
  2. Adjust C_* color tuples to match deck theme
  3. Verify FONT_* paths exist on the host machine
  4. Run: python3 this_script.py

DESIGN FEATURES:
  - Cover page with sacred-geometry symbol (circle + diamond), gold ornaments
  - Double border frame with gold corner L-shapes on every page
  - Subtle vertical-line background watermark
  - Gold-accented header/footer with page numbers
  - Card entries with gold side bar + number badge
  - Callout boxes (gold-bordered)
  - Journal day entries with gold D[N] badge
  - Gold diamond rules between sections

PITFALLS AVOIDED:
  - Always reset x-position (self.lm()) before multi_cell — fpdf2 throws
    "Not enough horizontal space" if x is past the right margin
  - Never use uni=True param in add_font (removed in fpdf2 v2.5.1+)
  - Use new_x=XPos.RIGHT, new_y=YPos.TOP for cell positioning (not ln=)
  - Always use polygon() for circles (36 segments) — fpdf2 has no native circle
  - Reset font face/size/color completely before each text block — inheritance
    from prior cell() calls can bleed
"""

import os, math
from fpdf import FPDF
from fpdf.enums import XPos, YPos

# ═══ CUSTOMIZE THESE ═══════════════════════════════════════════════════════════
DECK_NAME = "The Father Wound Healing Oracle"
JERRY_DIR = r"C:\Users\kevin\Desktop\Rick Sanchez\Jerry"
FONT_DIR  = r"C:\Windows\Fonts"

# Font paths — fall back to Arial if custom fonts unavailable
FONT_TITLE = os.path.join(FONT_DIR, "constanb.ttf")   # Constantia Bold for titles
FONT_BODY  = os.path.join(FONT_DIR, "georgia.ttf")     # Georgia for body text
FONT_BOLD  = os.path.join(FONT_DIR, "georgiab.ttf")    # Georgia Bold
FONT_ITAL  = os.path.join(FONT_DIR, "georgiai.ttf")    # Georgia Italic

for f in [FONT_TITLE, FONT_BODY, FONT_BOLD, FONT_ITAL]:
    if not os.path.exists(f):
        FONT_TITLE = os.path.join(FONT_DIR, "arialbd.ttf")
        FONT_BODY  = os.path.join(FONT_DIR, "arial.ttf")
        FONT_BOLD  = os.path.join(FONT_DIR, "arialbd.ttf")
        FONT_ITAL  = os.path.join(FONT_DIR, "ariali.ttf")
        break

# Color palette — adapt to deck theme
C_BG       = (18, 22, 50)     # page background (deep navy)
C_BG2      = (28, 35, 65)     # panel background
C_PANEL    = (24, 30, 56)     # callout box fill
C_BORDER   = (60, 70, 100)    # rules, secondary borders
C_GOLD     = (192, 158, 60)   # primary accent
C_GOLD_LT  = (210, 185, 90)   # lighter gold
C_GOLD_DM  = (160, 130, 45)   # darker gold
C_TEXT     = (248, 238, 210)  # body text (cream)
C_TEXT_DIM = (200, 190, 165)  # secondary text

# Layout
MARGIN = 18  # mm
CW = 210 - 2 * MARGIN  # content width on A4


class PDF(FPDF):
    def __init__(self):
        super().__init__("P", "mm", "A4")
        self.set_auto_page_break(auto=True, margin=24)
        self.add_font("T", "",  FONT_TITLE)
        self.add_font("B", "",  FONT_BODY)
        self.add_font("B", "B", FONT_BOLD)
        self.add_font("B", "I", FONT_ITAL)

    # ─── POSITION RESET (critical — prevents multi_cell overflow) ───────────
    def lm(self):
        """Reset x to left margin — call before every multi_cell/write operation."""
        self.set_x(MARGIN)

    # ─── HEADER ──────────────────────────────────────────────────────────────
    def header(self):
        if self.page_no() == 1:
            return
        w = 210
        # Top gradient bars
        self.set_fill_color(*C_BORDER)
        self.rect(0, 0, w, 0.8, "F")
        self.set_fill_color(*C_GOLD)
        self.rect(0, 0.8, w, 0.3, "F")
        # Double border frame
        self.set_draw_color(*C_BORDER)
        self.set_line_width(0.25)
        self.rect(8, 4, 194, 291)
        self.set_draw_color(*C_GOLD)
        self.set_line_width(0.1)
        self.rect(10.5, 6.5, 189, 286)
        # Gold corner L-shapes
        self.set_fill_color(*C_GOLD)
        for (cx, cy), dx, dy in [((8, 4), 1, 1), ((202, 4), -1, 1),
                                  ((8, 295), 1, -1), ((202, 295), -1, -1)]:
            self.rect(cx + dx * 0.5, cy + dy * 0.5, 3 * dx if dx > 0 else -3, 0.5, "F")
            self.rect(cx + dx * 0.5, cy + dy * 0.5, 0.5, 3 * dy if dy > 0 else -3, "F")
        # Header text
        self.set_y(2.5)
        self.set_font("B", "I", 6)
        self.set_text_color(*C_GOLD)
        self.cell(0, 2.5, DECK_NAME, align="C")
        # Diamond ornament under header
        self._diamond(105, 5, 1.2)

    # ─── FOOTER ──────────────────────────────────────────────────────────────
    def footer(self):
        if self.page_no() == 1:
            return
        self.set_y(-14)
        y = self.get_y()
        self.set_draw_color(*C_BORDER)
        self.set_line_width(0.15)
        self.line(16, y, 194, y)
        self._diamond(105, y, 1)
        self.set_y(-11.5)
        self.set_font("B", "I", 6)
        self.set_text_color(*C_GOLD)
        self.cell(0, 2, DECK_NAME, align="L")
        self.set_font("B", "I", 6)
        self.set_text_color(*C_BORDER)
        self.cell(0, 2, str(self.page_no() - 1), align="R")
        # Bottom bar
        self.set_fill_color(*C_GOLD)
        self.rect(0, 295.5, 210, 0.3, "F")
        self.set_fill_color(*C_BORDER)
        self.rect(0, 295.8, 210, 0.6, "F")

    # ─── DRAWING PRIMITIVES ──────────────────────────────────────────────────
    def _diamond(self, cx, cy, s=2):
        """Filled gold diamond ornament."""
        self.set_fill_color(*C_GOLD)
        self.polygon([(cx, cy - s), (cx + s, cy), (cx, cy + s), (cx - s, cy)], style="F")

    def _gold_rule(self, y):
        """Horizontal gold rule with centre diamond."""
        self.set_draw_color(*C_GOLD)
        self.set_line_width(0.12)
        self.line(22, y, 188, y)
        self._diamond(105, y, 1.3)
        self.set_draw_color(*C_BORDER)
        self.set_line_width(0.08)
        self.line(22, y + 0.6, 188, y + 0.6)

    def _cover_symbol(self, cx, cy, r=18):
        """Sacred geometry: outer/inner rings + central diamond + 8 rays."""
        # Outer circle (36-segment polygon)
        pts = [(cx + r * math.cos(2 * math.pi * i / 36), cy + r * math.sin(2 * math.pi * i / 36))
               for i in range(36)]
        self.set_draw_color(*C_GOLD)
        self.set_line_width(0.4)
        self.polygon(pts, style="D")
        # Inner ring
        r2 = r * 0.7
        pts2 = [(cx + r2 * math.cos(2 * math.pi * i / 36), cy + r2 * math.sin(2 * math.pi * i / 36))
                for i in range(36)]
        self.set_draw_color(*C_GOLD_DM)
        self.set_line_width(0.2)
        self.polygon(pts2, style="D")
        # Central diamond
        s = r * 0.4
        self.set_fill_color(*C_GOLD)
        self.polygon([(cx, cy - s), (cx + s, cy), (cx, cy + s), (cx - s, cy)], style="F")
        # Inner void diamond
        s2 = s * 0.45
        self.set_fill_color(*C_BG)
        self.polygon([(cx, cy - s2), (cx + s2, cy), (cx, cy + s2), (cx - s2, cy)], style="F")
        # 8 ray dots
        for i in range(8):
            a = 2 * math.pi * i / 8
            dx, dy = (r * 0.85) * math.cos(a), (r * 0.85) * math.sin(a)
            self.set_fill_color(*C_GOLD_LT)
            self.rect(cx + dx - 0.6, cy + dy - 0.6, 1.2, 1.2, "F")

    def _bg_pattern(self):
        """Subtle vertical-line background watermark."""
        self.set_draw_color(*C_BG2)
        self.set_line_width(0.05)
        for x in range(20, 200, 12):
            self.line(x, 15, x, 282)

    # ─── COVER PAGE ──────────────────────────────────────────────────────────
    def cover_page(self, subtitle=""):
        self.add_page()
        w, h = 210, 297
        self.set_fill_color(*C_BG)
        self.rect(0, 0, w, h, "F")
        self._bg_pattern()
        # Triple frame
        self.set_draw_color(*C_BORDER)
        self.set_line_width(0.6)
        self.rect(14, 14, 182, 269)
        self.set_draw_color(*C_GOLD)
        self.set_line_width(0.18)
        self.rect(18, 18, 174, 261)
        self.set_draw_color(*C_GOLD_DM)
        self.set_line_width(0.08)
        self.rect(20, 20, 170, 257)
        # Corner L-ornaments
        for (cx, cy), dx, dy in [((14, 14), 1, 1), ((196, 14), -1, 1),
                                  ((14, 283), 1, -1), ((196, 283), -1, -1)]:
            self.set_fill_color(*C_GOLD)
            self.rect(cx + dx * 1, cy + dy * 1, 5 * dx if dx > 0 else -5, 0.6, "F")
            self.rect(cx + dx * 1, cy + dy * 1, 0.6, 5 * dy if dy > 0 else -5, "F")
        # Top/bottom bars
        self.set_fill_color(*C_BORDER)
        self.rect(14, 14, 182, 2, "F")
        self.set_fill_color(*C_GOLD)
        self.rect(14, 16, 182, 0.6, "F")
        self.set_fill_color(*C_BORDER)
        self.rect(14, 281, 182, 2, "F")
        self.set_fill_color(*C_GOLD)
        self.rect(14, 279.4, 182, 0.6, "F")
        # Diamond rows
        for i in range(11):
            self._diamond(26 + i * 14.8, 22.5, 1)
        # Central symbol
        self._cover_symbol(105, 85, 22)
        # Title
        self.set_y(118)
        self.set_font("T", "", 20)
        self.set_text_color(*C_TEXT)
        self.cell(0, 9, DECK_NAME, align="C")
        self._gold_rule(self.get_y() + 3)
        self.ln(6)
        if subtitle:
            self.lm()
            self.set_font("B", "I", 10.5)
            self.set_text_color(*C_TEXT_DIM)
            self.cell(0, 6, subtitle, align="C")
        self.ln(5)
        self.lm()
        self.set_font("B", "I", 8.5)
        self.set_text_color(*C_TEXT_DIM)
        self.cell(0, 5, "28 Gentle Oracle Cards  ·  33 Total Pages  ·  Trauma-Informed", align="C")
        self.ln(10)
        for i in range(11):
            self._diamond(26 + i * 14.8, self.get_y() + 2, 1)
        self.ln(8)
        self.lm()
        self.set_font("T", "", 9)
        self.set_text_color(*C_GOLD)
        self.cell(0, 5, "Roacle", align="C")
        self.lm()
        self.set_font("B", "I", 6.5)
        self.set_text_color(*C_TEXT_DIM)
        self.cell(0, 4, "Gentle Healing Oracle Decks", align="C")

    # ─── CONTENT BUILDING BLOCKS ─────────────────────────────────────────────
    def section(self, title):
        self.ln(1)
        self.lm()
        self.set_font("T", "", 12)
        self.set_text_color(*C_GOLD)
        self.cell(0, 6, title)
        self._gold_rule(self.get_y() + 0.5)
        self.ln(4)

    def subsection(self, title):
        self.lm()
        self.set_font("B", "B", 10.5)
        self.set_text_color(*C_GOLD_LT)
        self.cell(0, 5.5, title)
        self.ln(3)

    def body(self, text):
        self.lm()
        self.set_font("B", "", 9)
        self.set_text_color(*C_TEXT)
        self.multi_cell(0, 5, text.strip())
        self.ln(1.5)

    def italic(self, text):
        self.lm()
        self.set_font("B", "I", 9)
        self.set_text_color(*C_TEXT_DIM)
        self.multi_cell(0, 5, text.strip())
        self.ln(1.5)

    def bold_text(self, text):
        self.lm()
        self.set_font("B", "B", 9)
        self.set_text_color(*C_GOLD_LT)
        self.multi_cell(0, 5, text.strip())
        self.ln(1.5)

    def bullet(self, text, indent=6):
        self.set_x(MARGIN + indent)
        y = self.get_y()
        self.set_fill_color(*C_GOLD)
        self.rect(MARGIN + indent - 2.5, y + 2, 1.2, 1.2, "F")
        self.set_x(MARGIN + indent + 1)
        self.set_font("B", "", 9)
        self.set_text_color(*C_TEXT)
        self.multi_cell(CW - indent - 3, 5, text.strip())

    def callout(self, text):
        """Gold-bordered note box with panel fill."""
        y0 = self.get_y()
        self.set_x(MARGIN + 3)
        self.set_font("B", "I", 8.5)
        self.set_text_color(*C_TEXT_DIM)
        self.multi_cell(CW - 6, 4.8, text.strip())
        y1 = self.get_y()
        box_h = y1 - y0 + 3
        self.set_fill_color(*C_PANEL)
        self.set_draw_color(*C_GOLD)
        self.set_line_width(0.15)
        self.rect(MARGIN, y0, CW, box_h, "DF")
        self.set_xy(MARGIN + 3, y0 + 1.5)
        self.set_font("B", "I", 8.5)
        self.set_text_color(*C_TEXT_DIM)
        self.multi_cell(CW - 6, 4.8, text.strip())
        self.set_y(y1 + 3)

    def card(self, num, title, desc):
        """Oracle card entry: gold side bar + number + title + italic description."""
        self.ln(0.5)
        y0 = self.get_y()
        self.set_fill_color(*C_GOLD)
        self.rect(MARGIN, y0, 1.2, 12, "F")
        self.set_xy(MARGIN + 4, y0)
        self.set_font("B", "B", 7.5)
        self.set_text_color(*C_GOLD)
        self.cell(6, 4.5, str(num))
        self.set_font("T", "", 9.5)
        self.set_text_color(*C_TEXT)
        self.cell(0, 4.5, title)
        self.set_x(MARGIN + 12)
        self.set_y(self.get_y() + 0.2)
        self.set_font("B", "I", 8)
        self.set_text_color(*C_TEXT_DIM)
        self.multi_cell(CW - 14, 4.2, desc.strip())
        self.ln(0.5)
        y = self.get_y()
        self.set_draw_color(*C_BORDER)
        self.set_line_width(0.06)
        self.line(MARGIN + 4, y, 210 - MARGIN - 4, y)
        self.ln(1.5)

    def ritual(self, title, parts):
        """Ritual block: subsection title + body/italic/bullet parts."""
        self.subsection(title)
        for p in parts:
            s = p.strip()
            if not s:
                continue
            if s.startswith("•") or s.startswith("-"):
                self.bullet(s.lstrip("•- "))
            elif (s.startswith("*") and s.endswith("*")):
                self.italic(s.strip("*"))
            else:
                self.body(s)
        self.ln(1.5)

    def journal(self, day, prompt):
        """Journal day entry: D[N] badge + prompt."""
        self.ln(0.5)
        self.set_xy(MARGIN, self.get_y())
        self.set_font("B", "B", 8.5)
        self.set_text_color(*C_GOLD)
        self.cell(11, 4.5, f"D{day}")
        self.set_x(MARGIN + 13)
        self.set_font("B", "I", 8.5)
        self.set_text_color(*C_TEXT)
        self.multi_cell(CW - 15, 4.5, prompt.strip())
        self.ln(0.5)
        y = self.get_y()
        self.set_draw_color(*C_BORDER)
        self.set_line_width(0.05)
        self.line(MARGIN + 11, y, 210 - MARGIN - 4, y)
        self.ln(1)
