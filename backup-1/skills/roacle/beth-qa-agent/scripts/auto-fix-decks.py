#!/usr/bin/env python3
"""auto-fix-decks.py — Fixt bekannte Formatierungsfehler in ALLEN Decks
(zentral unter fertig für claude/ und projekte/)

Fix 1: Doppelte Asterisks  *"..."**  →  *"..."*
Fix 2: Markdown-Leaks entfernen (###, ---, ## aus Text-Content)
Fix 3: En-Dash zu Em-Dash in Card-Titeln

Usage:
    python3 scripts/auto-fix-decks.py                    # Alle Decks
    python3 scripts/auto-fix-decks.py --deck "inner-critic"  # Nur ein Deck
    python3 scripts/auto-fix-decks.py --dry-run          # Nur anzeigen, nichts ändern
"""

import re
import sys
from pathlib import Path

BASE = Path(r"C:\Users\kevin\Desktop\Rick Sanchez")
CLAUDEDIR = BASE / "fertig für claude"
PROJEKTE = BASE / "projekte"


def find_all_decks() -> list[tuple[str, Path]]:
    """Findet alle Deck-Ordner. Gibt (Name, Pfad) zurück."""
    decks = []
    for deck_dir in sorted(CLAUDEDIR.iterdir()):
        if deck_dir.is_dir():
            md_dir = deck_dir / "MDs"
            if md_dir.is_dir():
                decks.append((deck_dir.name, md_dir))
    # Auch in projekte/ schauen
    for deck_dir in sorted(PROJEKTE.iterdir()):
        if deck_dir.is_dir():
            source_dir = deck_dir / "source"
            if source_dir.is_dir() and deck_dir.name not in [d[0] for d in decks]:
                decks.append((deck_dir.name, source_dir))
    return decks


def fix_double_asterisks(text: str) -> tuple[str, int]:
    """Fix 1: *\"...\"** → *\"...\"*  (doppelter Asterisk am Ende von Affirmationen)"""
    before = text
    # Pattern: *"..."**  oder  *'...'**
    text = re.sub(r'\*"([^"]*)"\*\*', r'*"\1"*', text)
    text = re.sub(r"\*'([^']*)'\*\*", r"*'\1'*", text)
    count = before.count('"**') - text.count('"**')
    return text, count


def fix_markdown_leaks(text: str) -> tuple[str, int]:
    """Fix 2: Entferne nur sichtbare Markdown-Leaks in Fließtext, nicht legitime Überschriften"""
    changes = 0
    before = text
    # --- (horizontal rule) mitten im Text entfernen
    text = re.sub(r'(?<=\w)\n---\n(?=\w)', '\n\n', text)
    text = re.sub(r'(?<=\S)\n---\n(?=\S)', '\n\n', text)
    changes += (before != text)
    return text, changes


def fix_dash_format(text: str) -> tuple[str, int]:
    """Fix 3: En-Dash (–) → Em-Dash (—) in Card-Titeln 'Card N – Title'"""
    before = text
    text = re.sub(r'(Card\s+\d+\s+)–(\s+)', r'\1—\2', text)
    count = 1 if before != text else 0
    return text, count


def process_deck(deck_name: str, md_dir: Path, dry_run: bool = False) -> dict:
    """Verarbeitet ein Deck: scannt + fixt alle MD-Dateien."""
    stats = {"name": deck_name, "files": 0, "asterisk_fixes": 0, "mdleak_fixes": 0, "dash_fixes": 0}

    md_files = sorted(md_dir.glob("*.md"))
    if not md_files:
        print(f"   ⚠️  Keine MD-Dateien in {md_dir}")
        return stats

    for md_file in md_files:
        stats["files"] += 1
        try:
            content = md_file.read_text(encoding="utf-8")
        except Exception as e:
            print(f"   ❌ Kann {md_file.name} nicht lesen: {e}")
            continue

        original = content

        # Fix 1: Doppelte Asterisks
        content, ast_count = fix_double_asterisks(content)
        if ast_count > 0:
            stats["asterisk_fixes"] += ast_count

        # Fix 2: Markdown-Leaks
        content, leak_count = fix_markdown_leaks(content)
        if leak_count > 0:
            stats["mdleak_fixes"] += leak_count

        # Fix 3: En-Dash zu Em-Dash
        content, dash_count = fix_dash_format(content)
        if dash_count > 0:
            stats["dash_fixes"] += dash_count

        if content != original:
            if dry_run:
                print(f"   📝 {md_file.name}: {ast_count} Asterisk(s), {leak_count} MD-Leak(s), {dash_count} Dash(s)")
            else:
                md_file.write_text(content, encoding="utf-8")
                print(f"   ✅ {md_file.name}: {ast_count} Asterisk(s), {leak_count} MD-Leak(s), {dash_count} Dash(s)")

    return stats


def main():
    import argparse
    parser = argparse.ArgumentParser(description="Auto-Fix Formatierungsfehler in allen Decks")
    parser.add_argument("--deck", help="Nur ein bestimmtes Deck fixen")
    parser.add_argument("--dry-run", action="store_true", help="Nur anzeigen, nichts ändern")
    args = parser.parse_args()

    decks = find_all_decks()
    print(f"📂 {len(decks)} Deck(s) gefunden\n")

    if args.deck:
        decks = [(n, p) for n, p in decks if args.deck.lower() in n.lower()]
        if not decks:
            print(f"❌ Kein Deck gefunden mit '{args.deck}'")
            return

    total = {"asterisk": 0, "mdleak": 0, "dash": 0, "files": 0}

    for deck_name, md_dir in decks:
        print(f"\n📁 {deck_name}:")
        stats = process_deck(deck_name, md_dir, args.dry_run)
        total["asterisk"] += stats["asterisk_fixes"]
        total["mdleak"] += stats["mdleak_fixes"]
        total["dash"] += stats["dash_fixes"]
        total["files"] += stats["files"]

    print(f"\n{'='*50}")
    print(f"📊 ZUSAMMENFASSUNG:")
    print(f"   Decks: {len(decks)}")
    print(f"   Dateien: {total['files']}")
    print(f"   Doppelte Asterisks gefixt: {total['asterisk']}")
    print(f"   MD-Leaks gefixt: {total['mdleak']}")
    print(f"   En→Em-Dashes gefixt: {total['dash']}")
    if args.dry_run:
        print(f"\n⚠️  Dry-Run — keine Änderungen vorgenommen.")
    else:
        print(f"\n✅ Alle Fixes angewendet!")


if __name__ == "__main__":
    main()
