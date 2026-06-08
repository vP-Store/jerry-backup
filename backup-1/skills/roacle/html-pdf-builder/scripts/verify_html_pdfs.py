#!/usr/bin/env python3
"""
Quick PDF verification script for HTML/CSS builder output.
Usage: python3 verify_html_pdfs.py <pdfs_directory>
Checks: page count, blank pages, markdown artifacts, content completeness.
"""

import sys, re
from pathlib import Path

try:
    import fitz
except ImportError:
    print("ERROR: PyMuPDF (fitz) not installed. Run: uv pip install pymupdf")
    sys.exit(1)

def check_pdf(path):
    """Check a single PDF and return issues."""
    doc = fitz.open(str(path))
    issues = []
    info = {"pages": doc.page_count, "blanks": 0, "size_kb": path.stat().st_size // 1024}

    for i in range(doc.page_count):
        text = doc[i].get_text()
        if len(text.strip()) < 15:
            info["blanks"] += 1
            issues.append(f"  ⚠️  Page {i+1}: blank (only {len(text.strip())} chars)")
        
        # Check for markdown artifacts
        if "**" in text:
            issues.append(f"  ❌ Page {i+1}: contains '**' markdown artifact")
        if "[[" in text or "]]" in text:
            issues.append(f"  ❌ Page {i+1}: contains '[[ ]]' markdown artifact")
    
    # Page size check
    if doc.page_count > 0:
        r = doc[0].rect
        info["width_mm"] = round(r.width * 0.3528, 1)
        info["height_mm"] = round(r.height * 0.3528, 1)
    
    info["issues"] = issues
    return info

def main():
    if len(sys.argv) < 2:
        print("Usage: python3 verify_html_pdfs.py <pdfs_directory>")
        sys.exit(1)
    
    pdf_dir = Path(sys.argv[1])
    if not pdf_dir.exists():
        print(f"ERROR: Directory not found: {pdf_dir}")
        sys.exit(1)
    
    pdfs = sorted(pdf_dir.glob("*.pdf"))
    if not pdfs:
        print(f"No PDFs found in {pdf_dir}")
        sys.exit(1)
    
    print(f"Verifying {len(pdfs)} PDFs in {pdf_dir}...\n")
    
    all_ok = True
    for pdf in pdfs:
        info = check_pdf(pdf)
        status = "✅" if not info["issues"] else "❌"
        print(f"{status} {pdf.name}")
        print(f"   {info['pages']} pages, {info['blanks']} blank, {info['size_kb']} KB", end="")
        if "width_mm" in info:
            print(f" ({info['width_mm']}×{info['height_mm']}mm)")
        else:
            print()
        for issue in info["issues"]:
            print(issue)
        if info["issues"]:
            all_ok = False
    
    print(f"\n{'✅ ALL PASS' if all_ok else '❌ SOME FAILED'}")

if __name__ == "__main__":
    main()
