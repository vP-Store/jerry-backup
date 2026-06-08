# Inline Styles vs `<style>` Blocks in Playwright PDF

## The Problem

When rendering per-page HTML to PDF via Playwright, **how you deliver CSS** determines whether the page renders with content or stays blank.

## Two Working Approaches

### Approach A: Full HTML Document + `<style>` Block (Journal/Guidebook style)

Every page is wrapped as a complete HTML document:

```python
def render(html, w, h, name):
    full = f'''<!DOCTYPE html><html><head><meta charset="utf-8"><style>
    .page {{ width: {w}px; height: {h}px; overflow: hidden; background: #F5F0E6; }}
    .title {{ font-size: 22px; color: #A84848; }}
    </style></head><body>{html}</body></html>'''
    # ... write to file, render via Playwright
```

**Kritisch:** Der `html`-Parameter MUSS ein reines Content-Fragment sein (nur `<div>`-Elemente). Er darf KEINE eigenen `<html>`, `<head>`, `<style>` oder `<body>`-Tags enthalten. Sonst entstehen NESTED HTML-Tags:

```html
<!-- FALSCH — Content enthält bereits <html> -->
<html><head><style>.myclass{...}</style></head><body>
  <div class="page">...</div>
</body></html>

<!-- render() wrappt nochmal → NESTED! → Browser ignoriert inneres <style> → leere PDF -->
<!DOCTYPE html><html><head><style>...</style></head><body>
  <html><head><style>.myclass{...}</style></head><body>
    <div class="page">...</div>
  </body></html>
</body></html>
```

### Approach B: Inline Styles Only (Product V3 style)

Every style attribute is written directly on each element:

```python
html = f'''<div style="width:{w}px;height:{h}px;overflow:hidden;background:{C['bg']};">
  <div style="font-size:22px;color:{C['red']};">{title}</div>
</div>'''
```

**Vorteil:** Kein `<style>`-Block nötig, funktioniert auch wenn `render()` ein volles HTML-Dokument darum baut. Kein Risiko von Nested-Tags.

**Nachteil:** Wiederholt sich, schwerer zu warten.

## Which One to Choose

| Kriterium | `<style>` Block | Inline Styles |
|-----------|---------------|---------------|
| Wartbarkeit | ✅ Zentral | ❌ Überall |
| Render-Zuverlässigkeit | ⚠️ Nur bei korrektem HTML | ✅ Immer |
| SEO/Debug | ✅ Saubere HTMLs | ❌ Aufgebläht |
| Empfehlung | Bei einfachem Design | Bei komplexem/kritischem Design |

**Faustregel:** Wenn der Generator < 500 Zeilen ist, sind `<style>`-Blöcke OK. Wenn er komplexer wird (mehrere Builder, viele Seiten-Typen), auf Inline-Styles umsteigen — das eliminiert eine ganze Klasse von Render-Bugs.

## Diagnose: Leere PDFs trotz erfolgreichem Render

Wenn `render()` `True` zurückgibt (PDF existiert, > 0 Bytes) aber `fitz.open(pdf).get_text()` 0 chars liefert:

1. Check: Hat der HTML-String `<html>` oder `<!DOCTYPE>` im Inneren? → Nested-Tags
2. Check: Wird die `render()`-Funktion von mehreren Buildern aufgerufen die unterschiedliche HTML-Strukturen liefern?
3. Fix: Entweder ALLE Builder auf Fragment-Content umstellen (Approach A) oder ALLE auf Inline-Styles (Approach B). Nicht mischen.

## Produkt V3 als Referenz (Inline-Style only)

`generate_deck_v5.py` hat Product V3 komplett mit Inline-Styles gebaut → 33 Seiten, 0 Errors. Journal/Guidebook nutzen `<style>`-Blöcke via `render()` → 42+38 Seiten, 0 Errors. Welcome/Ritual wurden von `<style>` auf Inline umgestellt (wegen Nested-Tags) → 3+6 Seiten, 0 Errors.

**Lessons learned:** 124 Seiten, 6 PDFs, 0 Errors, 2 verschiedene CSS-Strategien, beide funktionieren wenn korrekt angewendet.
