# PDF Deck Design Extraction — Reverse-Engineering ohne Quellen

## Wann nötig

Manche Roacle Decks haben **keine Markdown-Quelldateien** — sie wurden extern erstellt (Canva/InDesign/Publisher). 
Um sie in die automatisierte `html_build.py`-Pipeline zu überführen, muss das Design aus den PDFs **rückentwickelt** werden.

## Workflow

### 1. Dokument-Struktur analysieren

```python
import fitz
doc = fitz.open("path/to/deck.pdf")
print(f"Seiten: {len(doc)}")
print(f"Format: {doc[0].rect.width*0.3528:.0f}x{doc[0].rect.height*0.3528:.0f} mm")
```

Erwartete PDFs und Formate:
| PDF | Format | typische Seiten |
|-----|--------|----------------|
| Product v3.pdf | 89×127mm (3.5×5") | 33 (Cover + Welcome + How-to + Contents + 28 Karten + Closing) |
| Welcome Guide.pdf | A5 (148×210mm) | 3 (Cover + Letter + How to Begin) |
| Gentle Ritual Companion.pdf | A4 (210×297mm) | 6 (Cover + Guidelines + 4 Rituale) |
| 30-Day Journal.pdf | A4 (210×297mm) | 42 (Cover + Welcome + Tracker + 30 Tage + Reflections + Closing) |
| Closing Blessing.pdf | A4 (210×297mm) | 1-2 (Cover + Blessing) |
| Print.pdf | A4 (210×297mm) | variabel (Druckversion mit Seitenzahlen) |

### 2. Text-Content extrahieren (alle Seiten)

```python
# Alle Karten aus Product v3 (Seiten 5-32 = 28 Karten)
for i in range(4, min(32, len(doc))):
    text = doc[i].get_text().strip()
    lines = text.split('\n')
    theme = lines[0]
    # Titel, Affirmation, Prompts identifizieren
```

**Typische Karten-Struktur (Anger & Resentment Variante):**
```
ZEILE 1: THEME-NAME (z.B. "HONOURING YOUR ANGER")
ZEILE 2: Kartentitel (z.B. "Your Anger Makes Sense")
ZEILE 3-4: "Affirmation in Anführungszeichen"
ZEILE 5: "R E F L E C T" (Header mit Leerzeichen)
ZEILE 6+: "N Prompttext" (Bullet + Prompt)
Letzte Zeile: "---" (Trenner)
```

**Andere gefundene Varianten:**
- "R E F L E C T" (mit Spaces, Anger Deck) vs "REFLECT" (ohne Spaces, Anxiety v3)
- "x " Bullets (v3 Standard) vs "N " Bullets (ZapfDingbats, Anger Deck)
- "Dear Worried Heart" (Anxiety) vs "Dear One Carrying Anger" (Anger) vs "Dear Burning Heart" (Anger Closing)

### 3. Design-Tokens extrahieren (Fonts, Farben, Grössen)

```python
blocks = page.get_text('dict')['blocks']
for b in blocks:
    if 'lines' in b:
        for l in b['lines']:
            for s in l['spans']:
                font = s.get('font', '?')
                size = s.get('size', 0)
                color_int = s.get('color', 0)
                hex_color = f'#{color_int:06x}'
                text = s.get('text', '')
```

**Beispiel extrahiertes Design-System (Anger & Resentment):**

| Element | Font | Size | Farbe |
|---------|------|------|-------|
| Theme-Header | Helvetica | 5.5pt | `#b87070` (gedämpftes Rosa) |
| Kartentitel | **Times-BoldItalic** | **16pt** | `#3a2820` (dunkles Warmbraun) |
| Affirmation | Times-Italic | 8pt | `#b87070` |
| REFLECT-Header | Helvetica | 5pt | `#a08878` (helles Grau) |
| Bullets | ZapfDingbats | 5.5pt | `#b87070` |
| Prompt-Text | Helvetica | 7pt | `#6b5045` (Mittelbraun) |
| Welcome Letter Body | Times-Italic | 10pt | `#3d2c2c` (dunkles Braun) |

**Wichtig:** Kein einziges Element verwendet reines Schwarz (`#000000`) — alle Textfarben sind abgetönte Brauntöne oder Rosatöne.

### 4. Inhalte in Markdown konvertieren

Nach der Extraktion müssen die Inhalte in das **html_build.py**-kompatible Format gebracht werden:

**Product v3 Karten:**
```markdown
## THEME NAME
### Card 1 — Card Title
*"Affirmation text in italics"*
Body text paragraph (falls vorhanden).

**REFLECT**
x Prompt 1
x Prompt 2
x Prompt 3
x Prompt 4
```

**Rituale:**
```markdown
### Ritual 1 — Title
*Duration: X minutes*
*"Quote..."*

1. Step one
2. Step two
```

**Journal:**
```markdown
**Day 01 — Title**
Prompt text on next line
```

**Achtung bei Format-Varianten:**
- "N "-Bullets → in "x "-Bullets konvertieren für Konsistenz mit v3-Standard
- "R E F L E C T" → vereinheitlichen zu "**REFLECT**"
- ZapfDingbats-Zeichen → durch Standard-„x"-Bullets ersetzen

### 5. Nach der Extraktion

1. **Markdown-Dateien** im Projekt-Ordner ablegen (`projekte/<deck>/source/`)
2. **html_build.py** testen: `python3 vorlagen/html_build.py -d "Deck Name"`
3. **Proofreader** laufen lassen: `python3 scripts/proofreader.py -d "deck-name"`
4. **Beth-QA** durchführen (siehe beth-qa-agent Skill)
5. **Original-PDFs** als Referenz im Deck-Ordner belassen

## Bekannte Fallstricke

- **ZapfDingbats-Zeichen**: PyMuPDF extrahiert sie korrekt als Text, aber sie sind Unicode-Sonderzeichen. In Markdown durch normale Zeichen ersetzen.
- **Leerzeichen in Headern**: Manche Decks nutzen "R E F L E C T" (mit Spaces), "W E L C O M E" etc. — das ist Layout-Stil, kein Content.
- **Karten-Titel abgeschnitten**: Bei langen Titeln kann PyMuPDF sie aufgrund von Zeilenumbrüchen als zwei separate Text-Fragmente liefern. Aus dem Kontext rekonstruieren.
- **Seitenzahlen in Print PDF**: Die Print-Version hat oft Seitennummern (z.B. "1 / 38") — diese beim Content-Extrakt ignorieren.
- **Zeilenumbrüche**: PDF-Text-Extraktion respektiert oft nicht die natürlichen Zeilenumbrüche. Besonders bei Journal-Einträgen die Absätze manuell rekonstruieren.

## Referenz-Beispiel: Anger & Resentment Release Oracle

Siehe Session-Dokumentation — dieses Deck hatte 28 Karten, 5 Themes, 4 Rituale, 30 Journal-Tage, kein einziges Mal `#000000`.
