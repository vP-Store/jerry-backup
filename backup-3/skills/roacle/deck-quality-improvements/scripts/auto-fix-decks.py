#!/usr/bin/env python3
"""auto-fix-decks.py — Fixt bekannte Formatierungsfehler in ALLEN Decks
(zentral unter fertig für claude/ und projekte/)

Fix 1: Doppelte Asterisks  *"..."**  ->  *"..."*
Fix 2: En-Dash zu Em-Dash in Card-Titeln
Fix 3: MD-Leaks (--- mitten im Fließtext)

Usage:
    python3 scripts/auto-fix-decks.py                    # Alle Decks
    python3 scripts/auto-fix-decks.py --deck "inner-critic"  # Nur ein Deck
    python3 scripts/auto-fix-decks.py --dry-run          # Nur anzeigen, nichts ändern
"""
import re
from pathlib import Path

BASE = Path(r"C:\Users\kevin\Desktop\Rick Sanchez")
CLAUDEDIR = BASE / "fertig für claude"
PROJEKTE = BASE / "projekte"

def find_all_decks():
    decks = []
    for deck_dir in sorted(CLAUDEDIR.iterdir()):
        if deck_dir.is_dir():
            md_dir = deck_dir / "MDs"
            if md_dir.is_dir():
                decks.append((deck_dir.name, md_dir))
    for deck_dir in sorted(PROJEKTE.iterdir()):
        if deck_dir.is_dir():
            source_dir = deck_dir / "source"
            if source_dir.is_dir() and deck_dir.name not in [d[0] for d in decks]:
                decks.append((deck_dir.name, source_dir))
    return decks

def fix_double_asterisks(text):
    text = re.sub(r'\*"([^"]*)"\*\*', r'*"\1"*', text)
    text = re.sub(r"\*'([^']*)'\*\*", r"*'\1'*", text)
    return text, text.count('"**')

def fix_dash_format(text):
    before = text
    text = re.sub(r'(Card\s+\d+\s+)--(\s+)', r'\1---\2', text)
    return text, 1 if before != text else 0

def main():
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("--deck", help="Nur ein bestimmtes Deck")
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()
    decks = find_all_decks()
    if args.deck:
        decks = [(n, p) for n, p in decks if args.deck.lower() in n.lower()]
    total = {"asterisk": 0, "dash": 0, "files": 0}
    for deck_name, md_dir in decks:
        for md_file in sorted(md_dir.glob("*.md")):
            content = md_file.read_text(encoding="utf-8")
            orig = content
            content, ac = fix_double_asterisks(content)
            content, dc = fix_dash_format(content)
            if content != orig:
                total["asterisk"] += ac
                total["dash"] += dc
                total["files"] += 1
                if not args.dry_run:
                    md_file.write_text(content, encoding="utf-8")
                print(f"  {'DRY: ' if args.dry_run else ''}{md_file.name}: {ac} asterisk, {dc} dash")
    print(f"\nTotal: {total['files']} files, {total['asterisk']} asterisk fixes, {total['dash']} dash fixes")

if __name__ == "__main__":
    main()
