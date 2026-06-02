# Roacle Design-Patterns (fpdf2)

## Farbpalette (Navy/Gold)
```python
C_BG      = (18, 22, 50)    # Dunkles Navy
C_BG2     = (28, 35, 65)    # Helleres Navy (BG Pattern)
C_GOLD    = (192, 158, 60)  # Gold
C_GOLT    = (210, 185, 90)  # Helles Gold
C_GOLD_DM = (160, 130, 45)  # Dunkles Gold
C_TEXT    = (248, 238, 210) # Warmes Creme (Text)
C_DIM     = (200, 190, 165) # Gedämpftes Creme (Subtitel)
C_BORDER  = (60, 70, 100)   # Rahmen
```

## Fonts
- T (Titel): Constantia Bold (constanb.ttf)
- B (Body): Georgia (georgia.ttf, georgiab.ttf, georgiai.ttf)
- Fallback: Arial wenn Georgia/Constantia fehlt

## Box-Rahmen (doppelt)
```python
# Äusserer Rahmen
self.set_draw_color(*C_BORDER); self.set_line_width(0.6)
self.rect(14, 14, PW - 28, PH - 28)
# Gold-Zwischenrahmen
self.set_draw_color(*C_GOLD); self.set_line_width(0.18)
self.rect(18, 18, PW - 36, PH - 36)
# Innerer Rahmen (dünn, dunkelgold)
self.set_draw_color(*C_GOLD_DM); self.set_line_width(0.08)
self.rect(20, 20, PW - 40, PH - 40)
```

## Gold-Linie mit Diamant
```python
def _gold_rule(self, y):
    self.set_draw_color(*C_GOLD); self.set_line_width(0.12)
    self.line(22, y, PW - 22, y)
    self._diamond(PW / 2, y, 1.3)
    # Dünne Zweitlinie
    self.set_draw_color(*C_BORDER); self.set_line_width(0.08)
    self.line(22, y + 0.6, PW - 22, y + 0.6)
```

## Mini-Diamant
```python
def _diamond(self, cx, cy, s=2):
    self.set_fill_color(*C_GOLD)
    self.polygon([(cx, cy - s), (cx + s, cy), (cx, cy + s), (cx - s, cy)], style="F")
```

## Ecken-Ornamente
```python
for (cx, cy), dx, dy in corners:
    self.rect(cx + dx * 0.3, cy + dy * 0.3, 4 * dx, 0.5, "F")
    self.rect(cx + dx * 0.3, cy + dy * 0.3, 0.5, 4 * dy, "F")
```

## Hintergrund-Pattern
```python
self.set_draw_color(*C_BG2); self.set_line_width(0.05)
for x in range(22, PW - 10, 14):
    self.line(x, 10, x, PH - 10)
```

## Diamenten-Reihe (oben/unten)
```python
n = 9; sp = (PW - 60) / (n - 1)
for i in range(n):
    self._diamond(30 + i * sp, 22.5, 0.8)
```

## Footer
```python
self.set_y(PH - 19)  # A4: 278
self.set_font("B", "I", 6.5); self.set_text_color(*C_GOLD)
self.cell(0, 3, DECK_NAME, align="C", new_x=XPos.LMARGIN, new_y=YPos.NEXT)
# Zweite Zeile falls gewünscht
self.set_font("B", "I", 6); self.set_text_color(*C_DIM)
self.cell(0, 3, extra_text, align="C")
# Diamenten-Reihe
```

## Journaling-Lines
```python
for l in range(18):
    ly = y_lines + l * 11
    if ly > 270: break
    self.set_draw_color(*C_BORDER); self.set_line_width(0.04)
    self.line(M + 4, ly, PW - M - 4, ly)
```
