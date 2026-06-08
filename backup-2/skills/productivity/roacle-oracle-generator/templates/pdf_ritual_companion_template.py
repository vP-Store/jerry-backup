"""
Roacle Gentle Ritual Companion — The Father Wound Healing Oracle
Each ritual on its own beautifully designed A4 page.
"""

import os, math, re
from fpdf import FPDF
from fpdf.enums import XPos, YPos

JERRY_DIR = r"C:\Users\kevin\Desktop\Rick Sanchez\Jerry"
DECK_NAME = "The Father Wound Healing Oracle"
FONT_DIR  = r"C:\Windows\Fonts"

FONT_TITLE = os.path.join(FONT_DIR, "constanb.ttf")
FONT_BODY  = os.path.join(FONT_DIR, "georgia.ttf")
FONT_BOLD  = os.path.join(FONT_DIR, "georgiab.ttf")
FONT_ITAL  = os.path.join(FONT_DIR, "georgiai.ttf")

for f in [FONT_TITLE, FONT_BODY, FONT_BOLD, FONT_ITAL]:
    if not os.path.exists(f):
        FONT_TITLE = os.path.join(FONT_DIR, "arialbd.ttf")
        FONT_BODY  = os.path.join(FONT_DIR, "arial.ttf")
        FONT_BOLD  = os.path.join(FONT_DIR, "arialbd.ttf")
        FONT_ITAL  = os.path.join(FONT_DIR, "ariali.ttf")
        break

C_BG      = (18, 22, 50)
C_BG2     = (28, 35, 65)
C_PANEL   = (24, 30, 56)
C_GOLD    = (192, 158, 60)
C_GOLD_LT = (210, 185, 90)
C_GOLD_DM = (160, 130, 45)
C_TEXT    = (248, 238, 210)
C_DIM     = (200, 190, 165)
C_BORDER  = (60, 70, 100)

PW = 210
PH = 297
M  = 18
CW = PW - 2 * M  # 174mm


class RitualPDF(FPDF):
    def __init__(self):
        super().__init__("P", "mm", "A4")
        self.set_auto_page_break(auto=False)
        self.add_font("T", "",  FONT_TITLE)
        self.add_font("B", "",  FONT_BODY)
        self.add_font("B", "B", FONT_BOLD)
        self.add_font("B", "I", FONT_ITAL)

    def lm(self):
        self.set_x(M)

    # ─── SHARED DRAWING ───────────────────────────────────────────────────────
    def _bg_pattern(self):
        self.set_draw_color(*C_BG2)
        self.set_line_width(0.05)
        for x in range(22, 200, 14):
            self.line(x, 10, x, 290)

    def _diamond(self, cx, cy, s=2):
        self.set_fill_color(*C_GOLD)
        self.polygon([(cx, cy - s), (cx + s, cy), (cx, cy + s), (cx - s, cy)], style="F")

    def _box(self):
        """Full-page frame with double border and ornaments."""
        self.set_draw_color(*C_BORDER)
        self.set_line_width(0.6)
        self.rect(14, 14, 182, 269)
        self.set_draw_color(*C_GOLD)
        self.set_line_width(0.18)
        self.rect(18, 18, 174, 261)
        self.set_draw_color(*C_GOLD_DM)
        self.set_line_width(0.08)
        self.rect(20, 20, 170, 257)

        # Top/bottom bars
        self.set_fill_color(*C_BORDER)
        self.rect(14, 14, 182, 2, "F")
        self.set_fill_color(*C_GOLD)
        self.rect(14, 16, 182, 0.6, "F")
        self.set_fill_color(*C_BORDER)
        self.rect(14, 281, 182, 2, "F")
        self.set_fill_color(*C_GOLD)
        self.rect(14, 279.4, 182, 0.6, "F")

        # Corner ornaments
        for (cx, cy), dx, dy in [((14, 14), 1, 1), ((196, 14), -1, 1),
                                  ((14, 283), 1, -1), ((196, 283), -1, -1)]:
            self.set_fill_color(*C_GOLD)
            self.rect(cx + dx * 0.3, cy + dy * 0.3, 4 * dx if dx > 0 else -4, 0.5, "F")
            self.rect(cx + dx * 0.3, cy + dy * 0.3, 0.5, 4 * dy if dy > 0 else -4, "F")

        # Top diamonds
        for i in range(9):
            self._diamond(30 + i * 16.9, 22.5, 0.8)

    def _gold_rule(self, y):
        self.set_draw_color(*C_GOLD)
        self.set_line_width(0.12)
        self.line(22, y, 188, y)
        self._diamond(105, y, 1.3)
        self.set_draw_color(*C_BORDER)
        self.set_line_width(0.08)
        self.line(22, y + 0.6, 188, y + 0.6)

    def _footer(self):
        self.set_y(278)
        self.set_font("B", "I", 6.5)
        self.set_text_color(*C_GOLD)
        self.cell(0, 3, DECK_NAME, align="C", new_x=XPos.LMARGIN, new_y=YPos.NEXT)
        self.set_font("B", "I", 6)
        self.set_text_color(*C_DIM)
        self.cell(0, 3, "Gentle Ritual Companion  ·  Roacle", align="C")
        for i in range(9):
            self._diamond(30 + i * 16.9, 272, 0.8)

    # ─── RITUAL PAGE ──────────────────────────────────────────────────────────
    def ritual_page(self, num, title, body_parts):
        self.add_page()
        self.set_fill_color(*C_BG)
        self.rect(0, 0, PW, PH, "F")
        self._bg_pattern()
        self._box()

        # Ritual number + title
        self.set_xy(M, 30)
        self.set_font("B", "B", 9)
        self.set_text_color(*C_GOLD)
        self.cell(0, 5.5, f"Ritual {num}", align="C", new_x=XPos.LMARGIN, new_y=YPos.NEXT)

        self._gold_rule(self.get_y() + 0.5)
        self.ln(2)

        self.set_font("T", "", 14)
        self.set_text_color(*C_TEXT)
        self.multi_cell(CW, 7, title.strip(), align="C")
        self.ln(1)
        self._gold_rule(self.get_y() + 0.5)
        self.ln(4)

        # Ritual body text
        for part in body_parts:
            s = part.strip()
            if not s:
                continue

            # Detect italic sections (wrapped in *)
            if s.startswith("*") and s.endswith("*"):
                text = s.strip("*").strip()
                if text:
                    # Draw with a subtle left bar
                    y0 = self.get_y()
                    self.set_x(M + 4)
                    self.set_font("B", "I", 9.5)
                    self.set_text_color(*C_DIM)
                    self.multi_cell(CW - 8, 5, text)
                    y1 = self.get_y()
                    # Draw gold accent bar on left
                    self.set_fill_color(*C_GOLD)
                    self.rect(M + 1, y0, 0.8, y1 - y0, "F")
                    self.ln(1)
            else:
                if s.startswith("—"):
                    self.lm()
                    self.set_font("B", "I", 9)
                    self.set_text_color(*C_DIM)
                    self.multi_cell(CW, 5, s)
                    self.ln(2)
                elif s.startswith("•") or s.startswith("-"):
                    self.lm()
                    y = self.get_y()
                    self.set_fill_color(*C_GOLD)
                    self.rect(M + 2, y + 2, 1.2, 1.2, "F")
                    self.set_x(M + 6)
                    self.set_font("B", "", 9.5)
                    self.set_text_color(*C_TEXT)
                    self.multi_cell(CW - 8, 5, s.lstrip("•- ").strip())
                    self.ln(0.5)
                else:
                    self.lm()
                    self.set_font("B", "", 9.5)
                    self.set_text_color(*C_TEXT)
                    self.multi_cell(CW, 5, s)
                    self.ln(1)

        self._footer()


# ═══════════════════════════════════════════════════════════════════════════════

def parse_rituals(filepath):
    """Parse the Gentle Ritual Companion MD file into ritual sections."""
    rituals = []
    with open(filepath, encoding="utf-8") as f:
        lines = f.readlines()

    current_num = None
    current_title = None
    current_body = []
    in_ritual = False

    for line in lines:
        s = line.strip()

        # Detect ritual header: ### Ritual N – Title
        m = re.match(r'^###\s+Ritual\s+(\d+)\s*[–—]\s*(.+)$', s)
        if m:
            if current_num is not None:
                rituals.append((current_num, current_title, current_body))
            current_num = int(m.group(1))
            current_title = m.group(2).strip()
            current_body = []
            in_ritual = True
            continue

        if not in_ritual:
            continue

        # Stop at next --- separator or end of ritual section
        if s == "---" or s.startswith("All rituals should"):
            if current_num is not None:
                rituals.append((current_num, current_title, current_body))
                current_num = None
                current_title = None
                current_body = []
                in_ritual = False
            continue

        current_body.append(line.rstrip())

    # Last one
    if current_num is not None and in_ritual:
        rituals.append((current_num, current_title, current_body))

    return rituals


def build_ritual_pdf():
    md_path = os.path.join(JERRY_DIR, "The Father Wound Healing Oracle — Gentle Ritual Companion.md")
    rituals = parse_rituals(md_path)
    print(f"  Parsed {len(rituals)} rituals")

    pdf = RitualPDF()

    # Cover page
    pdf.add_page()
    pdf.set_fill_color(*C_BG)
    pdf.rect(0, 0, PW, PH, "F")
    pdf._bg_pattern()
    pdf._box()

    pdf.set_y(75)
    pdf.set_font("T", "", 20)
    pdf.set_text_color(*C_TEXT)
    pdf.cell(0, 9, DECK_NAME, align="C", new_x=XPos.LMARGIN, new_y=YPos.NEXT)
    pdf.ln(1)
    pdf._gold_rule(pdf.get_y())
    pdf.ln(6)

    pdf.set_font("B", "I", 10.5)
    pdf.set_text_color(*C_DIM)
    pdf.cell(0, 6, "Gentle Ritual Companion", align="C", new_x=XPos.LMARGIN, new_y=YPos.NEXT)
    pdf.ln(3)
    pdf.set_font("B", "I", 8)
    pdf.set_text_color(*C_DIM)
    pdf.cell(0, 5, "Sacred practices to accompany your healing journey", align="C",
              new_x=XPos.LMARGIN, new_y=YPos.NEXT)
    pdf.ln(10)
    for i in range(11):
        pdf._diamond(26 + i * 14.8, pdf.get_y() + 2, 1)
    pdf.ln(10)
    pdf.set_font("T", "", 9)
    pdf.set_text_color(*C_GOLD)
    pdf.cell(0, 5, "Roacle", align="C", new_x=XPos.LMARGIN, new_y=YPos.NEXT)
    pdf.set_font("B", "I", 6.5)
    pdf.set_text_color(*C_DIM)
    pdf.cell(0, 4, "Gentle Healing Oracle Decks", align="C")

    # Intro page
    pdf.add_page()
    pdf.set_fill_color(*C_BG)
    pdf.rect(0, 0, PW, PH, "F")
    pdf._bg_pattern()
    pdf._box()
    pdf.set_y(40)
    pdf.set_font("T", "", 14)
    pdf.set_text_color(*C_TEXT)
    pdf.cell(0, 7, "Gentle Ritual Companion", align="C", new_x=XPos.LMARGIN, new_y=YPos.NEXT)
    pdf._gold_rule(pdf.get_y() + 0.5)
    pdf.ln(5)
    pdf.lm()
    pdf.set_font("B", "I", 10)
    pdf.set_text_color(*C_DIM)
    pdf.multi_cell(CW, 5.5,
                   "These rituals are designed to be soft, safe, and honoring of your nervous system. "
                   "Please only do what feels good in your body. There is no pressure to do them perfectly. "
                   "Some days you may only read the title — that is enough.\n\n"
                   "You are healing in the most beautiful way — gently, honestly, and with so much love.")
    pdf._footer()

    # Each ritual on its own page
    for num, title, body in rituals:
        pdf.ritual_page(num, title, body)
        print(f"  Page {pdf.pages_count}: Ritual {num} — {title[:40]}")

    outpath = os.path.join(JERRY_DIR, "The Father Wound Healing Oracle — Gentle Ritual Companion.pdf")
    pdf.output(outpath)
    print(f"\n✅ Saved: {outpath}")
    return pdf.pages_count


if __name__ == "__main__":
    print(f"\n🕯️ Building Gentle Ritual Companion — {DECK_NAME}")
    pages = build_ritual_pdf()
    print(f"   Total: {pages} pages (cover + intro + {pages - 2} rituals)")
    print(f"   Done!\n")
