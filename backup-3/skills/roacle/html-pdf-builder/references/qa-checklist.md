# QA Checklist — Beth (PDF Review)

Prüfe jedes der 6 PDFs pro Deck gegen diese 8 Kriterien.

## Kriterien

| # | Kriterium | Prüfung |
|---|-----------|---------|
| 1 | **Seitenzahlen** | Product v1 = 31 (89×127mm), Cards = 31 (A4), Welcome = 1-6 (A5), Ritual = 4-7 (A4), Journal = 31-32 (A4), Closing = 2 (A4) |
| 2 | **Leere Seiten** | Keine Seite darf < 15 Zeichen Text haben |
| 3 | **Markdown-Artefakte** | Kein `**`, `[[`, `]]`, `###` (ausser ### sind gewollte Section-Header) |
| 4 | **Goldener Rahmen** | Jede Seite muss div.gold-frame oder inline-style border haben |
| 5 | **Korrekte Formate** | Product v1 ≈ 89×127mm, Welcome ≈ 148×210mm (A5), Rest ≈ 210×297mm (A4) |
| 6 | **Card-Inhalt** | 28 Karten geparst (prüfbar via `C A R D`-Header oder `Affirmation`-Matches) |
| 7 | **Cover-Seiten** | Jedes PDF hat Cover mit Deck-Name + Subtitle ("A Gentle Healing Oracle Deck") |
| 8 | **Typographie** | ≥3 verschiedene Type3-Fonts embedded (Playfair Display, Cormorant Garamond, Dancing Script) |

## Ausführung

```bash
PYTHON="C:\Users\kevin\AppData\Local\hermes\hermes-agent\venv\Scripts\python.exe"
VERIFY="C:\Users\kevin\AppData\Local\hermes\skills\roacle\html-pdf-builder\scripts\verify_html_pdfs.py"
BASE="C:\Users\kevin\Desktop\Rick Sanchez\fertig für claude"

# Automatisierter Check
for deck in "The Cycle Breaker Oracle" "The Father Wound Healing Oracle" \
  "The Gentle Inner Child Healing Oracle" "The Relationship Healing Oracle" \
  "The Self-Compassion Oracle"; do
  echo "=== $deck ==="
  $PYTHON "$VERIFY" "$BASE/$deck/PDFs" 2>&1
done
```

## Tiefenprüfung bei Auffälligkeiten

Wenn verify_html_pdfs.py ein Problem meldet:

1. **Seitenzahlen falsch** → Prüfe ob Source-MDs alle 28 Karten haben / ob Parser die Formate erkennt
2. **`**`-Artefakte** → Prüfe ob `strip_bold()` im entsprechenden Builder aufgerufen wird. Welcome-Builder hat eine Fallgrube: Zeilen die mit `**` beginnen UND mit `*` enden (italic) werden im `elif line.startswith("*") and line.endswith("*"):`-Branch gefangen → `line.strip("*")` entfernt nur äussere Sternchen, innere `**` bleiben. Fix: checke zuerst `"**" in line[2:-2]` vor der Italic-Prüfung.
3. **Blank-Seiten** → Chromium margin-Bug: fehlendes `margin={"top":"0","bottom":"0","left":"0","right":"0"}` in page.pdf()
4. **Fehlendes Cover** → Prüfe ob `build_*_html()` eine Cover-Page generiert
5. **Fonts fehlen** → Chromium benötigt `wait_until="networkidle"` für Google Fonts Laden

## Toleranzen

- Formate dürfen ≤1mm abweichen (z.B. 89.2×127.3mm statt 89×127mm — Chromium Rundung)
- `###`-Funde in Welcome/Ritual-PDFs sind OK wenn es Section-Header sind (gewolltes Design)
- Cards.pdf hat 31 Seiten (28 Karten + Cover + Contents + Closing) — 28 wäre zu wenig (fehlende Closing-Seite)
- Fonts: Type3-Subfonts embedded → korrekt für PDF-Standard. PyMuPDF kann Original-Namen nicht aus Type3 extrahieren. 3-19 verschiedene Type3-Fonts pro PDF = alle Schriftarten vorhanden.

## Beth's Notes from 5-Deck Batch (2026-06-03)

### Verify Script Reicht nicht — Immer Tiefenprüfung machen
Der `verify_html_pdfs.py` prüft nur Text-Extraktion, nicht visuelle Layout-Qualität. Nach Bestehen des verifys:
- Öffne mindestens 1 PDF pro Deck visuell (Product v1 und Cards)
- Prüfe: Goldrahmen sichtbar? Text innerhalb des Rahmens? Farbverlauf korrekt?

### Bekannte False Positives
- `###` in Welcome/Ritual: Section-Header-Design, KEIN Bug
- `🤍` oder andere Unicode-Symbole: gewollte Symbole, keine Artefakte

### Typische Failure-Patterns
1. `**` auf JEDER Card-Seite → strip_bold() fehlt im Card-Template
2. `**` NUR auf Welcome Guide → welcome-builder italic-collision (Pitfall #9)
3. Blank-Seiten → Chromium margins oder `overflow:hidden` fehlt
4. Verdoppelte Seiten → CSS-Klassen statt inline styles (compact format)
