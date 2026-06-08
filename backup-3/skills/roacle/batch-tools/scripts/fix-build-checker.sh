#!/bin/bash
# Fix: batch-tools.py build checker — updated 2026-06-04
# Changes check from "OK: Product v1.pdf" to "OK: Product v3.pdf"
SCRIPT="/c/Users/kevin/Desktop/Rick Sanchez/scripts/batch-tools.py"
[ ! -f "$SCRIPT" ] && echo "Script not found: $SCRIPT" && exit 1
cp "$SCRIPT" "${SCRIPT}.bak.$(date +%Y%m%d)"
echo "Backup at ${SCRIPT}.bak.$(date +%Y%m%d)"
sed -i 's/"OK: Product v1.pdf"/"OK: Product v3.pdf"/g' "$SCRIPT"
echo "Done. Checker now looks for Product v3.pdf"
