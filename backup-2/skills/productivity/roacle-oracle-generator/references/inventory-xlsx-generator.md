# XLSX Inventory Generator — Roacle Product Tracking

## Purpose
Generate a styled single-sheet XLSX inventory of all Roacle Oracle decks, sorted by status (New → Existing → Planned) with color coding and auto-filters.

## Paths (post-restructuring 2026-06-03)

- **CSV source**: `C:\Users\kevin\Desktop\roacle alles - Kopie\Roacle_Product_Inventory.csv` (semicolon-delimited)
- **XLSX output**: `C:\Users\kevin\Desktop\Rick Sanchez\inventory\Roacle_Product_Inventory.xlsx`

## Script (run via execute_code)

```python
import openpyxl, csv, os
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter

BASE = r"C:\Users\kevin\Desktop\Rick Sanchez"
CSV_PATH = r"C:\Users\kevin\Desktop\roacle alles - Kopie\Roacle_Product_Inventory.csv"
XLSX_PATH = f"{BASE}/inventory/Roacle_Product_Inventory.xlsx"

# Read + parse CSV
rows = []
with open(CSV_PATH, "r", encoding="utf-8") as f:
    reader = csv.DictReader(f, delimiter=";")
    for r in reader:
        if r.get("Product Name", "").strip():
            rows.append(r)

# Sort: New first, then Existing, then Planned
status_order = {"New": 0, "Existing": 1, "Planned": 2}
status_fills = {
    "New": PatternFill(start_color="C6EFCE", end_color="C6EFCE", fill_type="solid"),
    "Existing": PatternFill(start_color="BDD7EE", end_color="BDD7EE", fill_type="solid"),
    "Planned": PatternFill(start_color="FCE4D6", end_color="FCE4D6", fill_type="solid"),
}
rows.sort(key=lambda r: (status_order.get(r.get("Status", "Planned"), 99), r.get("Product Name", "")))

# Create workbook
wb = openpyxl.Workbook()
ws = wb.active
ws.title = "Roacle Inventory"

# Styles
hdr_font = Font(name="Calibri", bold=True, size=11, color="FFFFFF")
hdr_fill = PatternFill(start_color="4A5568", end_color="4A5568", fill_type="solid")
thin_border = Border(
    left=Side(style="thin", color="D1D5DB"),
    right=Side(style="thin", color="D1D5DB"),
    top=Side(style="thin", color="D1D5DB"),
    bottom=Side(style="thin", color="D1D5DB"),
)

# Title row
ws.merge_cells("A1:H1")
ws["A1"].value = "🃏 Roacle Oracle Decks — Komplette Inventory-Übersicht"
ws["A1"].font = Font(name="Calibri", bold=True, size=14, color="4A5568")
ws["A1"].alignment = Alignment(horizontal="center", vertical="center")
ws.row_dimensions[1].height = 30

ws.merge_cells("A2:H2")
ws["A2"].value = f"Stand: Juni 2026 | {len(rows)} Produkte | Alle Preise: $8.99 USD"
ws["A2"].font = Font(name="Calibri", size=10, italic=True, color="718096")
ws["A2"].alignment = Alignment(horizontal="center")

# Legend (row 3)
ws["D3"].value = "●  New (fertig)"
ws["D3"].font = Font(name="Calibri", size=9, bold=True, color="006100")
ws["E3"].value = "●  Existing (v3)"
ws["E3"].font = Font(name="Calibri", size=9, bold=True, color="004085")
ws["F3"].value = "●  Planned"
ws["F3"].font = Font(name="Calibri", size=9, bold=True, color="974706")

# Headers (row 4)
headers = ["#", "Product Name", "Theme", "Status", "Version", "Cards", "Priority", "Notes"]
col_widths = [5, 38, 28, 12, 9, 7, 10, 55]
for col, (h, w) in enumerate(zip(headers, col_widths), 1):
    cell = ws.cell(row=4, column=col, value=h)
    cell.font = hdr_font
    cell.fill = hdr_fill
    cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
    cell.border = thin_border
    ws.column_dimensions[get_column_letter(col)].width = w

# Data rows
for i, r in enumerate(rows, 1):
    row_num = i + 4
    status = r.get("Status", "Planned")
    fill = status_fills.get(status, PatternFill())
    values = [
        i,
        r.get("Product Name", ""),
        r.get("Main Theme", ""),
        status,
        r.get("Version", ""),
        int(r.get("Cards", 0)) if str(r.get("Cards", "")).isdigit() else r.get("Cards", ""),
        r.get("Priority", ""),
        r.get("Notes", ""),
    ]
    for col, val in enumerate(values, 1):
        cell = ws.cell(row=row_num, column=col, value=val)
        cell.font = Font(name="Calibri", size=10)
        cell.border = thin_border
        if col in (1, 4, 5, 6):
            cell.alignment = Alignment(horizontal="center", vertical="center")
        else:
            cell.alignment = Alignment(vertical="center", wrap_text=True)
        if col == 4:
            cell.fill = fill
            cell.font = Font(name="Calibri", size=10, bold=True,
                            color={"New": "006100", "Existing": "004085", "Planned": "974706"}.get(status, "000000"))

# Freeze panes + auto-filter
ws.freeze_panes = "A5"
ws.auto_filter.ref = f"A4:H{len(rows) + 4}"

wb.save(XLSX_PATH)
print(f"XLSX saved: {XLSX_PATH} | {len(rows)} products")
```

## Output Format

Single sheet with:
- Title row with deck count
- Legend (green/blue/orange dots)
- Header row (frozen, with auto-filter)
- Sorted by: New → Existing → Planned, then alphabetically by name
- Colored status cells matching CSV convention
- Wrap-able notes column

## When to run

After every deck build + CSV update. The script reads from the primary CSV (copy 1), applies sorting + formatting, and saves to `inventory/`.

