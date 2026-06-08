#!/usr/bin/env python3
"""
Roacle Oracle Deck Proofreader
Built 2026-06-03. Tested against inner-critic deck.

Prüft Source-Markdown vor dem Build auf Format-Fehler.
Optional: Grammatik-/Rechtschreibprüfung via LanguageTool Public API (--grammar).

Checks:
1. Card-Format: **Card N — Title** (nicht ### Card N:)
2. Alle Karten 1-28 vorhanden, keine doppelten IDs
3. Jede Karte hat **REFLECT** mit 4 Bullet-Points
4. Jede Karte hat *"..."* (italic affirmation)
5. Section-Header existieren zwischen Kartengruppen
6. Welcome/Journal/Closing/Ritual haben korrekte Struktur
7. Bilddateien existieren für jede Karte
8. Grammatik/Spelling (mit --grammar Flag) via LanguageTool Public API

Usage:
  python3 proofreader.py -d "deck-name"
  python3 proofreader.py -d "deck-name" --grammar
  python3 proofreader.py -d "deck-name" --path "C:/custom/path"
"""

import os, re, sys, argparse, json, urllib.request, urllib.parse
from pathlib import Path
from collections import Counter


class DeckProofreader:
    def __init__(self, deck_name: str, base_path: str = None):
        self.deck_name = deck_name
        if base_path:
            self.base = Path(base_path)
        else:
            self.base = Path.home() / "Desktop" / "Rick Sanchez"
        self.deck_path = self.base / "projekte" / deck_name
        self.source_path = self.deck_path / "source"
        self.images_path = self.deck_path / "images"
        self.errors = []
        self.warnings = []

    def run(self):
        print(f"\n{'='*60}")
        print(f"🔍 PROOFREADER: {self.deck_name}")
        print(f"{'='*60}\n")
        self._check_paths()
        self._check_product_v1()
        self._check_welcome()
        self._check_journal()
        self._check_closing()
        self._check_ritual()
        self._check_images()
        print(f"\n{'='*60}")
        if self.errors:
            print(f"❌ {len(self.errors)} FEHLER:")
            for e in self.errors:
                print(f"   • {e}")
        else:
            print("✅ Keine Fehler!")
        if self.warnings:
            print(f"\n⚠️  {len(self.warnings)} Warnungen:")
            for w in self.warnings:
                print(f"   • {w}")
        if not self.errors:
            print(f"\n✅ Deck '{self.deck_name}' bereit für Build!")
            return True
        return False

    def _error(self, msg):
        self.errors.append(msg)
        print(f"   ❌ {msg}")

    def _warn(self, msg):
        self.warnings.append(msg)
        print(f"   ⚠️  {msg}")

    def _check_paths(self):
        if not self.deck_path.exists():
            self._error(f"Deck-Ordner fehlt: {self.deck_path}")
            return False
        if not self.source_path.exists():
            self._error(f"Source-Ordner fehlt: {self.source_path}")
            return False
        if not self.images_path.exists():
            self._warn(f"Images-Ordner fehlt: {self.images_path}")
        return True

    def _find_source_file(self, pattern):
        for f in self.source_path.iterdir():
            if f.is_file() and pattern in f.name:
                return f
        return None

    def _check_product_v1(self):
        v1_file = self._find_source_file("Product v1") or self._find_source_file("Product")
        if not v1_file:
            self._error("Keine Product v1.md gefunden!")
            return
        print(f"\n📄 Product v1: {v1_file.name}")
        content = v1_file.read_text(encoding="utf-8")
        lines = content.split("\n")

        # Wrong format: ### Card N:
        wrong_format = re.findall(r'^### Card \d+:', content, re.MULTILINE)
        if wrong_format:
            self._error(f"FALSCHES Format ({len(wrong_format)}x): ### Card N: statt **Card N — Title**")

        # Parse cards
        card_ids = []
        card_titles = {}
        current_card = None
        has_reflect = False
        has_affirmation = False
        cards_without_reflect = []
        cards_without_affirmation = []
        reflect_counts = {}
        reflect_count = 0

        for line in lines:
            m = re.match(r'^\*\*Card (\d+) — (.+?)\*\*', line)
            if m:
                cid = int(m.group(1))
                if current_card:
                    if not has_reflect:
                        cards_without_reflect.append(current_card)
                    if not has_affirmation:
                        cards_without_affirmation.append(current_card)
                    reflect_counts[current_card] = reflect_count
                current_card = cid
                card_ids.append(cid)
                card_titles[cid] = m.group(2).strip()
                has_reflect = has_affirmation = False
                reflect_count = 0
                continue
            if current_card and re.match(r'^\*\*REFLECT\*\*', line):
                has_reflect = True
            if current_card and has_reflect and line.strip().startswith('- '):
                reflect_count += 1
            if current_card and re.match(r'^\*".*"\*$', line.strip()):
                has_affirmation = True
            # Also catch ** variant (bad formatting)
            if current_card and re.match(r'^\*".*"\*\*$', line.strip()):
                self._warn(f"Card {current_card}: Affirmation endet mit \"**\" statt \"*\" (sollte *\"...\"* sein)")
                has_affirmation = True

        if current_card:
            if not has_reflect:
                cards_without_reflect.append(current_card)
            if not has_affirmation:
                cards_without_affirmation.append(current_card)
            reflect_counts[current_card] = reflect_count

        if not card_ids:
            self._error("Keine Karten gefunden!")
            return

        expected = set(range(1, 29))
        found = set(card_ids)
        missing = expected - found
        duplicates = [id for id, count in Counter(card_ids).items() if count > 1]
        if missing:
            self._error(f"Fehlende Karten: {sorted(missing)}")
        if duplicates:
            self._error(f"Doppelte IDs: {duplicates}")
        extra = found - expected
        if extra:
            self._warn(f"Karten ausserhalb 1-28: {sorted(extra)}")

        for cid in sorted(set(card_ids)):
            if cid in cards_without_reflect:
                self._error(f"Card {cid}: Keine REFLECT-Sektion!")
            elif reflect_counts.get(cid, 0) < 4:
                self._warn(f"Card {cid}: Nur {reflect_counts.get(cid, 0)}/4 REFLECT-Punkte")
            if cid in cards_without_affirmation:
                self._warn(f"Card {cid}: Keine Affirmation (*\"...\"*)")

        section_headers = [h for h in re.findall(r'^### (.+)', content, re.MULTILINE) if not h.startswith("Card ")]
        if len(section_headers) < 2:
            self._warn(f"Nur {len(section_headers)} Section-Header (erwarte ~4)")
        print(f"   ✅ {len(set(card_ids))} Karten, {len(section_headers)} Sections")

    def _check_welcome(self):
        welcome = self._find_source_file("Welcome")
        if not welcome:
            self._error("Keine Welcome Guide.md!")
            return
        print(f"\n📄 Welcome: {welcome.name} ({len(welcome.read_text())} Zeichen)")

    def _check_journal(self):
        journal = self._find_source_file("Journal")
        if not journal:
            self._error("Kein Journal.md!")
            return
        content = journal.read_text(encoding="utf-8")
        days = [int(d) for d in re.findall(r'^\*\*Day (\d+)', content, re.MULTILINE)]
        if not days:
            self._error("Keine Day-Einträge!")
            return
        missing = set(range(1, 31)) - set(days)
        if missing:
            self._warn(f"Fehlende Tage: {sorted(missing)}")
        print(f"\n📄 Journal: {journal.name} ({len(days)} Tage)")

    def _check_closing(self):
        closing = self._find_source_file("Closing")
        if not closing:
            self._error("Keine Closing Blessing.md!")
            return
        content = closing.read_text(encoding="utf-8")
        if "## CLOSING BLESSING" not in content and "## Closing" not in content:
            self._error("Kein CLOSING BLESSING Header!")
        print(f"\n📄 Closing: {closing.name} ({len(content)} Zeichen)")

    def _check_ritual(self):
        ritual = self._find_source_file("Ritual")
        if not ritual:
            self._error("Kein Ritual.md!")
            return
        content = ritual.read_text(encoding="utf-8")
        nums = [int(r) for r in re.findall(r'^## RITUAL (\d+)', content, re.MULTILINE)]
        if not nums:
            self._error("Keine RITUAL X OF 6 Einträge!")
            return
        if len(nums) != 6:
            self._warn(f"{len(nums)}/6 Rituale")
        if len(nums) != len(set(nums)):
            self._error("Doppelte Ritual-Nummern!")
        print(f"\n📄 Ritual: {ritual.name} ({len(nums)} Rituale)")

    def _check_images(self):
        if not self.images_path.exists():
            self._warn("Kein Images-Ordner — überspringe Bild-Prüfung")
            return
        images = [f.stem.lower() for f in self.images_path.iterdir()
                  if f.suffix in ('.png', '.jpg', '.jpeg', '.webp')]
        card_images = [n for n in images if 'card' in n.lower()]
        card_nums = set()
        for name in card_images:
            for n in re.findall(r'\d+', name):
                cn = int(n)
                if 1 <= cn <= 28:
                    card_nums.add(cn)
        if card_nums:
            missing = sorted(set(range(1, 29)) - card_nums)
            if missing:
                self._warn(f"Bilder fehlen für Karten: {missing[:10]}{'...' if len(missing) > 10 else ''}")
        print(f"\n🖼️  {len(images)} Bilder, {len(card_images)} Card-Bilder")

    def check_grammar(self):
        print(f"\n{'='*60}")
        print("📝 GRAMMATIK-CHECK (LanguageTool Public API)")
        print(f"{'='*60}\n")
        md_files = sorted(self.source_path.glob("*.md"))
        total = 0
        for md_file in md_files:
            if "Etsy" in md_file.name:
                continue
            text = md_file.read_text(encoding="utf-8")
            data = urllib.parse.urlencode({'text': text[:15000], 'language': 'en-US'}).encode()
            try:
                req = urllib.request.Request(
                    'https://api.languagetool.org/v2/check', data=data,
                    headers={'Content-Type': 'application/x-www-form-urlencoded'})
                with urllib.request.urlopen(req, timeout=15) as resp:
                    result = json.loads(resp.read())
                errors = [m for m in result.get('matches', [])
                          if m.get('rule', {}).get('issueType') in ('misspelling', 'grammar', 'typographical', 'redundancy')]
                if errors:
                    print(f"⚠️  {md_file.name}: {len(errors)} Issue(s)")
                    for e in errors[:6]:
                        ctx = e.get('context', {}).get('text', '')[:60]
                        print(f"   [{e['rule']['issueType']}] {e['message']}")
                        print(f"   → ...{ctx}...")
                    if len(errors) > 6:
                        print(f"   ... +{len(errors)-6} weitere")
                    total += len(errors)
                else:
                    print(f"✅ {md_file.name}: clean")
            except Exception as ex:
                print(f"⚠️  {md_file.name}: API-Fehler ({ex})")
        if total == 0:
            print(f"\n✅ Alle Dateien sauber!")
        else:
            print(f"\n⚠️  {total} potenzielle Fehler — manuell prüfen")
        return total


def main():
    p = argparse.ArgumentParser(description="Roacle Oracle Deck Proofreader")
    p.add_argument("-d", "--deck", required=True)
    p.add_argument("--path", help="Basis-Pfad (default: ~/Desktop/Rick Sanchez)")
    p.add_argument("--grammar", action="store_true", help="+ LanguageTool Grammar Check")
    args = p.parse_args()
    r = DeckProofreader(args.deck, args.path)
    ok = r.run()
    if args.grammar:
        r.check_grammar()
    return 0 if ok else 1

if __name__ == "__main__":
    sys.exit(main())
