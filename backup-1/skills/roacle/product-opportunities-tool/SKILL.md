---
name: product-opportunities-tool
description: "Analysiert alle 56 Oracle Decks im Graph und findet thematische Cluster, Produkt-Lücken, Bündel-Potential und Cross-Selling-Ideen."
---

# Product Opportunities Tool

Findet Lücken und Cross-Product-Ideen in deinem Deck-Portfolio durch Analyse des Wissensgraphen.

## Standort
- Script: `D:/jerrys-brain/mem0/product_opportunities.py`
- Shortcut: `D:/jerrys-brain/product_opportunities.bat`
- Venv: `D:/jerrys-brain/mem0/venv/`

## Nutzung
```bash
product_opportunities                # ALLE Analysen
product_opportunities --clusters     # Thematische Gruppen
product_opportunities --gaps         # Produkt-Lücken (1-3 Decks)
product_opportunities --bundles      # Bündel-Potential (shared Templates)
product_opportunities --cross-sell   # Cross-Selling Vorschläge
product_opportunities --all-decks    # Alle Decks mit Themen-Tags
```

## Wie es funktioniert

1. **Theme-Erkennung:** Keyword-basierte Klassifizierung aus Deck-Namen (16 Kategorien)
2. **Template-Analyse:** Nutzt USES-Beziehungen aus dem Graph (shared Templates = Bundle-Potential)
3. **Lücken-Analyse:** Kategorien mit 1-3 Decks = Expansions-Potential
4. **Cross-Selling:** Verwandte Kategorien + Category-Bundles

## Aktuelle Insights (Stand Juni 2026)
- **56 Decks** in 16 thematischen Clustern
- **Healing (15), Emotions (8), Spirituality (8)** — stärkste Kategorien
- **Birth (1), Oracle Light (1), Abundance (2)** — größte Lücken
- **ALLE Decks teilen 22 Templates** → Jedes Deck kann mit jedem gebündelt werden!

## Technik
- Reines Python, 0 Tokens, 0 API-Keys
- Analysiert `brain/export.json` + Deck-Ordner-Struktur
- Nutzt keyword-basierte Kategorisierung (kein LLM nötig)
