# Sheets API Fallback: Read via Drive Download + openpyxl

When `$GAPI sheets get` fails with `HttpError 403: Google Sheets API has not been used in project X before or it is disabled`, the Sheets API is not enabled in the Google Cloud project. To read spreadsheet content without enabling it:

## Workaround

```bash
# 1. Find the file via Drive search
$GAPI drive search "filename.xlsx" --max 5

# 2. Download as xlsx (Drive export auto-converts Sheets→xlsx)
$GAPI drive download FILE_ID --output /path/to/output.xlsx

# 3. Parse with openpyxl in Python
python -c "
import openpyxl
wb = openpyxl.load_workbook('/path/to/output.xlsx')
for sheet_name in wb.sheetnames:
    print(f'=== {sheet_name} ===')
    ws = wb[sheet_name]
    for row in ws.iter_rows(values_only=True):
        if any(cell is not None for cell in row):
            print(' | '.join(str(c) if c is not None else '' for c in row))
"
```

## From execute_code

```python
import openpyxl

path = "C:/path/to/output.xlsx"
wb = openpyxl.load_workbook(path)
for sheet_name in wb.sheetnames:
    ws = wb[sheet_name]
    for row in ws.iter_rows(values_only=True):
        if any(cell is not None for cell in row):
            print(...)
```

## Notes

- `drive download` on a Sheets file auto-exports to xlsx (sensible default).
- openpyxl is usually available in the Hermes venv (installed as dependency).
- This only works for reading. Writing/updating cells requires the Sheets API.
- The Drive API must be enabled (needed for `drive download`). If Drive API also fails, enable it first.
