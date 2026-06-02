# 🔴 KRITISCHE FEHLER — NIE WIEDER!

## ⚠ fpdf2 Koordinaten-System
- **FPDF("P", "mm", size)** → ALLE Koordinaten in mm!
  - PW, PH, MARGIN, alle rect(), line(), set_xy() → in mm
  - NICHT in pts! (252 pts = 89mm, aber PW=89, nicht 252)
  - Folge: Objekte ausserhalb der Seite

## ⚠ Footer-Position
- **A4**: `set_y(278)` — NICHT 283!
  - Die äussere Box endet bei y=283mm
  - Footer bei 283+ ist ausserhalb des Goldrahmens
- **A5 (148×210mm)**: `set_y(195)`
- **89×127mm**: `set_y(PH - 19)` (Footer + Diamanten)

## ⚠ lm() vor multi_cell()
- Nach `cell(..., align="C", new_x=XPos.LMARGIN)` → Cursor auf default left margin (10mm)
- Aber Box-Innenkante ist bei MARGIN (18mm)!
- **Immer** `set_x(MARGIN)` vor `multi_cell()` auf content-seiten
- Ausnahme: Cover-Seiten wo align="C" gewünscht ist

## ⚠ Markdown-Überreste
- Source-MDs enthalten `**bold**`, `*italic*`, `__text__`
- fpdf2 rendert die NICHT automatisch
- **Immer** `s.replace("**", "").strip()` vor `cell()`/`multi_cell()`
- Auch in Ritual-Parsing, Journal-Parsing, Closing-Text

## ⚠ cell() Zeilenumbruch
- In fpdf2 v2.5+: `cell(0, h, text)` macht KEINEN Zeilenumbruch
- **Immer** `new_x=XPos.LMARGIN, new_y=YPos.NEXT` verwenden
- Import: `from fpdf.enums import XPos, YPos`
- Ohne: Text klebt zusammen ("RoacleGentle" statt "Roacle" + "Gentle")

## ⚠ Ritual-Parsing (MD-Format-Varianten)
- **Father Wound Style**: `### Ritual N – Title`
- **Inner Child Style**: `## RITUAL N OF N` + `### Title`
- **Stopp-Marker**: `---` oder Zeilen mit "All rituals should"
- **Prompts in Ritualen**: können `-` Bullets, `1.` Nummern oder `*italic*` sein

## ⚠ Journal Day-Parsing
- Format: `**Day N — Title**` (im MD)
- Regex: `r'\*\*Day\s+(\d+)\s*[–—]\s*(.+?)\*\*'`
- NIE `replace("**", "")` VOR dem Regex-Match!
- Journal MD kann `### Theme-Header` zwischen Tagen haben

## ⚠ Card-Parsing
- **Father Wound Style**: Eigene "28 Cards with Prompts.md" (0. Prompts)
- **Inner Child Style**: REFLECT-Sektion in Product v1.md (`-` statt `1.`)
- **Fallback**: Immer Default-Prompts bereit halten

## ⚠ Generelle fpdf2 Pitfalls
- `set_auto_page_break(auto=False)` — IMMER setzen
- Font-Prüfung: `os.path.exists()` vor `add_font()`
- Fallback: Georgia → Arial wenn nicht vorhanden
- Constantia Bold für Titel (constanb.ttf)
- Georgia regular/bold/italic für Body
