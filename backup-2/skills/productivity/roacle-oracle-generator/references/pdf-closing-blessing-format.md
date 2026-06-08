# Closing Blessing & Thank You — A4 Format

## Overview
A4 document (210×297 mm), 2 pages: cover + blessing content.

## Page Structure
| Page | Content |
|------|---------|
| p1 | **Cover** — deck title, "Closing Blessing & Thank You" subtitle, gentle excerpt, Roacle branding |
| p2 | **Blessing** — full blessing text with bold/italic formatting, gold separators |

## Design
Same navy/gold theme as Ritual Companion. Key elements:
- Bold parsing: `**text**` → rendered in Georgia Bold + gold color
- Italic parsing: `*text*` → rendered in Georgia Italic + dim color
- Line breaks: lines ending with 2+ spaces create visible line breaks
- `---` separator → rendered as gold ruler with diamond
- Mixed formatting on same line (e.g. "The father wound does not get the final word. **Your healing does.**")

## Rich Text Rendering
Use a `_render_mixed_text(line)` method that:
1. Splits line on `**` and `*` markers
2. Alternates between regular, bold, and italic styles
3. Tracks x-position manually with `get_string_width()`
4. Uses `set_xy()` + `cell()` for each segment

```python
def _render_mixed_text(self, line):
    parts = re.split(r'(\*\*.+?\*\*|\*.+?\*)', line)
    x_start = self.get_x()
    for part in parts:
        if part.startswith('**') and part.endswith('**'):
            text = part[2:-2]
            self.set_font("B", "B", 9.5)
            self.set_text_color(*C_GOLD_LT)
        elif part.startswith('*') and part.endswith('*'):
            text = part[1:-1]
            self.set_font("B", "I", 9.5)
            self.set_text_color(*C_DIM)
        else:
            self.set_font("B", "", 9.5)
            self.set_text_color(*C_TEXT)
            text = part
        self.cell(self.get_string_width(text) + 0.5, 5.5, text)
    self.ln(6)
```

## Implementation Notes
- Line break detection: lines ending with `\s\s` or `\n` without content → use `ln()`
- Footer at y=278mm
- Script reference: `generate_closing_blessing.py` in Jerry workspace
