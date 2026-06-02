# Workflows

## Neues Roacle Deck — Komplett

### Phase 1: Konfiguration
```bash
cd /c/Users/kevin/Desktop/Rick Sanchez/Jerry
python3 roacle_new.py --deck "The [Theme] Healing Oracle" --themes "6,6,6,5,5"
```
→ Erzeugt `roacle_config.json` mit Themes + Kartenanzahl

### Phase 2: Source-MDs bereitstellen
- Quell-MDs (Product v1.md, Welcome Guide.md, Ritual*.md, Journal*.md, Closing*.md)
- In `roacle_config.json` unter `card_source_md`, `welcome_md` etc. eintragen
- Oder automatisch via Namenskonvention: `Deck Name — Product v1.md` etc.

### Phase 3: Build
```bash
python3 roacle_build.py
```
→ Baut alle 6 PDFs + kopiert nach `fertig für claude/Deck Name/PDFs/` + `MDs/`

### Phase 4: Inventory updaten
- `roacle alles - Kopie/Roacle_Product_Inventory.csv`
- `roacle alles - Kopie - Kopie/Roacle_Product_Inventory.csv`
- Beide CSV-Dateien aktualisieren!

---

## PDFs Qualitätsprüfung (nach Build)

```python
import fitz; path = "product.pdf"; doc = fitz.open(path)
for i, page in enumerate(doc):
    text = page.get_text()
    # 1. Markdown-Überreste? ('**', '__' in text)
    # 2. Text ausserhalb Seite? (bbox > page rect)
    # 3. Alle Seiten vorhanden? (len(doc) == erwartet)
```

---

## PDF-Formate im Überblick

| PDF | Format | Seiten | Generator-Funktion |
|-----|--------|--------|-------------------|
| Product v1 | 89×127mm | 33 | `build_product_v1()` |
| Welcome Guide | A5 (148×210mm) | 3 | `build_welcome()` |
| Ritual Companion | A4 | 6-7 | `build_rituals()` |
| 30-Day Journal | A4 | 33 | `build_journal()` |
| Closing Blessing | A4 | 2 | `build_closing()` |
| Cards | A4 | 29 | `build_cards()` |
