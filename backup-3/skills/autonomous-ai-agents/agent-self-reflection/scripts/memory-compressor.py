#!/usr/bin/env python3
"""
📦 Memory-Compressor v2 — Lokal, 0 Tokens
===========================================
Läuft via Cron-Job (no_agent=True) alle 3h.
Prüft MEMORY.md > 70%, komprimiert, dedupliziert, entfernt Ballast.
Reine Python-Standardlib — kein pip.
"""

import os, re
from pathlib import Path

HERMES_DIR = Path(os.path.expandvars("%LOCALAPPDATA%\\hermes"))
MEMORY_FILE = HERMES_DIR / "memories" / "MEMORY.md"
MAX = 2200
THRESH = int(MAX * 0.70)


def readm():
    try:
        return MEMORY_FILE.read_text(encoding="utf-8", errors="replace")
    except Exception:
        return ""


def writem(c):
    MEMORY_FILE.write_text(c, encoding="utf-8")


def norm(l):
    """Entfernt Nummerierung wie '1|' oder '14|'."""
    return re.sub(r'^\d+\|', '', l).strip()


def compress_block(b):
    """Regelbasierte Kompression: Block-Typ erkennen + komprimieren."""
    b = b.strip()
    if not b or len(b) < 80:
        return b
    low = b.lower()

    if "inventory" in low and "deck" in low:
        nums = re.findall(r'\b(\d+)\b', b)
        if nums:
            base = f"Inventory: {nums[0]} Decks ({nums[1]} built)."
            if len(nums) >= 3:
                base += f" {nums[2]} Planned."
            if "CEN" in b:
                base += " CEN built."
            return base

    if any(k in low for k in ["token-sparer", "kein delegate"]):
        cmds = sorted(set(
            re.findall(r'`([^`]+)`', b) +
            re.findall(r'(batch-tools|master_build|local_qa)', low)
        ))
        return f"Workflow: {' | '.join(cmds)}. Token-sparend." if cmds else "Workflow: token-sparend."

    if any(k in low for k in ["upscayl", "proofreader"]):
        items = re.findall(r'\d\)\s*([^—\n,]+)', b)
        return f"Quality: {' | '.join(i.strip() for i in items[:5])}" if items else "Quality: Upscayl → proofreader → GitHub Actions."

    if "grok" in low:
        out = re.search(r'(--output-format\s+\w+)', b)
        return f"Rick: Grok {out.group(1) if out else '--output-format json'}. 1/min, 3/batch. Pastel watercolor."

    if "etsy" in low or "vpde" in low:
        return "Etsy: Shop vpdeDigital (66093609, EUR). Drafts: download, shipping 307487199295, taxonomy 1138. GitHub: vP-Store/jerry-backup."

    if "generator" in low and "generate_deck" in low:
        return "Generator: anger-resentment-system/generate_deck_v2.py — Seite-für-Seite, null Hardcodings."

    if any(k in low for k in ["farb", "theme_setting", "palette"]):
        return "Regel: Jedes Deck eigene Farbpalette passend zum Thema. Keine alten Farben wiederverwenden."

    if len(b) > 200:
        cut = b[:197]
        for sep in [". ", " — "]:
            idx = cut.rfind(sep)
            if idx > 80:
                return b[:idx + 1] + ".."
        return b[:197] + "..."

    return b


def main():
    c = readm()
    if not c:
        print("📦 MEMORY.md nicht gefunden.")
        return
    if len(c) <= THRESH:
        pct = len(c) * 100 // MAX
        print(f"📦 Memory bei {len(c)}/{MAX} ({pct}%) — unter Schwelle, kein Bedarf.")
        return

    # §-Blöcke parsen (Zeilen mit optionaler Nummerierung vor §)
    raw_lines = c.splitlines()
    blocks, cur = [], []
    for line in raw_lines:
        stripped = norm(line)
        stripped_orig = line.strip()
        # §-Trenner: "§" oder "14|§" oder ähnlich
        if "§" in stripped_orig or stripped == "§":
            if cur:
                blocks.append("\n".join(cur))
                cur = []
        else:
            if stripped and stripped != "§":
                cur.append(stripped)
    if cur:
        blocks.append("\n".join(cur))

    # Komprimieren
    compressed = []
    for b in blocks:
        cb = compress_block(b)
        if cb and len(cb) > 5:
            compressed.append(cb)

    # Deduplizieren (Fingerabdruck: erste 40 alphanumerische Zeichen)
    seen, unique = set(), []
    for b in compressed:
        fp = re.sub(r'[^a-zA-Z0-9]', '', b.lower())[:40]
        if fp not in seen:
            seen.add(fp)
            unique.append(b)

    # Zusammenbauen
    result = "\n§\n".join(unique)

    # Fallback: immer noch zu groß → älteste (letzte) Blöcke entfernen
    while len(result) > MAX and len(unique) > 2:
        unique.pop()
        result = "\n§\n".join(unique)

    if len(result) > MAX:
        result = result[:MAX - 15] + "\n§\n[gekürzt]"

    writem(result)

    saved = len(c) - len(result)
    deduped = len(blocks) - len(unique)
    print(f"📦 Memory: {len(c)}→{len(result)} Zeichen | {saved} gespart (~{saved // 4} Tokens) | {deduped} Duplikat(e)")


if __name__ == "__main__":
    main()
