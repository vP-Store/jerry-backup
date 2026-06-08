# Per-Page Rendering Architecture (generate_deck_v2.py)

## Kernkonzept

Jede PDF-Seite = eigene HTML-Datei → einzeln via Playwright gerendert → zusammengefügt.

```python
# Ablauf:
page_list = []  # [(id, width, height, html_string), ...]
builder(deck, supp, page_list, css, tcss)  # hängt Seiten an

page_pdfs = []
for pid, w, h, html in page_list:
    write_temp_html(html)          # → _tmp_welcome_cover.html
    render_via_playwright()        # → _tmp_welcome_cover.pdf
    page_pdfs.append(pdf_path)

merge_pdfs(page_pdfs, output.pdf)  # alle Seiten in ein PDF
strip_blank_pages(output.pdf)      # Playwright-Leerseiten entfernen
```

## Vorteile

| Problem | Lösung |
|---------|--------|
| `page-break-after: always` ignoriert | **Nicht nötig** — jede Seite ist separat |
| Content auf 2 PDF-Seiten verteilt | **Unmöglich** — 1 HTML = 1 PDF-Seite |
| Weissraum am Seitenende | Page-spec = exakte Content-Höhe |
| Diamond-Ecken auf überlaufenden Seiten | Jede Seite hat eigenen Container |
| CSS-Overflow-Fixes | Nicht nötig |

## render_pdf() Funktion

```python
def render_page(html_str, width, height, output_pdf):
    tmp_html = output_pdf.with_suffix(".html")
    tmp_html.write_text(html_str)  # Temp-Datei (vermeidet Windows 260-Zeichen-Limit)
    
    # Subprozess mit Playwright
    subprocess.run([python, "-c", script,
        f"file:///{tmp_html}", output_pdf, width, height])
    
    tmp_html.unlink()
```

## Blank Page Stripping

Playwright erzeugt manchmal 1 leere Extra-Seite pro gerenderter HTML (Chromium Bug). 
Strip passiert NACH merge_pdfs() in main():

```python
doc = fitz.open(out_path)
pages_to_keep = [i for i in range(len(doc)) if doc[i].get_text().strip()]
if len(pages_to_keep) < len(doc):
    clean = fitz.open()
    for i in pages_to_keep:
        clean.insert_pdf(doc, from_page=i, to_page=i)
    doc.close()
    clean.save(out_path)
    clean.close()
```

## Dokumentstruktur pro Seite

Jede HTML-Seite enhält GENAU EINEN Page-Container:
```html
<!DOCTYPE html>
<html>
<head><style>/* CSS + page-break-reset */</style></head>
<body>
  <div class="welcome-page">  <!-- EIN Container -->
    ...Content...
  </div>
</body></html>
```

## page-break-reset CSS

Da jede Seite einzeln gerendert wird, müssen page-break-Eigenschaften im CSS deaktiviert werden:
```css
.welcome-page, .ritual-page, .closing-page, .journal-page,
.journal-quote-page, .print-page, .product-card,
.product-page {
  page-break-after: auto !important;
  break-after: auto !important;
}
@media print { /* Gleiche Regeln */ }
```

## Builders

Jeder Builder ist eine Funktion `builder(deck, supp, pages, css_content, tcss)`:
- `pages` ist eine Liste — Builder hängen Tupel an: `(id, width, height, html_string)`
- Kein return-Wert nötig
- Builder können das CSS unverändert nutzen (anger-design-system.css)
- Theme-Farben werden als CSS-Variablen via `theme_css_vars(deck)` übergeben

## Fallstricke

1. **Windows Pfad-Limit (260 Zeichen)**: HTML muss in Temp-Datei, nicht als CLI-Argument
2. **Playwright Venv**: System-Python hat oft kein playwright → Fallback zu Hermes venv
3. **fitz Permission Error**: `doc.close()` VOR `clean.save()` — sonst Cannot remove file
4. **CSS page-break nach wie vor**: `@media print { .closing-page { page-break-after: always; } }` im anger-design-system.css überschreibt inline-Regeln. Lösung: `.closing-single` als neue Klasse OHNE page-break
