"""
Roacle Welcome Guide — The Father Wound Healing Oracle
A5 (148×210mm), 3 pages: cover + welcome + how to use / note
Navy/gold theme matching Product v1 and Ritual Companion.
"""

import os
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

# Colors — matching Product v1 and Ritual Companion
C_BG      = (18, 22, 50)
C_GOLD    = (192, 158, 60)
C_GOLD_LT = (210, 185, 90)
C_GOLD_DM = (160, 130, 45)
C_TEXT    = (248, 238, 210)
C_DIM     = (200, 190, 165)
C_BORDER  = (60, 70, 100)

# A5: 148×210 mm
PW = 148
PH = 210
M  = 10
CW = PW - 2 * M  # 128 mm


class WelcomePDF(FPDF):
    def __init__(self):
        super().__init__("P", "mm", (PW, PH))
        self.set_auto_page_break(auto=False)
        self.add_font("T", "",  FONT_TITLE)
        self.add_font("B", "",  FONT_BODY)
        self.add_font("B", "B", FONT_BOLD)
        self.add_font("B", "I", FONT_ITAL)

    def lm(self):
        self.set_x(M)

    # ─── DECORATIVE PRIMITIVES ──────────────────────────────────────────────

    def _diamond(self, cx, cy, s=1.5):
        self.set_fill_color(*C_GOLD)
        self.polygon([(cx, cy - s), (cx + s, cy), (cx, cy + s), (cx - s, cy)], style="F")

    def _gold_rule(self, y, w=0.12):
        """Horizontal gold line with diamond at centre, plus thin border line below."""
        self.set_draw_color(*C_GOLD)
        self.set_line_width(w)
        self.line(M, y, PW - M, y)
        self._diamond(PW / 2, y, 1.3)
        self.set_draw_color(*C_BORDER)
        self.set_line_width(w * 0.6)
        self.line(M, y + 0.6, PW - M, y + 0.6)

    def _double_border(self):
        """Double frame with corner ornaments, matching Ritual Companion style scaled to A5."""
        # Outer border
        self.set_draw_color(*C_BORDER)
        self.set_line_width(0.6)
        self.rect(8, 8, PW - 16, PH - 16)
        # Inner gold border
        self.set_draw_color(*C_GOLD)
        self.set_line_width(0.18)
        self.rect(11, 11, PW - 22, PH - 22)
        # Innermost fine border
        self.set_draw_color(*C_GOLD_DM)
        self.set_line_width(0.08)
        self.rect(13, 13, PW - 26, PH - 26)

        # Top & bottom gold bars
        self.set_fill_color(*C_BORDER)
        self.rect(8, 8, PW - 16, 2, "F")
        self.set_fill_color(*C_GOLD)
        self.rect(8, 10, PW - 16, 0.5, "F")
        self.set_fill_color(*C_BORDER)
        self.rect(8, PH - 10, PW - 16, 2, "F")
        self.set_fill_color(*C_GOLD)
        self.rect(8, PH - 11.5, PW - 16, 0.5, "F")

        # Corner ornaments (L-shaped brackets)
        for (cx, cy), dx, dy in [
            ((8, 8), 1, 1),
            ((PW - 8, 8), -1, 1),
            ((8, PH - 8), 1, -1),
            ((PW - 8, PH - 8), -1, -1),
        ]:
            self.set_fill_color(*C_GOLD)
            arm_len = 4
            self.rect(cx + dx * 0.3, cy + dy * 0.3, arm_len * dx if dx > 0 else -arm_len, 0.5, "F")
            self.rect(cx + dx * 0.3, cy + dy * 0.3, 0.5, arm_len * dy if dy > 0 else -arm_len, "F")

        # Row of small diamonds near top (below top bar)
        n_diamonds = 9
        spacing = (PW - 2 * M) / (n_diamonds - 1)
        for i in range(n_diamonds):
            self._diamond(M + i * spacing, 16, 0.7)

    def _page_bg(self):
        self.set_fill_color(*C_BG)
        self.rect(0, 0, PW, PH, "F")

    # ─── PAGE 1: COVER ──────────────────────────────────────────────────────

    def cover_page(self):
        self.add_page()
        self._page_bg()
        self._double_border()

        # Deck name
        self.set_y(68)
        self.set_font("T", "", 16)
        self.set_text_color(*C_TEXT)
        self.multi_cell(CW, 8.5, DECK_NAME, align="C")
        self.ln(1)

        # Decorative rule
        self._gold_rule(self.get_y(), 0.12)
        self.ln(6)

        # Subtitle
        self.set_font("B", "I", 8.5)
        self.set_text_color(*C_DIM)
        self.cell(0, 5.5, "Your gentle journey begins here", align="C",
                  new_x=XPos.LMARGIN, new_y=YPos.NEXT)
        self.ln(3)

        # Small gold diamond row below subtitle
        self.set_y(self.get_y() + 2)
        sub_diamonds = 5
        sub_spacing = 8
        start_x = (PW - (sub_diamonds - 1) * sub_spacing) / 2
        for i in range(sub_diamonds):
            self._diamond(start_x + i * sub_spacing, self.get_y(), 0.8)

        self.ln(12)

        # Brand line
        self.set_font("B", "I", 6.5)
        self.set_text_color(*C_GOLD)
        self.cell(0, 4, "Roacle — Gentle Healing Oracle Decks", align="C",
                  new_x=XPos.LMARGIN, new_y=YPos.NEXT)

        # Bottom diamond row
        n_bottom = 9
        sp_bottom = (PW - 2 * M) / (n_bottom - 1)
        for i in range(n_bottom):
            self._diamond(M + i * sp_bottom, PH - 16, 0.7)

    # ─── PAGE 2: WELCOME CONTENT ────────────────────────────────────────────

    def welcome_page(self):
        self.add_page()
        self._page_bg()
        self._double_border()

        # Title
        self.set_y(18)
        self.set_font("T", "", 9)
        self.set_text_color(*C_TEXT)
        self.cell(0, 5, "W E L C O M E   G U I D E", align="C",
                  new_x=XPos.LMARGIN, new_y=YPos.NEXT)
        self._gold_rule(self.get_y() + 1)
        self.ln(3)

        # Welcome letter text
        body_x = M + 3
        body_w = CW - 6

        self.set_x(body_x)
        self.set_font("B", "I", 6.5)
        self.set_text_color(*C_GOLD)
        self.cell(0, 3.5, "My dear one,", align="L",
                  new_x=XPos.LMARGIN, new_y=YPos.NEXT)
        self.ln(1.5)

        self.set_x(body_x)
        self.set_font("B", "", 5.8)
        self.set_text_color(*C_TEXT)
        body_text = (
            "Welcome to this gentle space of healing.\n\n"
            "The Father Wound is deeply tender territory. "
            "The longing for approval, the feeling of never being quite enough, "
            "the silence that asked more questions than it answered, "
            "the criticism that settled into your bones — "
            "these are not signs that something is wrong with you. "
            "They are echoes of what was missing. And they can be held, "
            "softened, and healed — at your own pace, in your own way."
        )
        self.multi_cell(body_w, 3.5, body_text)
        self.ln(1.5)

        self.set_x(body_x)
        self.set_font("B", "I", 5.8)
        self.set_text_color(*C_DIM)
        self.multi_cell(
            body_w, 3.5,
            "This deck was created with deep love and reverence for "
            "the part of you that tried so hard to be seen, valued, and loved "
            "by your father — and for the tender healing that begins when you "
            "learn to offer those things to yourself."
        )

        # Bottom diamond row
        n_diamonds = 9
        spacing = (PW - 2 * M) / (n_diamonds - 1)
        for i in range(n_diamonds):
            self._diamond(M + i * spacing, PH - 16, 0.7)

    # ─── PAGE 3: HOW TO USE / NOTE ──────────────────────────────────────────

    def howtouse_page(self):
        self.add_page()
        self._page_bg()
        self._double_border()

        body_x = M + 3
        body_w = CW - 6

        # Heading
        self.set_y(18)
        self.set_font("T", "", 9)
        self.set_text_color(*C_TEXT)
        self.cell(0, 5, "H O W   T O   U S E   T H I S   D E C K", align="C",
                  new_x=XPos.LMARGIN, new_y=YPos.NEXT)
        self._gold_rule(self.get_y() + 1)
        self.ln(3)

        # How to use bullets
        bullet_items = [
            "Draw one card when you feel ready, not when you feel forced",
            "Read the message as if speaking to the younger part of yourself",
            "Use the journal prompts with compassion, not pressure",
            "Let the rituals hold you, not fix you",
            "Move at your own pace. This is not a race. It is a returning.",
        ]

        for item in bullet_items:
            y = self.get_y()
            # Gold dot
            self.set_fill_color(*C_GOLD)
            self.rect(body_x, y + 1.2, 1.2, 1.2, "F")
            # Text
            self.set_x(body_x + 3.5)
            self.set_font("B", "", 5.8)
            self.set_text_color(*C_TEXT)
            self.multi_cell(body_w - 4.5, 3.5, item)
            self.ln(0.8)

        self.ln(2)

        # Closing reassurance
        self._gold_rule(self.get_y(), 0.10)
        self.ln(3)

        self.set_x(body_x)
        self.set_font("B", "I", 5.8)
        self.set_text_color(*C_GOLD)
        reassurance = (
            "You are safe here.\n"
            "You are held here.\n"
            "You are finally allowed to be exactly as you are — "
            "no proving, no performing, no earning."
        )
        self.multi_cell(body_w, 3.5, reassurance, align="C")
        self.ln(2.5)

        self.set_x(body_x)
        self.set_font("B", "I", 5.5)
        self.set_text_color(*C_DIM)
        self.multi_cell(
            body_w, 3.2,
            "With so much love,\n"
            "Your gentle guide on this journey",
            align="C"
        )

        # ── Separator ──
        y_now = self.get_y()
        if y_now < PH - 45:
            self.set_y(y_now + 2)
        else:
            self.set_y(self.get_y() + 1)

        self._gold_rule(self.get_y(), 0.08)
        self.ln(2.5)

        # Important Note heading
        self.set_x(body_x)
        self.set_font("T", "", 7)
        self.set_text_color(*C_GOLD_LT)
        self.cell(0, 4, "I M P O R T A N T   N O T E", align="C",
                  new_x=XPos.LMARGIN, new_y=YPos.NEXT)
        self.ln(1.5)

        self.set_x(body_x)
        self.set_font("B", "I", 5.8)
        self.set_text_color(*C_DIM)
        self.multi_cell(
            body_w, 3.5,
            "Father wound work can bring up deep emotions — grief, anger, "
            "longing, confusion. Please honor your nervous system. Take breaks "
            "when needed. Consider working alongside a trauma-informed "
            "therapist if the feelings become overwhelming."
        )
        self.ln(1.5)

        self.set_x(body_x)
        self.set_font("B", "B", 6)
        self.set_text_color(*C_TEXT)
        self.multi_cell(
            body_w, 3.5,
            "You are doing sacred work.\n"
            "Thank you for choosing to heal.",
            align="C"
        )

        # Bottom diamond row
        n_diamonds = 9
        spacing = (PW - 2 * M) / (n_diamonds - 1)
        for i in range(n_diamonds):
            self._diamond(M + i * spacing, PH - 16, 0.7)


# ═══════════════════════════════════════════════════════════════════════════════

def build_welcome_guide():
    pdf = WelcomePDF()

    # Page 1: Cover
    pdf.cover_page()
    print(f"  Page {pdf.pages_count}: Cover")

    # Page 2: Welcome content
    pdf.welcome_page()
    print(f"  Page {pdf.pages_count}: Welcome content")

    # Page 3: How to Use / Important Note
    pdf.howtouse_page()
    print(f"  Page {pdf.pages_count}: How to use / Important note")

    outpath = os.path.join(JERRY_DIR, f"{DECK_NAME} — Welcome Guide.pdf")
    pdf.output(outpath)
    print(f"\n✅ Saved: {outpath}")
    print(f"   Pages: {pdf.pages_count}")
    return pdf.pages_count


if __name__ == "__main__":
    print(f"\n📖 Building Welcome Guide — {DECK_NAME}")
    print(f"   Format: A5 (148×210 mm), 3 pages\n")
    pages = build_welcome_guide()
    print(f"\n🎉 Done! {pages} pages.\n")
