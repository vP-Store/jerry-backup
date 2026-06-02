# XLSX Inventory Generator — Roacle Product Tracking

## Purpose
Generate a styled 3-sheet XLSX inventory of all Roacle Oracle decks, showing what exists (fertig), what's in progress, and what's planned.

## Script (run via execute_code)

```python
import openpyxl, csv, os
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter
from collections import defaultdict
from datetime import datetime

CSV_PATH = r"C:\Users\kevin\Desktop\roacle alles - Kopie - Kopie\Roacle_Product_Inventory.csv"
OUTPUT = r"C:\Users\kevin\Desktop\Rick Sanchez\Roacle_Product_Inventory.xlsx"

# Read CSV
decks = []
with open(CSV_PATH, "r", encoding="utf-8-sig") as f:
    reader = csv.DictReader(f, delimiter=";")
    for row in reader:
        if row.get("Product Name") and row["Product Name"].strip():
            decks.append(row)

# Styles
green_fill = PatternFill(start_color="C6EFCE", end_color="C6EFCE", fill_type="solid")
yellow_fill = PatternFill(start_color="FFEB9C", end_color="FFEB9C", fill_type="solid")
blue_fill = PatternFill(start_color="BDD7EE", end_color="BDD7EE", fill_type="solid")
red_fill = PatternFill(start_color="FFC7CE", end_color="FFC7CE", fill_type="solid")
header_fill = PatternFill(start_color="4472C4", end_color="4472C4", fill_type="solid")
header_font = Font(bold=True, color="FFFFFF", size=11)
title_font = Font(bold=True, size=14, color="1F4E79")
normal_font = Font(size=10)
thin_border = Border(left=Side(style='thin'), right=Side(style='thin'),
                     top=Side(style='thin'), bottom=Side(style='thin'))
wrap_align = Alignment(wrap_text=True, vertical='center')

def status_fill(status):
    if status == "New": return green_fill
    if "Existing" in str(status): return blue_fill
    if status == "Planned": return red_fill
    return PatternFill()

# Create workbook
wb = openpyxl.Workbook()

# --- SHEET 1: Komplette Übersicht ---
ws1 = wb.active
ws1.title = "Komplette Übersicht"
ws1.merge_cells('A1:I1')
ws1['A1'] = "Roacle Oracle Decks — Komplette Inventory-Übersicht"
ws1['A1'].font = title_font
ws1['A1'].alignment = Alignment(horizontal='center')
ws1.merge_cells('A2:I2')
ws1['A2'] = f"Stand: {datetime.now().strftime('%d.%m.%Y %H:%M')}"
ws1['A2'].font = Font(italic=True, size=10, color="666666")
ws1['A2'].alignment = Alignment(horizontal='center')

headers = ["#", "Produktname", "Thema", "Status", "Version", "Karten", "Preis", "Priorität", "Notizen"]
widths = [4, 42, 28, 14, 10, 8, 8, 10, 60]
for ci, (h, w) in enumerate(zip(headers, widths), 1):
    c = ws1.cell(row=4, column=ci, value=h)
    c.font = header_font; c.fill = header_fill; c.border = thin_border
    c.alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
    ws1.column_dimensions[get_column_letter(ci)].width = w

for ri, d in enumerate(decks, 5):
    values = [ri-4, d["Product Name"], d["Main Theme"], d["Status"],
              d["Version"], d["Cards"], f"${d['Price USD']}",
              d["Priority"], d.get("Notes", "")]
    for ci, v in enumerate(values, 1):
        c = ws1.cell(row=ri, column=ci, value=v)
        c.font = normal_font; c.border = thin_border; c.alignment = wrap_align
        if d["Status"] == "New": c.fill = green_fill
        elif "Existing" in d["Status"]: c.fill = blue_fill
        elif d["Status"] == "Planned": c.fill = red_fill

ws1.freeze_panes = 'A5'
ws1.auto_filter.ref = f"A4:I{4+len(decks)}"

# --- SHEET 2: Nach Thema ---
ws2 = wb.create_sheet("Nach Thema")
ws2['A1'] = "Decks nach Thema sortiert"
ws2['A1'].font = title_font

by_theme = defaultdict(list)
for d in decks:
    by_theme[d["Main Theme"]].append(d)

th = ["Thema", "Produktname", "Status", "Version"]
for ci, h in enumerate(th, 1):
    c = ws2.cell(row=3, column=ci, value=h)
    c.font = header_font; c.fill = header_fill; c.border = thin_border

ws2.column_dimensions['A'].width = 32
ws2.column_dimensions['B'].width = 42
ws2.column_dimensions['C'].width = 14
ws2.column_dimensions['D'].width = 10

row = 4
for theme in sorted(by_theme.keys()):
    for i, d in enumerate(by_theme[theme]):
        ws2.cell(row=row, column=1, value=theme if i==0 else "").border = thin_border
        ws2.cell(row=row, column=2, value=d["Product Name"]).border = thin_border
        sc = ws2.cell(row=row, column=3, value=d["Status"]); sc.border = thin_border
        sc.fill = status_fill(d["Status"])
        ws2.cell(row=row, column=4, value=d["Version"]).border = thin_border
        row += 1

# --- SHEET 3: Statistik ---
ws3 = wb.create_sheet("Statistik")
ws3['A1'] = "Inventory — Statistik"
ws3['A1'].font = title_font

total = len(decks)
new_count = sum(1 for d in decks if d["Status"] == "New")
exist_count = sum(1 for d in decks if "Existing" in d.get("Status",""))
plan_count = sum(1 for d in decks if d["Status"] == "Planned")
stats = [
    ("Gesamt Decks", total),
    ("FERTIG (v1, PDFs gebaut)", new_count),
    ("V3 BESTEHEND (muss als v1 neugebaut)", exist_count),
    ("GEPLANT (noch nicht gestartet)", plan_count),
    ("Nächstes Deck-Ziel:", "Mother Wound → dann Abandonment Wound oder Inner Critic"),
]
for ri, (label, val) in enumerate(stats, 3):
    ws3.cell(row=ri, column=1, value=label).font = Font(bold=True, size=11)
    ws3.cell(row=ri, column=2, value=str(val)).font = Font(size=14, bold=True, color="1F4E79")
ws3.column_dimensions['A'].width = 40
ws3.column_dimensions['B'].width = 50

wb.save(OUTPUT)
print(f"XLSX saved: {OUTPUT}")
```

## When to run
After any deck build + CSV update, to keep the visual inventory current. Run via execute_code with the script above imported from this file.
