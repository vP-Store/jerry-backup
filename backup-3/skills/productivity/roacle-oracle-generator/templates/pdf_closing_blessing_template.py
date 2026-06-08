"""
Closing Blessing & Thank You — The Father Wound Healing Oracle
Elegant A4 cover + blessing page, matching Ritual Companion design.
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


class ClosingBlessingPDF(FPDF):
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

    def _footer(self, y_pos=278):
        self.set_y(y_pos)
        self.set_font("B", "I", 6.5)
        self.set_text_color(*C_GOLD)
        self.cell(0, 3, DECK_NAME, align="C", new_x=XPos.LMARGIN, new_y=YPos.NEXT)
        self.set_font("B", "I", 6)
        self.set_text_color(*C_DIM)
        self.cell(0, 3, "Closing Blessing  ·  Roacle", align="C")
        for i in range(9):
            self._diamond(30 + i * 16.9, y_pos - 6, 0.8)

    def _render_mixed_text(self, text, x, w, size_bold=9.5, size_normal=9.5, leading=5.5, align="L"):
        """
        Render a line of text that may contain **bold** and *italic* markers.
        Lines ending with double-spaces get preserved as line breaks in context.
        """
        # First handle line-breaks (double-space at end is already handled by caller)
        # Split by **bold** and *italic* markers
        y0 = self.get_y()
        # Parse segments: **bold**, *italic*, or plain text
        segments = []
        # Match **bold** or *italic* or plain
        pattern = r'(\*\*(.+?)\*\*|\*(.+?)\*)'
        last_end = 0
        for m in re.finditer(pattern, text):
            if m.start() > last_end:
                segments.append(('plain', text[last_end:m.start()]))
            if m.group(2) is not None:
                segments.append(('bold', m.group(2)))
            else:
                segments.append(('italic', m.group(3)))
            last_end = m.end()
        if last_end < len(text):
            segments.append(('plain', text[last_end:]))

        self.set_x(x)
        for seg_type, seg_text in segments:
            if seg_type == 'bold':
                self.set_font("B", "B", size_bold)
                self.set_text_color(*C_GOLD_LT)
            elif seg_type == 'italic':
                self.set_font("B", "I", size_normal)
                self.set_text_color(*C_DIM)
            else:
                self.set_font("B", "", size_normal)
                self.set_text_color(*C_TEXT)

            # Write the segment in-line
            self.write(leading, seg_text)

        return self.get_y()


# ═══════════════════════════════════════════════════════════════════════════════

def parse_blessing_content(filepath):
    """Parse the closing blessing markdown into structured sections."""
    with open(filepath, encoding="utf-8") as f:
        lines = f.readlines()

    # Strip trailing newlines but preserve content
    content_lines = [line.rstrip('\n').rstrip('\r') for line in lines]

    # Separate into two parts: before --- and after ---
    before_sep = []
    after_sep = []
    seen_sep = False
    for line in content_lines:
        if line.strip() == "---":
            seen_sep = True
            continue
        if seen_sep:
            after_sep.append(line)
        else:
            before_sep.append(line)

    return before_sep, after_sep


def render_blessing_text(pdf, lines, start_y=38):
    """Render the blessing body text with proper formatting."""
    pdf.set_y(start_y)
    x_body = M + 3
    w_body = CW - 6

    for line in lines:
        s = line.rstrip('\n').rstrip('\r')
        stripped = s.strip()
        raw = s

        if not stripped:
            pdf.ln(2.5)
            continue

        # Detect heading
        if stripped.startswith("# "):
            continue  # skip header markers

        # Check for bold-only line (e.g., **A final blessing:**)
        bold_match = re.match(r'^\*\*(.+?)\*\*$', stripped)
        if bold_match:
            pdf.set_x(x_body)
            pdf.set_font("B", "B", 10.5)
            pdf.set_text_color(*C_GOLD_LT)
            pdf.multi_cell(w_body, 6, bold_match.group(1), align="C")
            pdf.ln(1.5)
            continue

        # Check if line ends with double space (line break)
        has_line_break = s.endswith("  ")

        # Detect if this is the "—" dash intro line
        if stripped.startswith("—") or stripped.startswith("–"):
            pdf.set_x(x_body)
            pdf.set_font("B", "I", 9)
            pdf.set_text_color(*C_DIM)
            pdf.multi_cell(w_body, 5, stripped)
            pdf.ln(1.5)
            continue

        # Check for bold dash lines like "**Your healing does.**"
        if "**" in stripped and not stripped.startswith("**") and stripped.endswith("**"):
            # Mixed bold at the end
            pdf._render_mixed_text(stripped + ("  " if has_line_break else ""), x_body, w_body,
                                   size_bold=10, size_normal=9.5, leading=5.5)
            if has_line_break:
                pdf.ln(0.5)
            else:
                pdf.ln(1)
            continue

        # Regular text with possible inline bold/italic
        if "**" in stripped or "*" in stripped:
            pdf._render_mixed_text(stripped, x_body, w_body,
                                   size_bold=10, size_normal=9.5, leading=5.5)
            if has_line_break:
                pdf.ln(0.5)
            else:
                pdf.ln(1.5)
        else:
            # Plain text
            pdf.set_x(x_body)
            pdf.set_font("B", "", 9.5)
            pdf.set_text_color(*C_TEXT)
            pdf.multi_cell(w_body, 5.5, stripped)
            if has_line_break:
                pdf.ln(0.3)
            else:
                pdf.ln(1)


def build_closing_blessing_pdf():
    md_path = os.path.join(JERRY_DIR, "The Father Wound Healing Oracle — Closing Blessing & Thank You.md")
    before_sep, after_sep = parse_blessing_content(md_path)
    print(f"  Parsed blessing content: {len(before_sep)} lines before separator, {len(after_sep)} lines after")

    pdf = ClosingBlessingPDF()

    # ═══════════════════════════════════════════════════════════════════════
    # PAGE 1: COVER
    # ═══════════════════════════════════════════════════════════════════════
    pdf.add_page()
    pdf.set_fill_color(*C_BG)
    pdf.rect(0, 0, PW, PH, "F")
    pdf._bg_pattern()
    pdf._box()

    pdf.set_y(70)
    pdf.set_font("T", "", 20)
    pdf.set_text_color(*C_TEXT)
    pdf.cell(0, 9, DECK_NAME, align="C", new_x=XPos.LMARGIN, new_y=YPos.NEXT)
    pdf.ln(1)

    # Gold decorative line with diamond
    pdf._gold_rule(pdf.get_y())
    pdf.ln(8)

    pdf.set_font("B", "I", 11)
    pdf.set_text_color(*C_GOLD_LT)
    pdf.cell(0, 7, "Closing Blessing & Thank You", align="C", new_x=XPos.LMARGIN, new_y=YPos.NEXT)
    pdf.ln(3)

    pdf.set_font("B", "I", 8.5)
    pdf.set_text_color(*C_DIM)
    pdf.cell(0, 5, "A tender farewell from The Father Wound Healing Oracle", align="C",
              new_x=XPos.LMARGIN, new_y=YPos.NEXT)
    pdf.ln(12)

    # Decorative diamond row
    for i in range(11):
        pdf._diamond(26 + i * 14.8, pdf.get_y() + 2, 1)
    pdf.ln(12)

    # A gentle excerpt on the cover
    pdf.set_x(M + 12)
    pdf.set_font("B", "I", 9)
    pdf.set_text_color(*C_DIM)
    pdf.multi_cell(CW - 24, 5.5,
                   '\u201cYou have done something truly sacred.\n'
                   'You chose to face the wound instead of turning away.\u201d',
                   align="C")
    pdf.ln(8)

    pdf.set_font("T", "", 9)
    pdf.set_text_color(*C_GOLD)
    pdf.cell(0, 5, "Roacle", align="C", new_x=XPos.LMARGIN, new_y=YPos.NEXT)
    pdf.set_font("B", "I", 6.5)
    pdf.set_text_color(*C_DIM)
    pdf.cell(0, 4, "Gentle Healing Oracle Decks", align="C")

    # ═══════════════════════════════════════════════════════════════════════
    # PAGE 2: BLESSING CONTENT
    # ═══════════════════════════════════════════════════════════════════════
    pdf.add_page()
    pdf.set_fill_color(*C_BG)
    pdf.rect(0, 0, PW, PH, "F")
    pdf._bg_pattern()
    pdf._box()

    # Title bar at top of page 2
    pdf.set_xy(M, 28)
    pdf.set_font("T", "", 14)
    pdf.set_text_color(*C_TEXT)
    pdf.cell(0, 7, "Closing Blessing & Thank You", align="C", new_x=XPos.LMARGIN, new_y=YPos.NEXT)
    pdf._gold_rule(pdf.get_y() + 0.5)
    pdf.ln(4)

    # Render the "before separator" section
    render_blessing_text(pdf, before_sep, start_y=pdf.get_y())

    # Gold rule before final blessing
    pdf.ln(2)
    pdf._gold_rule(pdf.get_y() + 0.5)
    pdf.ln(3)

    # Render the "after separator" section (A final blessing...)
    render_blessing_text(pdf, after_sep, start_y=pdf.get_y())

    # Footer
    pdf._footer(y_pos=274)

    # ═══════════════════════════════════════════════════════════════════════
    # SAVE
    # ═══════════════════════════════════════════════════════════════════════
    outpath = os.path.join(JERRY_DIR, "The Father Wound Healing Oracle — Closing Blessing & Thank You.pdf")
    pdf.output(outpath)
    print(f"\n✅ Saved: {outpath}")
    return pdf.pages_count


if __name__ == "__main__":
    print(f"\n\U0001f56d\ufe0f Building Closing Blessing & Thank You — {DECK_NAME}")
    pages = build_closing_blessing_pdf()
    print(f"   Total: {pages} pages (cover + blessing content)")
    print(f"   Done!\n")
