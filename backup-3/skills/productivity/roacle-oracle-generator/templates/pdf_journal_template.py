"""
30-Day Gentle Recovery Journal — The Father Wound Healing Oracle
Each day on its own beautifully designed A4 page with cover and closing.
"""

import os, re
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


class JournalPDF(FPDF):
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

    def _footer(self, diamonds_y=272):
        self.set_y(278)
        self.set_font("B", "I", 6.5)
        self.set_text_color(*C_GOLD)
        self.cell(0, 3, DECK_NAME, align="C", new_x=XPos.LMARGIN, new_y=YPos.NEXT)
        self.set_font("B", "I", 6)
        self.set_text_color(*C_DIM)
        self.cell(0, 3, "30-Day Gentle Recovery Journal  ·  Roacle", align="C")
        for i in range(9):
            self._diamond(30 + i * 16.9, diamonds_y, 0.8)

    # ─── DAY PAGE ─────────────────────────────────────────────────────────────
    def day_page(self, day_num, prompt_text):
        self.add_page()
        # Background
        self.set_fill_color(*C_BG)
        self.rect(0, 0, PW, PH, "F")
        self._bg_pattern()
        self._box()

        # Top bar area with "Day N"
        self.set_xy(M, 30)
        self.set_font("T", "", 16)
        self.set_text_color(*C_GOLD)
        self.cell(0, 7, f"Day {day_num}", align="C", new_x=XPos.LMARGIN, new_y=YPos.NEXT)

        # Gold ruler after Day header
        self._gold_rule(self.get_y() + 0.5)
        self.ln(3)

        # Prompt box — a bordered gold box with the prompt text
        box_x = M + 8
        box_w = CW - 16
        box_y = self.get_y()

        # Calculate prompt height first
        self.set_font("B", "I", 10.5)
        # Estimate lines
        self.set_x(box_x + 4)
        # Write prompt into a temp to measure — but we can just use multi_cell flow
        # Use a two-pass approach: measure then draw box
        prompt_clean = prompt_text.strip()

        # Measure height needed
        # Approx chars per line: box_w - 8mm padding, ~2.2mm per char at 10.5pt italic
        self.set_font("B", "I", 10.5)
        # Save position for measurement
        start_y = self.get_y()
        self.set_x(box_x + 4)
        self.multi_cell(box_w - 8, 5.5, prompt_clean, align="C")
        end_y = self.get_y()
        prompt_h = end_y - start_y

        # Reset position back to box_y
        self.set_y(box_y)

        # Draw the gold border box around prompt
        total_box_h = max(prompt_h + 6, 18)  # at least 18mm tall

        # Outer box (gold)
        self.set_draw_color(*C_GOLD)
        self.set_line_width(0.3)
        self.rect(box_x, box_y, box_w, total_box_h)

        # Inner box (gold dim)
        self.set_draw_color(*C_GOLD_DM)
        self.set_line_width(0.08)
        self.rect(box_x + 1, box_y + 1, box_w - 2, total_box_h - 2)

        # Fill panel behind text
        self.set_fill_color(*C_PANEL)
        self.rect(box_x + 0.5, box_y + 0.5, box_w - 1, total_box_h - 1, "F")

        # Corner diamonds on the prompt box
        small_d = 0.6
        for (cx, cy) in [(box_x, box_y), (box_x + box_w, box_y),
                          (box_x, box_y + total_box_h), (box_x + box_w, box_y + total_box_h)]:
            self._diamond(cx, cy, small_d)

        # Now write the actual prompt text inside the box
        self.set_xy(box_x + 4, box_y + 3)
        self.set_font("B", "I", 10.5)
        self.set_text_color(*C_TEXT)
        self.multi_cell(box_w - 8, 5.5, prompt_clean, align="C")

        # Move y to after box
        self.set_y(box_y + total_box_h + 4)

        # Gold ruler
        self._gold_rule(self.get_y())
        self.ln(5)

        # Journaling space with subtle lines
        self.lm()
        line_y = self.get_y()
        for i in range(12):
            ly = line_y + i * 8
            if ly > 265:
                break
            self.set_draw_color(*C_BORDER)
            self.set_line_width(0.05)
            self.line(M + 4, ly, PW - M - 4, ly)
            # Tiny diamond at start of each line
            self._diamond(M + 2, ly, 0.4)

        self._footer()

    # ─── CLOSING PAGE ─────────────────────────────────────────────────────────
    def closing_page(self, closing_text):
        self.add_page()
        self.set_fill_color(*C_BG)
        self.rect(0, 0, PW, PH, "F")
        self._bg_pattern()
        self._box()

        self.set_xy(M, 40)
        self.set_font("T", "", 16)
        self.set_text_color(*C_GOLD)
        self.cell(0, 7, "You Did It.", align="C", new_x=XPos.LMARGIN, new_y=YPos.NEXT)
        self.ln(1)
        self._gold_rule(self.get_y())
        self.ln(4)

        # Decorative diamond row
        for i in range(7):
            self._diamond(40 + i * 20, self.get_y() + 1, 0.9)
        self.ln(6)

        # Closing text
        self.lm()
        self.set_font("B", "I", 10)
        self.set_text_color(*C_DIM)
        self.multi_cell(CW, 5.5, closing_text.strip(), align="C")

        self.ln(8)

        # Signature
        self.set_font("B", "I", 9)
        self.set_text_color(*C_GOLD)
        self.cell(0, 5, "With endless tenderness and pride for your courage,", align="C",
                  new_x=XPos.LMARGIN, new_y=YPos.NEXT)
        self.ln(1)
        self.set_font("B", "I", 8)
        self.set_text_color(*C_GOLD_DM)
        self.cell(0, 5, "Your gentle guide", align="C", new_x=XPos.LMARGIN, new_y=YPos.NEXT)

        self.ln(6)
        # Final diamond ornaments
        for i in range(9):
            self._diamond(30 + i * 16.9, self.get_y() + 2, 1.2)

        self._footer()


# ═══════════════════════════════════════════════════════════════════════════════

def parse_journal(filepath):
    """Parse the MD file to extract intro text, day prompts, and closing text."""
    with open(filepath, encoding="utf-8") as f:
        content = f.read()

    intro_match = re.search(r'This journal is designed to be soft\.[^*]+', content)
    intro_text = intro_match.group(0).strip() if intro_match else ""

    # Extract all Day N – prompt lines
    day_prompts = []
    for m in re.finditer(r'\*\*Day\s+(\d+)\*\*\s*[–—]\s*(.+?)(?=\n\n|\n---|\*\*Day\s+\d+\*\*|\Z)', content, re.DOTALL):
        day_num = int(m.group(1))
        prompt = m.group(2).strip()
        day_prompts.append((day_num, prompt))

    # Closing text: everything after "You did it."
    closing_match = re.search(r'You did it\..*?(?=\Z)', content, re.DOTALL)
    closing_text = closing_match.group(0).strip() if closing_match else ""

    return intro_text, day_prompts, closing_text


def build_journal_pdf():
    md_path = os.path.join(JERRY_DIR,
                           "The Father Wound Healing Oracle_30_Tage_Gentle_Recovery_Journal.md")
    intro_text, day_prompts, closing_text = parse_journal(md_path)
    print(f"  Parsed {len(day_prompts)} days of prompts")

    pdf = JournalPDF()

    # ─── PAGE 1: COVER ────────────────────────────────────────────────────────
    pdf.add_page()
    pdf.set_fill_color(*C_BG)
    pdf.rect(0, 0, PW, PH, "F")
    pdf._bg_pattern()
    pdf._box()

    pdf.set_y(72)
    pdf.set_font("T", "", 20)
    pdf.set_text_color(*C_TEXT)
    pdf.cell(0, 9, DECK_NAME, align="C", new_x=XPos.LMARGIN, new_y=YPos.NEXT)
    pdf.ln(1)
    pdf._gold_rule(pdf.get_y())
    pdf.ln(6)

    pdf.set_font("B", "I", 10.5)
    pdf.set_text_color(*C_DIM)
    pdf.cell(0, 6, "30-Day Gentle Recovery Journal", align="C",
             new_x=XPos.LMARGIN, new_y=YPos.NEXT)
    pdf.ln(3)
    pdf.set_font("B", "I", 8)
    pdf.set_text_color(*C_DIM)
    pdf.cell(0, 5, "Gentle prompts for your healing journey", align="C",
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

    # ─── PAGE 2: INTRO ────────────────────────────────────────────────────────
    pdf.add_page()
    pdf.set_fill_color(*C_BG)
    pdf.rect(0, 0, PW, PH, "F")
    pdf._bg_pattern()
    pdf._box()
    pdf.set_y(40)
    pdf.set_font("T", "", 14)
    pdf.set_text_color(*C_TEXT)
    pdf.cell(0, 7, "30-Day Gentle Recovery Journal", align="C",
             new_x=XPos.LMARGIN, new_y=YPos.NEXT)
    pdf._gold_rule(pdf.get_y() + 0.5)
    pdf.ln(5)
    pdf.lm()
    pdf.set_font("B", "I", 10)
    pdf.set_text_color(*C_DIM)
    pdf.multi_cell(CW, 5.5, intro_text)
    pdf.ln(6)

    # Decorative divider
    for i in range(7):
        pdf._diamond(40 + i * 20, pdf.get_y() + 1, 0.8)
    pdf.ln(5)

    pdf.lm()
    pdf.set_font("B", "I", 9)
    pdf.set_text_color(*C_GOLD)
    pdf.cell(0, 5, "There is no right or wrong way to heal.",
             align="C", new_x=XPos.LMARGIN, new_y=YPos.NEXT)
    pdf._footer()

    # ─── PAGES 3-32: DAY 1 THROUGH DAY 30 ────────────────────────────────────
    for day_num, prompt in sorted(day_prompts, key=lambda x: x[0]):
        pdf.day_page(day_num, prompt)
        print(f"  Page {pdf.pages_count}: Day {day_num}")

    # ─── PAGE 33: CLOSING ─────────────────────────────────────────────────────
    pdf.closing_page(closing_text)
    print(f"  Page {pdf.pages_count}: Closing")

    # ─── SAVE ─────────────────────────────────────────────────────────────────
    outpath = os.path.join(JERRY_DIR,
                           "The Father Wound Healing Oracle_30_Tage_Gentle_Recovery_Journal.pdf")
    pdf.output(outpath)
    print(f"\n✅ Saved: {outpath}")
    return pdf.pages_count


if __name__ == "__main__":
    print(f"\n📔 Building 30-Day Gentle Recovery Journal — {DECK_NAME}")
    pages = build_journal_pdf()
    print(f"   Total: {pages} pages (cover + intro + {pages - 3} days + closing)")
    print(f"   Done!\n")
