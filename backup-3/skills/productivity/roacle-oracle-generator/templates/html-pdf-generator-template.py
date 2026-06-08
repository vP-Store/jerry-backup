#!/usr/bin/env python3
"""
Roacle Oracle — HTML/CSS PDF Generator (Playwright)
Template for generating beautiful deck PDFs using HTML+CSS rendered via Chromium.

Usage:
  1. Edit DECK_NAME and ALL_CARDS at the top
  2. Run: python3 html-pdf-generator-template.py [output_dir]
  3. Finds CSS from ../references/html-css-design-system.css or local path

Requires: playwright, Chromium browser installed
  uv pip install playwright
  python -m playwright install chromium
"""

import os
import sys
from pathlib import Path
from playwright.sync_api import sync_playwright

# ═══════════ EDIT THESE ═══════════════════════════════════════
DECK_NAME = "My Oracle Deck"

ALL_CARDS = [
    # (Theme, Title, Affirmation, [4 prompts])
    ("Gentle Beginnings", "Opening to Softness",
     "I allow life to meet me gently.",
     ["What would softness feel like today?",
      "Where in your body do you feel the need to relax?",
      "Name one small way to comfort yourself.",
      "What would gentleness say to you?"]),
]

RITUALS = [
    (1, "Sample Ritual",
     "Find a quiet space.\nClose your eyes.\nBreathe."),
]

JOURNAL_PROMPTS = [
    ("Day Title", "Journal prompt question?"),
]

# ═══════════ CSS PATH ═════════════════════════════════════════
# Resolve CSS relative to this script or the skill's references/
SCRIPT_DIR = Path(__file__).parent.resolve()
CSS_CANDIDATES = [
    SCRIPT_DIR / "roacle_design.css",
    SCRIPT_DIR / ".." / "references" / "html-css-design-system.css",
    SCRIPT_DIR.parent / "references" / "html-css-design-system.css",
]
CSS_PATH = None
for c in CSS_CANDIDATES:
    if c.exists():
        CSS_PATH = c
        break
if not CSS_PATH:
    print("ERROR: Cannot find roacle_design.css. Tried:")
    for c in CSS_CANDIDATES:
        print("  - " + str(c))
    sys.exit(1)

# ═══════════ HTML BUILDERS ═══════════════════════════════════

def wrap_html(body_pages, compact=False):
    extra = " compact" if compact else ""
    page_divs = []
    for page in body_pages:
        page_divs.append(
            '<div class="page' + extra + '">\n'
            '  <div class="gold-frame">\n'
            '    <span class="gold-frame-corner-tl">&#9670;</span>\n'
            '    <span class="gold-frame-corner-tr">&#9670;</span>\n'
            '    <span class="gold-frame-corner-bl">&#9670;</span>\n'
            '    <span class="gold-frame-corner-br">&#9670;</span>\n'
            '  </div>\n'
            '  <div class="content-area">\n' + page + '\n  </div>\n'
            '</div>'
        )
    css = CSS_PATH.read_text(encoding="utf-8")
    joined = "\n".join(page_divs)
    return (
        '<!DOCTYPE html>\n<html lang="en">\n<head>\n'
        '<meta charset="utf-8">\n<style>' + css + '</style>\n'
        '</head>\n<body>\n' + joined + '\n</body>\n</html>'
    )

def cover_html(title, subtitle="An Oracle Deck"):
    return (
        '<div class="cover">'
        '<div class="cover-decoration">&#10022; &#10022; &#10022;</div>'
        '<h1 class="cover-title">' + title + '</h1>'
        '<p class="cover-subtitle">' + subtitle + '</p>'
        '<div class="cover-divider"></div>'
        '<p class="cover-meta">A 28-Card Oracle Deck</p>'
        '</div>'
    )

def card_html(theme, card_title, affirmation, prompts):
    lis = "".join("<li>" + p + "</li>" for p in prompts)
    return (
        '<div class="card-page">'
        '<div class="card-number">' + theme + '</div>'
        '<h2 class="card-title">' + card_title + '</h2>'
        '<div class="card-divider"></div>'
        '<p class="card-affirmation">"' + affirmation + '"</p>'
        '<div class="card-prompts">'
        '<h4>Gentle Prompts for Reflection</h4>'
        '<ol>' + lis + '</ol>'
        '</div></div>'
    )

def welcome_page1():
    return (
        '<div class="welcome-section" style="padding-top:5mm;">'
        '<h2>Welcome to ' + DECK_NAME + '</h2>'
        '<p>Dear gentle heart,</p>'
        '<p>You hold in your hands a companion for your inner journey. '
        'This oracle deck is here to accompany you, to reflect your own wisdom '
        'back to you, and to remind you of the quiet strength within.</p>'
        '<p>Each card carries an affirmation and gentle prompts for reflection. '
        'There is no right or wrong way to use them.</p>'
        '<div class="info-box">'
        '<h4>How to Use This Deck</h4>'
        '<p>Choose a card by intuition, or work through them in order. '
        'Return to the same card on different days for new meaning.</p>'
        '</div>'
        '<p>This is your space. Your pace. Your path.</p>'
        '</div>'
    )

def welcome_page2():
    return (
        '<div class="welcome-section">'
        '<h2>Your Journey Through the Cards</h2>'
        '<p>The themes of this deck mirror the natural rhythms of healing.</p>'
        '<p>Trust what resonates. Honor what arises.</p>'
        '<div class="info-box">'
        '<h4>An Important Note</h4>'
        '<p>This deck is for gentle self-reflection. If deep wounds arise, '
        'please seek professional support.</p>'
        '</div>'
        '</div>'
    )

def ritual_html(num, total, title, body):
    paras = ""
    for line in body.split("\n"):
        line = line.strip()
        if line:
            paras += "<p>" + line + "</p>"
    return (
        '<div class="ritual-page">'
        '<div class="ritual-number">Ritual ' + str(num) + ' of ' + str(total) + '</div>'
        '<h2 class="ritual-title">' + title + '</h2>'
        '<div class="decorative-border"></div>'
        '<div class="ritual-body">' + paras + '</div>'
        '</div>'
    )

def journal_html(day_str, title, prompt):
    return (
        '<div class="journal-day">'
        '<div class="journal-header">'
        '<div class="day-label">Day ' + day_str + '</div>'
        '<div class="day-title">' + title + '</div>'
        '</div>'
        '<div class="journal-prompt">' + prompt + '</div>'
        '<div class="journal-lines">'
        '<div class="journal-line"></div>'
        '<div class="journal-line"></div>'
        '<div class="journal-line"></div>'
        '</div></div>'
    )

def closing_blessing_html():
    return (
        '<div class="blessing-content">'
        '<div class="ornament-row">&#10022; &#10022; &#10022;</div>'
        '<h2>A Closing Blessing</h2>'
        '<p>You are not the wound. You are the one who holds it, '
        'who tends to it, who chooses to heal it.</p>'
        '<p>May the gentle wisdom you have found here live on in your daily moments.</p>'
        '<p>You are doing sacred work. And you are not alone.</p>'
        '<div class="ornament-row" style="margin-top:6mm;">&#10022; &#10022; &#10022;</div>'
        '</div>'
    )

# ═══════════ PDF GENERATORS ═══════════════════════════════════

def _render_pdf(html, output_path, **kwargs):
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page()
        page.set_content(html, wait_until="networkidle")
        page.pdf(path=str(output_path), print_background=True, **kwargs)
        browser.close()

def generate_compact_pdf(output_path, cards):
    pages = [cover_html(DECK_NAME)]
    for theme, title, affirmation, prompts in cards:
        pages.append(card_html(theme, title, affirmation, prompts))
    pages.append(closing_blessing_html())
    html = wrap_html(pages, compact=True)
    _render_pdf(html, output_path, width="89mm", height="127mm")

def generate_welcome_pdf(output_path):
    pages = [cover_html(DECK_NAME, "Welcome Guide"), welcome_page1(), welcome_page2()]
    html = wrap_html(pages)
    _render_pdf(html, output_path, format="a5")

def generate_cards_pdf(output_path, cards):
    pages = [cover_html(DECK_NAME, "Oracle Cards")]
    for theme, title, affirmation, prompts in cards:
        pages.append(card_html(theme, title, affirmation, prompts))
    html = wrap_html(pages)
    _render_pdf(html, output_path, format="A4")

def generate_ritual_pdf(output_path):
    total = len(RITUALS)
    pages = [cover_html(DECK_NAME, "Gentle Ritual Companion")]
    for num, title, body in RITUALS:
        pages.append(ritual_html(num, total, title, body))
    html = wrap_html(pages)
    _render_pdf(html, output_path, format="A4")

def generate_journal_pdf(output_path):
    pages = [cover_html(DECK_NAME, "30-Day Gentle Journal")]
    for i, (title, prompt) in enumerate(JOURNAL_PROMPTS, 1):
        pages.append(journal_html(str(i).zfill(2), title, prompt))
    html = wrap_html(pages)
    _render_pdf(html, output_path, format="A4")

def generate_closing_pdf(output_path):
    pages = [cover_html(DECK_NAME, "Closing Blessing"), closing_blessing_html()]
    html = wrap_html(pages)
    _render_pdf(html, output_path, format="A4")

# ═══════════ MAIN ════════════════════════════════════════════

def generate_all(output_dir):
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    print("Generating " + DECK_NAME + " PDFs via HTML+CSS...")
    print("   Cards: " + str(len(ALL_CARDS)))
    print()

    jobs = [
        ("Product v1 (89x127mm)", "Product v1.pdf",
         lambda: generate_compact_pdf(output_dir / "Product v1.pdf", ALL_CARDS)),
        ("Welcome Guide (A5)", "Welcome Guide.pdf",
         lambda: generate_welcome_pdf(output_dir / "Welcome Guide.pdf")),
        ("Cards (A4)", "Cards.pdf",
         lambda: generate_cards_pdf(output_dir / "Cards.pdf", ALL_CARDS)),
        ("Ritual Companion (A4)", "Gentle Ritual Companion.pdf",
         lambda: generate_ritual_pdf(output_dir / "Gentle Ritual Companion.pdf")),
        ("30-Day Journal (A4)", "30-Day Journal.pdf",
         lambda: generate_journal_pdf(output_dir / "30-Day Journal.pdf")),
        ("Closing Blessing (A4)", "Closing Blessing.pdf",
         lambda: generate_closing_pdf(output_dir / "Closing Blessing.pdf")),
    ]

    for i, (label, fname, fn) in enumerate(jobs, 1):
        print(str(i) + "/6 " + label + "...")
        fn()
        kb = (output_dir / fname).stat().st_size // 1024
        print("   OK " + fname + " (" + str(kb) + " KB)")

    print()
    print("All PDFs in: " + str(output_dir))
    total = 0
    for f in sorted(output_dir.glob("*.pdf")):
        kb = f.stat().st_size // 1024
        total += kb
        print("   - " + f.name + " (" + str(kb) + " KB)")
    print("   Total: " + str(total) + " KB")


if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else None
    generate_all(Path(out) if out else (SCRIPT_DIR / "output"))
