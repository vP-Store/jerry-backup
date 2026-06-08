"""
Roacle Product v1 Generator — The Father Wound Healing Oracle
33 pages in 89×127 mm (3.5×5″) format, matching the v3 product pattern.
"""

import os, math, textwrap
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

# Colors
C_BG      = (18, 22, 50)
C_BG2     = (28, 35, 65)
C_GOLD    = (192, 158, 60)
C_GOLD_LT = (210, 185, 90)
C_GOLD_DM = (160, 130, 45)
C_TEXT    = (248, 238, 210)
C_DIM     = (200, 190, 165)
C_BORDER  = (60, 70, 100)

# Page: 89×127 mm
PW = 89
PH = 127
MARGIN = 5
CW = PW - 2 * MARGIN  # 79 mm


class PDF(FPDF):
    def __init__(self):
        super().__init__("P", "mm", (89, 127))
        self.set_auto_page_break(auto=False)
        self.add_font("T", "",  FONT_TITLE)
        self.add_font("B", "",  FONT_BODY)
        self.add_font("B", "B", FONT_BOLD)
        self.add_font("B", "I", FONT_ITAL)

    def lm(self):
        self.set_x(MARGIN)

    def _diamond(self, cx, cy, s=1.5):
        self.set_fill_color(*C_GOLD)
        self.polygon([(cx, cy - s), (cx + s, cy), (cx, cy + s), (cx - s, cy)], style="F")

    def _gold_rule(self, y, w=0.1):
        self.set_draw_color(*C_GOLD)
        self.set_line_width(w)
        self.line(MARGIN, y, PW - MARGIN, y)
        self.set_draw_color(*C_BORDER)
        self.set_line_width(w * 0.5)
        self.line(MARGIN, y + 0.5, PW - MARGIN, y + 0.5)

    def _full_page_box(self):
        """Draw the standard border frame for every page."""
        self.set_draw_color(*C_BORDER)
        self.set_line_width(0.5)
        self.rect(3, 3, PW - 6, PH - 6)
        self.set_draw_color(*C_GOLD)
        self.set_line_width(0.12)
        self.rect(5, 5, PW - 10, PH - 10)

    # ─── COVER ───────────────────────────────────────────────────────────────
    def cover_page(self):
        self.add_page()
        self.set_fill_color(*C_BG)
        self.rect(0, 0, PW, PH, "F")
        self._full_page_box()

        # Top & bottom bars
        self.set_fill_color(*C_BORDER)
        self.rect(3, 3, PW - 6, 1.5, "F")
        self.set_fill_color(*C_GOLD)
        self.rect(3, 4.5, PW - 6, 0.4, "F")
        self.set_fill_color(*C_BORDER)
        self.rect(3, PH - 4.5, PW - 6, 1.5, "F")
        self.set_fill_color(*C_GOLD)
        self.rect(3, PH - 5.5, PW - 6, 0.4, "F")

        # Title block at ~top
        self.set_y(18)
        self.set_font("T", "", 11)
        self.set_text_color(*C_TEXT)
        self.cell(0, 5, DECK_NAME, align="C", new_x=XPos.LMARGIN, new_y=YPos.NEXT)
        self.ln(1)
        self._gold_rule(self.get_y(), 0.08)
        self.ln(2)

        self.set_font("B", "I", 5.5)
        self.set_text_color(*C_DIM)
        self.cell(0, 3, "28 Cards for Healing the Father Wound", align="C",
                  new_x=XPos.LMARGIN, new_y=YPos.NEXT)
        self.ln(4)

        self.set_font("B", "I", 4.5)
        self.set_text_color(*C_GOLD)
        self.cell(0, 3, "Roacle — Gentle Healing Oracle Decks", align="C",
                  new_x=XPos.LMARGIN, new_y=YPos.NEXT)

    # ─── SUPPORT PAGES ───────────────────────────────────────────────────────
    def welcome_page(self):
        self.add_page()
        self._make_page_bg()
        self._full_page_box()
        self._heading("W E L C O M E")
        self._body("Dear one,\n"
                    "Welcome to this gentle space of healing. The Father Wound is deeply tender territory. "
                    "The longing for approval, the feeling of never being quite enough, the silence where "
                    "encouragement should have been — you have carried this for so long. This deck is "
                    "here to walk beside you as you explore that wound with softness instead of force. "
                    "There is nothing you need to fix. There is nothing you need to figure out. Simply "
                    "let these cards meet you where you are.\n\n"
                    "You are not broken. You are healing.")

    def howtouse_page(self):
        self.add_page()
        self._make_page_bg()
        self._full_page_box()
        self._heading("H O W  T O  U S E  T H I S  D E C K")
        self._subheading("Working Gently With This Deck")
        self._bullet("Draw a card each morning and sit with its message for a few breaths.")
        self._bullet("Place a card where you can see it throughout the day as a gentle reminder.")
        self._bullet("Use the 4 prompts on each card for journaling or quiet reflection.")
        self._bullet("Group cards by theme (see Contents) for deeper exploration.")
        self._bullet("Move at your own pace. Some cards may stir emotion — that is welcome.")
        self._subheading("Daily Practice")
        self._bullet("Pull one card and let it guide your journaling for the day.")
        self._bullet("Pair with the Gentle Recovery Journal for 30 days of structured healing.")
        self._bullet("Return to cards that feel heavy — healing is not linear.")

    def contents_page(self):
        self.add_page()
        self._make_page_bg()
        self._full_page_box()
        self._heading("C O N T E N T S")
        self._subheading("Five Healing Themes")
        themes = [
            (6, "WOUND AWARENESS", "Recognizing the father wound and its patterns"),
            (6, "GENTLE REPARENTING", "Offering yourself the love you needed"),
            (6, "RELEASING THE PAST", "Letting go of shame, guilt, and expectation"),
            (5, "CLAIMING YOURSELF", "Choosing your own worth and voice"),
            (5, "HEALING & NEW BEGINNINGS", "Forgiveness, peace, and a new chapter"),
        ]
        for n, title, desc in themes:
            y = self.get_y()
            self.set_xy(MARGIN + 2, y)
            self.set_font("T", "", 7)
            self.set_text_color(*C_GOLD)
            self.cell(12, 4, str(n), align="C")
            self.set_x(MARGIN + 16)
            self.set_font("B", "B", 6)
            self.set_text_color(*C_TEXT)
            self.cell(0, 3.5, title, new_x=XPos.LMARGIN, new_y=YPos.NEXT)
            self.set_x(MARGIN + 16)
            self.set_font("B", "I", 5)
            self.set_text_color(*C_DIM)
            self.multi_cell(CW - 16, 3, desc)
            self.ln(0.5)

    def closing_page(self):
        self.add_page()
        self._make_page_bg()
        self._full_page_box()
        self._heading("A  C L O S I N G  B L E S S I N G")
        self._body(
            "May You Find Your Way Home to Yourself\n\n"
            "May every card remind you that you were never the problem. "
            "May the wound you carry gently transform into wisdom, and may the silence "
            "you once feared become a place of rest.\n\n"
            "You have always been worthy of love, exactly as you are. "
            "You are not broken. You are becoming.\n\n"
            "Thank you for choosing to heal. The world needs more of your tender courage."
        )

    # ─── CARD PAGES ──────────────────────────────────────────────────────────
    def card_page(self, theme_name, num, title, affirmation):
        self.add_page()
        self._make_page_bg()
        self._full_page_box()

        # Theme header bar at top
        self.set_fill_color(*C_BORDER)
        self.rect(5, 5, PW - 10, 5, "F")
        self.set_xy(7, 5.5)
        self.set_font("B", "B", 4.5)
        self.set_text_color(*C_GOLD)
        self.cell(0, 2.5, theme_name, align="C", new_x=XPos.LMARGIN, new_y=YPos.NEXT)

        # Card number
        self.set_xy(MARGIN, 13)
        self.set_font("B", "I", 4.5)
        self.set_text_color(*C_GOLD_DM)
        self.cell(0, 2.5, f"Card {num}", align="C", new_x=XPos.LMARGIN, new_y=YPos.NEXT)

        # Card title
        self.set_font("T", "", 8)
        self.set_text_color(*C_TEXT)
        self.multi_cell(CW, 4.5, title, align="C")
        self.ln(0.5)
        self._gold_rule(self.get_y(), 0.06)

        # Affirmation
        y_aff = self.get_y() + 1.5
        self.set_xy(MARGIN + 2, y_aff)
        self.set_font("B", "I", 5)
        self.set_text_color(*C_DIM)
        self.multi_cell(CW - 4, 3.5, affirmation.strip())

        # Separator
        y_after = self.get_y()
        if y_after < 100:
            y_div = y_after + 1.5
        else:
            y_div = y_after - 1
        self._gold_rule(y_div, 0.06)

        # Prompts
        prompts_y = y_div + 2.5
        prompts_text = self._get_prompts_for_card(num)
        self.set_xy(MARGIN + 2, prompts_y)
        self.set_font("B", "I", 4.5)
        self.set_text_color(*C_DIM)
        self.cell(0, 2, "Gentle Prompts:", align="L", new_x=XPos.LMARGIN, new_y=YPos.NEXT)
        self.ln(0.3)

        for i, p in enumerate(prompts_text[:4]):
            y = self.get_y()
            # Number bullet
            self.set_fill_color(*C_GOLD)
            self.set_text_color(*C_BG)
            self.set_font("B", "B", 4)
            self.set_xy(MARGIN + 3, y)
            self.cell(3, 2.5, str(i+1), align="C")
            # Prompt
            self.set_xy(MARGIN + 8, y)
            self.set_font("B", "", 4.5)
            self.set_text_color(*C_TEXT)
            self.multi_cell(CW - 12, 3, p.strip())
            self.ln(0.3)

        # Footer
        self.set_y(PH - 7)
        self.set_font("B", "I", 3.5)
        self.set_text_color(*C_GOLD)
        self.cell(0, 2, DECK_NAME, align="C")

    # ─── HELPERS ─────────────────────────────────────────────────────────────
    def _make_page_bg(self):
        self.set_fill_color(*C_BG)
        self.rect(0, 0, PW, PH, "F")

    def _heading(self, text):
        self.set_y(10)
        self.set_font("T", "", 7.5)
        self.set_text_color(*C_TEXT)
        self.cell(0, 4.5, text, align="C", new_x=XPos.LMARGIN, new_y=YPos.NEXT)
        self._gold_rule(self.get_y(), 0.06)
        self.ln(1.5)

    def _subheading(self, text):
        self.ln(0.5)
        self.set_font("B", "B", 5.5)
        self.set_text_color(*C_GOLD_LT)
        self.cell(0, 3.5, text, new_x=XPos.LMARGIN, new_y=YPos.NEXT)
        self.ln(0.5)

    def _body(self, text):
        self.lm()
        self.set_font("B", "I", 5)
        self.set_text_color(*C_DIM)
        self.multi_cell(CW, 3.5, text)
        self.ln(1)

    def _bullet(self, text):
        y = self.get_y()
        self.set_fill_color(*C_GOLD)
        self.rect(MARGIN, y + 1, 1, 1, "F")
        self.set_x(MARGIN + 3)
        self.set_font("B", "", 5)
        self.set_text_color(*C_TEXT)
        self.multi_cell(CW - 5, 3.2, text)

    def _get_prompts_for_card(self, num):
        """Retrieve 4 prompts from the prompts MD file."""
        if not hasattr(self, '_prompts_cache'):
            self._prompts_cache = {}
            prompts_path = os.path.join(JERRY_DIR, "The Father Wound Healing Oracle — 28 Cards with Prompts.md")
            if os.path.exists(prompts_path):
                with open(prompts_path, encoding="utf-8") as f:
                    content = f.read()
                sections = content.split("**Card ")
                for sec in sections:
                    if "–" not in sec:
                        continue
                    try:
                        card_num = int(sec.split("**")[0].strip().split()[0])
                    except (ValueError, IndexError):
                        continue
                    prompts = []
                    in_prompts = False
                    for line in sec.split("\n"):
                        s = line.strip()
                        if s == "**Prompts**":
                            in_prompts = True
                            continue
                        if in_prompts and s.startswith("---"):
                            break
                        if in_prompts:
                            import re
                            m = re.match(r'^\d+[\.\)]\s*(.+)', s)
                            if m:
                                prompts.append(m.group(1))
                    self._prompts_cache[card_num] = prompts[:4]
        return self._prompts_cache.get(num, ["What does this card mean for you today?",
                                               "Where in your life does this theme show up?",
                                               "What would gentleness look like here?",
                                               "Write one sentence of self-compassion."])


# ═══════════════════════════════════════════════════════════════════════════════

# The 28 cards with themes
CARDS = [
    # THEME 1: WOUND AWARENESS (6 cards)
    ("WOUND AWARENESS", 1, "Gentle Acceptance", "You were never a disappointment. You were a child who needed love, guidance, and the safety of being seen. Today I welcome every part of you with open arms."),
    ("WOUND AWARENESS", 2, "I Am Not His Disappointment", "I release the weight of his expectations. My worth is not measured by his approval or his silence. I am enough, whether he sees it or not."),
    ("WOUND AWARENESS", 3, "Soft Inner Child", "The little one inside me is safe now. I hold them with the gentleness they always longed for — not as a fix, but as a loving presence."),
    ("WOUND AWARENESS", 4, "I Deserved Protection", "I deserved to feel safe, sheltered, and valued. What I did not receive, I now give to myself — tenderly, consistently, without condition."),
    ("WOUND AWARENESS", 5, "Healing the Inner Critic", "The voice that echoes his words is not the truth. I breathe, I pause, and I choose a kinder voice — one that says 'You are doing enough.'"),
    ("WOUND AWARENESS", 6, "Breaking Generational Patterns", "With love and awareness, I choose a new way. I heal the masculine wound in me — not with force, but with softness and courage."),

    # THEME 2: GENTLE REPARENTING (6 cards)
    ("GENTLE REPARENTING", 7, "Tender Reparenting", "I speak to myself with the warmth and patience a loving father would offer. I am learning to hold myself with steady, gentle strength."),
    ("GENTLE REPARENTING", 8, "Releasing Shame", "The shame I carried was never mine to hold. I set it down with love. I am not what was done to me or what was withheld from me."),
    ("GENTLE REPARENTING", 9, "You Are Safe to Feel", "All your emotions are welcome here. The anger, the grief, the longing — I hold space for every part of you. Nothing is too much."),
    ("GENTLE REPARENTING", 10, "Worth Beyond Achievement", "My value does not depend on what I accomplish, earn, or prove. I am worthy simply because I exist. That has always been true."),
    ("GENTLE REPARENTING", 11, "The Inner Child's Voice", "I hear you now. I see you now. You no longer have to be small, perfect, or quiet to be loved. Your voice matters."),
    ("GENTLE REPARENTING", 12, "Self-Compassion", "I offer myself the kindness I always wished to receive from him. I hold my wounded parts with tenderness instead of judgment."),

    # THEME 3: RELEASING THE PAST (6 cards)
    ("RELEASING THE PAST", 13, "Letting Go of Perfection", "I am allowed to stumble, to rest, to be unfinished — and still be deeply worthy of love and belonging."),
    ("RELEASING THE PAST", 14, "Healing the Father Wound", "I turn toward this wound not to fix it, but to hold it with compassion. Every tear, every unmet need — I see you, and I stay."),
    ("RELEASING THE PAST", 15, "I Am Enough", "I was always enough. I am enough today. I will always be enough — not because of what I do, but because of who I am."),
    ("RELEASING THE PAST", 16, "Gentle Boundaries", "Saying no is an act of love toward the parts of me that were taught to say yes at their own expense. I protect my tender heart."),
    ("RELEASING THE PAST", 17, "Releasing Abandonment", "I release the fear of being left, unseen, or unworthy of attention. I stay with myself now. I am my own safe home."),
    ("RELEASING THE PAST", 18, "Fathering Myself", "I give myself the steady presence, the encouraging word, the quiet pride I needed. I am learning to be my own anchor."),

    # THEME 4: CLAIMING YOURSELF (6 cards)
    ("CLAIMING YOURSELF", 19, "Emotional Permission", "I am allowed to feel anger. I am allowed to grieve. I am allowed to be soft and strong at the same time. My emotions are valid."),
    ("CLAIMING YOURSELF", 20, "Inner Child Letter", "Dear one, I am here now. I will not abandon you to protect his feelings. I will not make you small to keep the peace. You are safe with me."),
    ("CLAIMING YOURSELF", 21, "Generational Healing", "I am the one who holds the thread of this wound and gently, lovingly, chooses to weave something new. I heal for myself and for those who come after me."),
    ("CLAIMING YOURSELF", 22, "Soft Strength", "True strength is not hardness. It is the courage to feel, the willingness to be tender, and the grace to hold myself with love."),
    ("CLAIMING YOURSELF", 23, "I Choose Myself", "I no longer abandon myself in the hope of being chosen. I choose me — softly, fully, and without apology."),

    # THEME 5: HEALING & NEW BEGINNINGS (4 cards)
    ("HEALING & NEW BEGINNINGS", 24, "Forgiveness at My Pace", "I forgive when I am ready — not before, not because I should, but because I have held this long enough. There is no rush. Only love."),
    ("HEALING & NEW BEGINNINGS", 25, "The Wound Is Not My Identity", "I am so much more than what I did not receive, than the harsh words, than the silence. My story is still being written — by me."),
    ("HEALING & NEW BEGINNINGS", 26, "Receiving Love", "Slowly, safely, I open my heart to receive the love I deserve. Not because someone finally gives it — but because I am ready to let it in."),
    ("HEALING & NEW BEGINNINGS", 27, "Inner Peace", "I return home to myself with gentleness and compassion. In the quiet, I find the steady presence I always needed. I am my own peace."),
    ("HEALING & NEW BEGINNINGS", 28, "New Beginning", "Today I begin again — with softness, with love, with hope. The father wound does not get the final word. My healing does."),
]


def build_product_v1():
    pdf = PDF()

    # Cover
    pdf.cover_page()

    # Welcome
    pdf.welcome_page()

    # How to Use
    pdf.howtouse_page()

    # Contents
    pdf.contents_page()

    # 28 Cards
    for i, (theme, num, title, aff) in enumerate(CARDS):
        pdf.card_page(theme, num, title, aff)
        if (i + 1) % 7 == 0:
            print(f"  ... cards {i-5}-{i+1} done")

    # Closing Blessing
    pdf.closing_page()

    outpath = os.path.join(JERRY_DIR, "The Father Wound Healing Oracle — Product v1.pdf")
    pdf.output(outpath)
    print(f"\n✅ Saved: {outpath}")
    print(f"   Total: {pdf.pages_count} pages")
    return pdf.pages_count


if __name__ == "__main__":
    print(f"\n📦 Building The Father Wound Healing Oracle — Product v1")
    print(f"   Format: 89×127 mm (3.5×5″), 33 pages\n")
    pages = build_product_v1()
    print(f"\n🎉 Product v1 complete! {pages} pages.\n")
