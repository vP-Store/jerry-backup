#!/usr/bin/env python3
"""Generic eBook QA — adapt CHAPTERS and CONFIG per project."""
import fitz, re, sys, os
from datetime import datetime

CONFIG = {
    "expected_pages": 26,          # cover + content
    "branding": "vpdeDigital",     # author/studio name in text
    "cross_sell_url": "vp-store.de",
    "chapters": [
        "Chapter 1", "Chapter 2", "Chapter 3", "Chapter 4",
        "Chapter 5", "Chapter 6", "Chapter 7", "Chapter 8",
    ],
    "required_sections": [
        "Closing Blessing",
        "Journal",
    ],
    "has_cover_image": True,
    "min_total_words": 5000,
}

def run_qa(pdf_path, config=None):
    if config is None:
        config = CONFIG
    doc = fitz.open(pdf_path)

    errors, warnings, infos = [], [], []

    # Page count
    if len(doc) == config["expected_pages"]:
        infos.append(f"Seitenanzahl: {len(doc)} (erwartet {config['expected_pages']})")
    else:
        errors.append(f"Seitenanzahl: {len(doc)} (erwartet {config['expected_pages']})")

    # Cover image
    if config["has_cover_image"]:
        img_count = len(doc[0].get_images())
        if img_count > 0:
            infos.append(f"Cover-Bild: eingebettet ({img_count} Bild)")
        else:
            errors.append("Cover-Bild: NICHT eingebettet")

    # Empty pages
    for i in range(len(doc)):
        text = doc[i].get_text().strip()
        has_img = len(doc[i].get_images()) > 0
        if not text and not has_img:
            errors.append(f"Seite {i+1}: LEER")
        elif not text and has_img and i == 0:
            pass  # cover page, expected

    # Chapters
    full_text = "\n".join(doc[i].get_text() for i in range(len(doc)))
    for ch in config["chapters"]:
        if ch.lower() in full_text.lower():
            infos.append(f'Kapitel: "{ch}" gefunden')
        else:
            warnings.append(f'Kapitel: "{ch}" NICHT gefunden')

    # Required sections
    for sec in config["required_sections"]:
        if sec.lower() in full_text.lower():
            infos.append(f'Sektion: "{sec}" gefunden')
        else:
            warnings.append(f'Sektion: "{sec}" NICHT gefunden')

    # Branding
    if config["branding"] in full_text:
        infos.append(f'Branding: "{config["branding"]}" vorhanden')
    else:
        warnings.append(f'Branding fehlt')

    # Cross-sell
    if config["cross_sell_url"] in full_text:
        infos.append(f'Cross-Selling: {config["cross_sell_url"]} vorhanden')
    else:
        warnings.append(f'Cross-Selling fehlt')

    # Word count
    total_words = sum(len(doc[i].get_text().split()) for i in range(len(doc)))
    avg_words = total_words // max(1, len(doc)-1)
    infos.append(f'~{total_words} Wörter, ~{avg_words}/Seite (ohne Cover)')
    if total_words < config["min_total_words"]:
        warnings.append(f'Nur {total_words} Wörter (min {config["min_total_words"]})')
    else:
        infos.append(f'{total_words} Wörter — ausreichend')

    # File size
    size_kb = os.path.getsize(pdf_path) / 1024
    infos.append(f'{size_kb:.0f} KB')

    doc.close()
    return errors, warnings, infos


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: qa_ebook.py <path-to-pdf>")
        sys.exit(1)

    pdf_path = sys.argv[1]
    print(f"QA: {os.path.basename(pdf_path)}")
    print(f"Date: {datetime.now().strftime('%Y-%m-%d %H:%M')}")
    print("-" * 50)

    errors, warnings, infos = run_qa(pdf_path)

    for i in infos:
        print(f"  ✓ {i}")
    for w in warnings:
        print(f"  ⚠ {w}")
    for e in errors:
        print(f"  ✗ {e}")

    print("-" * 50)
    if errors:
        print("FAIL — errors found")
        sys.exit(1)
    elif warnings:
        print("PASS (with warnings)")
    else:
        print("PASS — all checks OK")
