"""
Roacle 1-Card-Per-Page PDF Template — GENERIC VERSION
Adapt for any Roacle deck: change DECK_NAME, card data, colors.
Requires: fpdf2 (pip install fpdf2)
"""

import os, math, re
from fpdf import FPDF
from fpdf.enums import XPos, YPos

# ─── CONFIGURE THESE ──────────────────────────────────────────────────────────
DECK_NAME = "The Father Wound Healing Oracle"  # ← change per deck
OUTPUT_DIR = r"C:\Users\kevin\Desktop\Rick Sanchez\Jerry"  # ← your working dir
FONT_DIR  = r"C:\Windows\Fonts"

# Fonts (fall back to Arial if Constantia/Georgia not available)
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

# Colors (Navy/Gold/Cream Roacle palette)
C_BG       = (18, 22, 50)
C_BG2      = (28, 35, 65)
C_PANEL    = (24, 30, 56)
C_BORDER   = (60, 70, 100)
C_GOLD     = (192, 158, 60)
C_GOLD_LT  = (210, 185, 90)
C_GOLD_DM  = (160, 130, 45)
C_TEXT     = (248, 238, 210)
C_TEXT_DIM = (200, 190, 165)

MARGIN = 18
CW     = 210 - 2 * MARGIN  # 174mm usable width
PAGE_W = 210
PAGE_H = 297


class PDF(FPDF):
    def __init__(self):
        super().__init__("P", "mm", "A4")
        self.set_auto_page_break(auto=False)  # manual page control
        self.add_font("T", "",  FONT_TITLE)
        self.add_font("B", "",  FONT_BODY)
        self.add_font("B", "B", FONT_BOLD)
        self.add_font("B", "I", FONT_ITAL)

    def lm(self):
        """Reset x to left margin — REQUIRED before every multi_cell()."""
        self.set_x(MARGIN)

    # ─── DRAWING PRIMITIVES ───────────────────────────────────────────────────

    def _diamond(self, cx, cy, s=2):
        self.set_fill_color(*C_GOLD)
        self.polygon([(cx, cy - s), (cx + s, cy), (cx, cy + s), (cx - s, cy)], style="F")

    def _corner_ornaments(self):
        """Gold L-shaped corner ornaments on the inner frame."""
        for (cx, cy), dx, dy in [((14, 14), 1, 1), ((196, 14), -1, 1),
                                  ((14, 283), 1, -1), ((196, 283), -1, -1)]:
            self.set_fill_color(*C_GOLD)
            self.rect(cx + dx * 0.5, cy + dy * 0.5, 4 * dx if dx > 0 else -4, 0.5, "F")
            self.rect(cx + dx * 0.5, cy + dy * 0.5, 0.5, 4 * dy if dy > 0 else -4, "F")

    def _gold_rule(self, y, cx=105):
        """Horizontal gold rule with diamond centerpiece."""
        self.set_draw_color(*C_GOLD)
        self.set_line_width(0.12)
        self.line(22, y, 188, y)
        self._diamond(cx, y, 1.3)
        self.set_draw_color(*C_BORDER)
        self.set_line_width(0.08)
        self.line(22, y + 0.6, 188, y + 0.6)

    def _cover_symbol(self, cx, cy, r=18):
        """Sacred geometry circle + diamond on cover."""
        pts = [(cx + r * math.cos(2 * math.pi * i / 36), cy + r * math.sin(2 * math.pi * i / 36)) for i in range(36)]
        self.set_draw_color(*C_GOLD)
        self.set_line_width(0.4)
        self.polygon(pts, style="D")
        r2 = r * 0.7
        pts2 = [(cx + r2 * math.cos(2 * math.pi * i / 36), cy + r2 * math.sin(2 * math.pi * i / 36)) for i in range(36)]
        self.set_draw_color(*C_GOLD_DM)
        self.set_line_width(0.2)
        self.polygon(pts2, style="D")
        s = r * 0.4
        self.set_fill_color(*C_GOLD)
        self.polygon([(cx, cy - s), (cx + s, cy), (cx, cy + s), (cx - s, cy)], style="F")
        s2 = s * 0.45
        self.set_fill_color(*C_BG)
        self.polygon([(cx, cy - s2), (cx + s2, cy), (cx, cy + s2), (cx - s2, cy)], style="F")
        for i in range(8):
            a = 2 * math.pi * i / 8
            dx, dy = (r * 0.85) * math.cos(a), (r * 0.85) * math.sin(a)
            self.set_fill_color(*C_GOLD_LT)
            self.rect(cx + dx - 0.6, cy + dy - 0.6, 1.2, 1.2, "F")

    def _bg_pattern(self):
        """Subtle vertical line watermark (call once per page)."""
        self.set_draw_color(*C_BG2)
        self.set_line_width(0.05)
        for x in range(20, 200, 12):
            self.line(x, 15, x, 282)

    # ─── COVER ────────────────────────────────────────────────────────────────

    def cover_page(self, subtitle=""):
        """Full-page cover with border, symbol, and title."""
        self.add_page()
        self.set_fill_color(*C_BG)
        self.rect(0, 0, PAGE_W, PAGE_H, "F")
        self._bg_pattern()

        # Double border frame
        self.set_draw_color(*C_BORDER)
        self.set_line_width(0.6)
        self.rect(14, 14, 182, 269)
        self.set_draw_color(*C_GOLD)
        self.set_line_width(0.18)
        self.rect(18, 18, 174, 261)
        self.set_draw_color(*C_GOLD_DM)
        self.set_line_width(0.08)
        self.rect(20, 20, 170, 257)

        # Top and bottom bars
        self.set_fill_color(*C_BORDER)
        self.rect(14, 14, 182, 2, "F")
        self.set_fill_color(*C_GOLD)
        self.rect(14, 16, 182, 0.6, "F")
        self.set_fill_color(*C_BORDER)
        self.rect(14, 281, 182, 2, "F")
        self.set_fill_color(*C_GOLD)
        self.rect(14, 279.4, 182, 0.6, "F")

        self._corner_ornaments()
        for i in range(11):
            self._diamond(26 + i * 14.8, 22.5, 1)
        self._cover_symbol(105, 85, 22)

        # Title block — CRITICAL: use new_x/new_y for line breaks
        self.set_y(118)
        self.lm()
        self.set_font("T", "", 20)
        self.set_text_color(*C_TEXT)
        self.cell(0, 9, DECK_NAME, align="C", new_x=XPos.LMARGIN, new_y=YPos.NEXT)
        self.ln(2)
        self._gold_rule(self.get_y())
        self.ln(6)

        if subtitle:
            self.lm()
            self.set_font("B", "I", 10.5)
            self.set_text_color(*C_TEXT_DIM)
            self.cell(0, 6, subtitle, align="C", new_x=XPos.LMARGIN, new_y=YPos.NEXT)
            self.ln(3)

        self.lm()
        self.set_font("B", "I", 8.5)
        self.set_text_color(*C_TEXT_DIM)
        self.cell(0, 5, "28 Gentle Oracle Cards  ·  33 Total Pages  ·  Trauma-Informed",
                  align="C", new_x=XPos.LMARGIN, new_y=YPos.NEXT)
        self.ln(8)
        for i in range(11):
            self._diamond(26 + i * 14.8, self.get_y() + 2, 1)
        self.ln(10)
        self.lm()
        self.set_font("T", "", 9)
        self.set_text_color(*C_GOLD)
        self.cell(0, 5, "Roacle", align="C", new_x=XPos.LMARGIN, new_y=YPos.NEXT)
        self.lm()
        self.set_font("B", "I", 6.5)
        self.set_text_color(*C_TEXT_DIM)
        self.cell(0, 4, "Gentle Healing Oracle Decks", align="C", new_x=XPos.LMARGIN, new_y=YPos.NEXT)

    # ─── CARD PAGE (1 card = 1 full A4 page) ─────────────────────────────────

    def make_card_page(self, num, title, affirmation, prompts):
        """Render one card per A4 page with title, affirmation, and 4 prompts."""
        self.add_page()

        # Background
        self.set_fill_color(*C_BG)
        self.rect(0, 0, PAGE_W, PAGE_H, "F")
        self._bg_pattern()

        # Outer border frame
        self.set_draw_color(*C_BORDER)
        self.set_line_width(0.6)
        self.rect(14, 14, 182, 269)
        self.set_draw_color(*C_GOLD)
        self.set_line_width(0.18)
        self.rect(18, 18, 174, 261)
        self.set_draw_color(*C_GOLD_DM)
        self.set_line_width(0.08)
        self.rect(20, 20, 170, 257)

        # Top & bottom bars
        self.set_fill_color(*C_BORDER)
        self.rect(14, 14, 182, 2, "F")
        self.set_fill_color(*C_GOLD)
        self.rect(14, 16, 182, 0.6, "F")
        self.set_fill_color(*C_BORDER)
        self.rect(14, 281, 182, 2, "F")
        self.set_fill_color(*C_GOLD)
        self.rect(14, 279.4, 182, 0.6, "F")

        # Corner ornaments + top diamonds
        self._corner_ornaments()
        for i in range(9):
            self._diamond(30 + i * 16.9, 22.5, 0.8)

        # ── Card number ──
        self.set_xy(MARGIN, 30)
        self.lm()
        self.set_font("B", "B", 9)
        self.set_text_color(*C_GOLD)
        self.cell(0, 5.5, f"Card {num}", align="C", new_x=XPos.LMARGIN, new_y=YPos.NEXT)
        self.lm()
        self._gold_rule(self.get_y())
        self.ln(4)

        # ── Card title ──
        self.lm()
        self.set_font("T", "", 14)
        self.set_text_color(*C_TEXT)
        self.multi_cell(CW, 7.5, title, align="C")
        self.ln(2)

        # ── Gold divider ──
        self.lm()
        self._gold_rule(self.get_y())
        self.ln(4)

        # ── Affirmation with gold border box ──
        # (draw border AFTER multi_cell so box auto-sizes to content)
        y0 = self.get_y()
        self.set_x(MARGIN + 4)
        self.set_font("B", "I", 10)
        self.set_text_color(*C_TEXT_DIM)
        self.multi_cell(CW - 8, 5.5, affirmation.strip())
        y1 = self.get_y()
        box_h = y1 - y0 + 3
        self.set_draw_color(*C_GOLD_DM)
        self.set_line_width(0.12)
        self.rect(MARGIN, y0, CW, box_h, "D")   # "D" = border only, no fill
        self.set_y(y1 + 3)

        # ── Prompts section ──
        self.lm()
        self._gold_rule(self.get_y())
        self.ln(3)

        for i, prompt in enumerate(prompts):
            p_num = i + 1
            y = self.get_y()
            # Number badge
            self.set_fill_color(*C_GOLD)
            self.set_text_color(*C_BG)
            self.set_font("B", "B", 8)
            badge_w = 6
            self.set_xy(MARGIN + 8 - badge_w / 2, y)
            self.cell(badge_w, 5, str(p_num), align="C")
            # Prompt text
            self.set_xy(MARGIN + 14, y)
            self.set_font("B", "", 9.5)
            self.set_text_color(*C_TEXT)
            self.multi_cell(CW - 16, 5.5, prompt.strip())
            # Separator between prompts
            if i < len(prompts) - 1:
                sep_y = self.get_y()
                self.set_draw_color(*C_BORDER)
                self.set_line_width(0.04)
                self.line(MARGIN + 14, sep_y, PAGE_W - MARGIN - 4, sep_y)
                self.ln(1.5)

        # ── Footer ──
        self.set_y(282)
        self.lm()
        self.set_font("B", "I", 6.5)
        self.set_text_color(*C_GOLD)
        self.cell(0, 3, DECK_NAME, align="C", new_x=XPos.LMARGIN, new_y=YPos.NEXT)
        self.lm()
        self.set_font("B", "I", 6)
        self.set_text_color(*C_TEXT_DIM)
        self.cell(0, 3, "Roacle — Gentle Healing Oracle Decks", align="C")
        for i in range(9):
            self._diamond(30 + i * 16.9, 275, 0.8)


# ═══════════════════════════════════════════════════════════════════════════════
# PARSING — extracts cards from the "28 Cards with Prompts.md" format
# ═══════════════════════════════════════════════════════════════════════════════

def parse_cards(md_path):
    """
    Parse a markdown file with format:
      **Card N - Title**
      Affirmation text paragraph(s)

      **Prompts**
      1. Prompt text
      2. Prompt text
      3. Prompt text
      4. Prompt text

      ---
      **Card N+1 - Title**
      ...

    Returns list of {num, title, affirmation, prompts}
    """
    cards = []
    with open(md_path, encoding="utf-8") as f:
        lines = f.readlines()

    current = None
    in_prompts = False
    prompt_buffer = []

    for line in lines:
        s = line.strip()
        m = re.match(r'\*\*Card\s+(\d+)\s*[-–—]\s*(.+?)\*\*', s)
        if m:
            if current and current["title"]:
                current["prompts"] = prompt_buffer
                cards.append(current)
            current = {
                "num": int(m.group(1)),
                "title": m.group(2).strip(),
                "affirmation": "",
                "prompts": []
            }
            in_prompts = False
            prompt_buffer = []
            continue

        if current is None:
            continue

        if s.startswith("**Prompts**"):
            in_prompts = True
            continue

        if in_prompts:
            pm = re.match(r'^\d+[\.\)]\s*(.+)', s)
            if pm:
                prompt_buffer.append(pm.group(1).strip())
            continue

        if s and not s.startswith("---") and not s.startswith("**Card") and not s.startswith("#"):
            if current["affirmation"]:
                current["affirmation"] += " " + s
            else:
                current["affirmation"] = s

    if current and current["title"]:
        current["prompts"] = prompt_buffer
        cards.append(current)

    return cards


# ═══════════════════════════════════════════════════════════════════════════════
# VERIFICATION — run after generation to check for common issues
# ═══════════════════════════════════════════════════════════════════════════════

def verify_pdf(pdf_path):
    """Check for markdown leftovers, merged words, and edge overflows."""
    import fitz
    doc = fitz.open(pdf_path)
    issues = 0
    for i, page in enumerate(doc):
        text = page.get_text()
        for marker in ['**', '__']:
            if marker in text:
                print(f"  ❌ p{i+1}: markdown '{marker}' found")
                issues += 1
        merged = re.findall(r'[a-z][A-Z][a-z]', text)
        if merged:
            print(f"  ❌ p{i+1}: merged words {merged[:3]}")
            issues += 1
        pw, ph = page.rect.width, page.rect.height
        blocks = [b for b in page.get_text('dict')['blocks'] if b['type'] == 0]
        overflow = sum(1 for b in blocks if b['bbox'][2] > pw - 5 or b['bbox'][3] > ph - 5)
        if overflow:
            print(f"  ⚠ p{i+1}: {overflow} blocks near page edge")
            issues += 1
    doc.close()
    if issues == 0:
        print("  ✅ PDF verification passed (no issues)")
    return issues
