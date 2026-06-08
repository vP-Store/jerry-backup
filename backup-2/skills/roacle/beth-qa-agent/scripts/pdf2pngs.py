#!/usr/bin/env python3
"""pdf2pngs.py — Konvertiert PDF-Seiten eines Roacle Decks in PNG-Bilder
für Beth's visuellen QA-Check.

Usage:
    python3 scripts/pdf2pngs.py -d "inner-critic"
    python3 scripts/pdf2pngs.py -d "inner-critic" --pdf "Cards"  # nur bestimmte PDF
    python3 scripts/pdf2pngs.py -d "inner-critic" --page 5       # nur Seite 5
    python3 scripts/pdf2pngs.py -d "inner-critic" --clean        # alte PNGs löschen
"""

import argparse
import shutil
from pathlib import Path

try:
    import fitz  # pymupdf
except ImportError:
    print("❌ pymupdf nicht installiert. Installiere mit: pip install pymupdf")
    exit(1)

BASE = Path(r"C:\Users\kevin\Desktop\Rick Sanchez")
QA_SNAPSHOTS = BASE / "qa" / "snapshots"


def get_pdf_paths(deck_name: str) -> list[tuple[str, Path]]:
    """Findet alle PDFs eines Decks. Gibt (Name, Pfad) zurück."""
    deck_pdfs = BASE / "projekte" / deck_name / "pdfs"
    pdfs_dir = BASE / "projekte" / deck_name

    candidates = sorted(pdfs_dir.glob("*.pdf")) + sorted(deck_pdfs.glob("*.pdf"))

    if not candidates:
        # Vielleicht im tests-Ordner?
        tests_dir = BASE / "tests"
        for test_dir in sorted(tests_dir.glob(f"*{deck_name}*")):
            candidates.extend(test_dir.rglob("*.pdf"))
            candidates.extend((test_dir / "PDFs").rglob("*.pdf"))

    if not candidates:
        print(f"❌ Keine PDFs gefunden für Deck '{deck_name}'")
        print(f"   Gesucht in: {pdfs_dir}, {deck_pdfs}")
        return []

    results = []
    for pdf_path in candidates:
        name = pdf_path.stem  # z.B. "Product v1"
        results.append((name, pdf_path))
    return results


def convert_pdf_to_pngs(
    pdf_path: Path,
    output_dir: Path,
    pdf_label: str,
    page_filter: int | None = None,
) -> list[Path]:
    """Konvertiert eine PDF in PNG-Seiten. Gibt Liste der generierten PNGs zurück."""
    try:
        doc = fitz.open(str(pdf_path))
    except Exception as e:
        print(f"   ❌ Kann PDF nicht öffnen: {e}")
        return []

    generated = []
    pages_to_convert = [page_filter] if page_filter is not None else range(len(doc))

    for page_num in pages_to_convert:
        if page_num < 0 or page_num >= len(doc):
            print(f"   ⚠️  Seite {page_num+1} existiert nicht (PDF hat {len(doc)} Seiten)")
            continue

        page = doc[page_num]
        # 200 DPI für gute Lesbarkeit ohne riesige Dateien
        mat = fitz.Matrix(2.0, 2.0)  # 2x Zoom ≈ 144 DPI
        pix = page.get_pixmap(matrix=mat)
        page_label = f"{page_num+1:02d}"
        png_path = output_dir / f"{pdf_label}_Seite_{page_label}.png"
        pix.save(str(png_path))
        generated.append(png_path)

    doc.close()
    return generated


def main():
    parser = argparse.ArgumentParser(description="PDF-Seiten als PNGs für Beth's QA-Check")
    parser.add_argument("-d", "--deck", required=True, help="Deck-Name (z.B. inner-critic)")
    parser.add_argument("--pdf", help="Nur bestimmte PDF verarbeiten (z.B. 'Cards', 'Product v1')")
    parser.add_argument("--page", type=int, help="Nur eine bestimmte Seite konvertieren (1-indexed)")
    parser.add_argument("--clean", action="store_true", help="Alte PNGs für dieses Deck löschen")
    args = parser.parse_args()

    deck_name = args.deck
    output_dir = QA_SNAPSHOTS / deck_name

    # Clean-Modus
    if args.clean and output_dir.exists():
        shutil.rmtree(output_dir)
        print(f"🧹 Alte Snapshots gelöscht: {output_dir}")
        return

    output_dir.mkdir(parents=True, exist_ok=True)

    # Alle PDFs finden
    pdfs = get_pdf_paths(deck_name)
    if not pdfs:
        exit(1)

    print(f"📄 {len(pdfs)} PDF(s) gefunden für '{deck_name}'")
    print(f"📁 Ziel: {output_dir}\n")

    total_pngs = 0

    for pdf_label, pdf_path in pdfs:
        # Filter nach PDF-Name
        if args.pdf and args.pdf.lower() not in pdf_label.lower():
            continue

        print(f"🔍 {pdf_label}.pdf ({pdf_path.name})...")
        page_filter = args.page - 1 if args.page is not None else None

        if args.page is not None:
            print(f"   → Nur Seite {args.page}")
        else:
            print(f"   → Alle Seiten")

        pngs = convert_pdf_to_pngs(pdf_path, output_dir, pdf_label, page_filter)
        for png in pngs:
            size_kb = png.stat().st_size / 1024
            print(f"   ✅ {png.name} ({size_kb:.0f} KB)")
        total_pngs += len(pngs)

    print(f"\n{'='*50}")
    print(f"✅ {total_pngs} PNGs generiert in:")
    print(f"   {output_dir}")
    print(f"\n📋 Beth's QA-Snapshots bereit!")


if __name__ == "__main__":
    main()
