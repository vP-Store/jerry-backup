#!/usr/bin/env python3
"""
verify-pdfs.py  —  Run after roacle_build.py to validate ALL 6 PDFs.

Usage:
    python3 /path/to/verify-pdfs.py

Checks:
  1. Every PDF exists with expected page count
  2. No text block extends outside the gold frame
  3. No Markdown artifacts (**, __) leaked into text
  4. Product v1 has 33 pages (not 5 which means cards silently failed)
"""

import fitz, os, sys, json

# ─── CONFIG ──────────────────────────────────────────────────────────────────
DECK_NAME = None          # Auto-detected from config
JERRY_DIR = r"C:\Users\kevin\Desktop\Rick Sanchez\Jerry"
CONFIG_PATH = r"C:\Users\kevin\Desktop\Rick Sanchez\roacle_config.json"

EXPECTED = {
    "Product v1": 33,
    "Welcome Guide": 3,
    "Gentle Ritual Companion": 6,
    "Journal": 33,
    "Closing Blessing": 2,
    "Cards": 29,
}

def pt(x_mm):
    """Convert mm to points."""
    return x_mm / 25.4 * 72

def main():
    # Load deck name from config
    try:
        with open(CONFIG_PATH) as f:
            cfg = json.load(f)
        deck = cfg["deck"]
    except Exception as e:
        print(f"❌ Konnte Config nicht laden: {e}")
        sys.exit(1)

    pdfs = [
        (f"{deck} — Product v1.pdf", "Product v1"),
        (f"{deck} — Welcome Guide.pdf", "Welcome Guide"),
        (f"{deck} — Gentle Ritual Companion.pdf", "Gentle Ritual Companion"),
        (f"{deck}_30_Tage_Gentle_Recovery_Journal.pdf", "Journal"),
        (f"{deck} — Closing Blessing & Thank You.pdf", "Closing Blessing"),
        (f"{deck} — Cards.pdf", "Cards"),
    ]

    all_ok = True

    print(f"{'='*70}")
    print(f"  🔍 PDF-VERIFIKATION: {deck}")
    print(f"{'='*70}")

    for pdf_name, ptype in pdfs:
        path = os.path.join(JERRY_DIR, pdf_name)
        if not os.path.exists(path):
            print(f"\n❌ {pdf_name}: NICHT GEFUNDEN")
            all_ok = False
            continue

        doc = fitz.open(path)
        pw_mm = doc[0].rect.width / 72 * 25.4
        ph_mm = doc[0].rect.height / 72 * 25.4
        actual = len(doc)
        exp = EXPECTED[ptype]

        page_ok = actual == exp
        if not page_ok:
            all_ok = False
            hint = " ⚠️ Karten wurden nicht geladen! Prüfe card_source_md Format (siehe CRITICAL PITFALL)" \
                if actual == 5 and ptype == "Product v1" else ""

        print(f"\n📄 {pdf_name}")
        print(f"   Format: {pw_mm:.0f}×{ph_mm:.0f}mm  |  Seiten: {actual} " +
              ("✓" if page_ok else f"❌ (erwartet {exp}){hint}"))

        # Safe zone: inside gold frame (18mm margin + 1-2mm tolerance)
        gold_left, gold_right = 20, pw_mm - 20
        gold_top, gold_bottom = 20, ph_mm - 20

        pos_issues = 0
        md_issues = set()
        full_text = ""

        for i in range(actual):
            page = doc[i]
            full_text += page.get_text()
            blocks = page.get_text("blocks")

            for b in blocks:
                if b[6] != 1:
                    continue
                x0, y0, x1, y1 = [v / 72 * 25.4 for v in b[:4]]
                text_preview = b[4][:60].replace("\n", " ")

                violations = []
                if x0 < gold_left - 2:
                    violations.append(f"links({x0:.1f}<{gold_left:.0f}mm)")
                if x1 > gold_right + 2:
                    violations.append(f"rechts({x1:.1f}>{gold_right:.0f}mm)")
                if y0 < gold_top - 2:
                    violations.append(f"oben({y0:.1f}<{gold_top:.0f}mm)")
                if y1 > gold_bottom + 2:
                    violations.append(f"unten({y1:.1f}>{gold_bottom:.0f}mm)")

                if violations and pos_issues < 3:
                    where = ", ".join(violations)
                    print(f"     ⚠ S.{i+1} {where} — \"{text_preview}\"")
                pos_issues += len(violations)

        # MD artifact check
        if "**" in full_text:
            md_issues.add("**")
        if "__" in full_text:
            md_issues.add("__")
        if "[[" in full_text:
            md_issues.add("[[")

        pos_str = "✅" if pos_issues == 0 else f"⚠️ {pos_issues} Block(s)"
        md_str = f"⚠️ {' '.join(md_issues)}" if md_issues else "✅"
        print(f"   Position: {pos_str}  |  Markdown: {md_str}")

        doc.close()

    print(f"\n{'='*70}")
    if all_ok:
        print("✅ ALLE PRÜFUNGEN BESTANDEN")
    else:
        print("⚠️ ES GIBT PROBLEME — siehe Details oben")
        sys.exit(1)

if __name__ == "__main__":
    main()
