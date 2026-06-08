#!/usr/bin/env python3
"""patch_generator.py — Patched generate_deck.py für ein neues Deck.
Liegt auch unter: Rick Sanchez/scripts/patch_generator.py

Patched: DECK_NAME, DECK_SHORT, SUBTITLE, TAGLINE,
THEME_MAP (5 Namen + Slugs + Farben), theme_descriptions, theme_dot_colors

Patched NICHT: Journal-Builder (20+ CEN-Hardcodings in HTML-Templates),
Welcome-Text, Ritual-Cover, Print-Cover, Journal-Quote-Text

Usage:
    python3 scripts/patch_generator.py --deck-name "The Money Wound Healing Oracle" \
        --short "Money Wound Healing Oracle" \
        --subtitle "28 Cards to Heal Your Relationship with Money" \
        --tagline "Scarcity - Worth - Trust - Flow - Freedom" \
        --theme1 "Seeing the Scarcity Story" --color1 "#C4A24A" \
        --theme2 "Healing the Money Wound" --color2 "#506888" \
        --theme3 "Abundance Is Your Birthright" --color3 "#60A078" \
        --theme4 "Practical Trust" --color4 "#8888A8" \
        --theme5 "Generosity & Flow" --color5 "#A08060"

Flags:
    --restore: Auf ursprüngliche Anger-Resentment-Werte zurücksetzen
"""
# Full source: C:\Users\kevin\Desktop\Rick Sanchez\scripts\patch_generator.py