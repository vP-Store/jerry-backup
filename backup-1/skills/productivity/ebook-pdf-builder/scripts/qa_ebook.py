#!/usr/bin/env python3
"""QA script for eBook PDFs. Checks page count, chapters, prompts, formatting."""
import fitz, re, sys, os

def qa_ebook(pdf_path, expected_pages=26, expected_chapters=None, branding="vpdeDigital"):
    """Run QA checks on an eBook PDF. Returns (passed, errors, warnings, infos)."""
    if expected_chapters is None:
        expected_chapters = [
            "Chapter 1", "Chapter 2", "Chapter 3", "Chapter 4",
            "Chapter 5", "Chapter 6", "Chapter 7", "Chapter 8"
        ]
    
    doc = fitz.open(pdf_path)
    errors = []
    warnings = []
    infos = []
    
    # Page count
    actual = len(doc)
    if actual == expected_pages:
        infos.append(f"Seitenanzahl: {actual} (erwartet {expected_pages})")
    else:
        errors.append(f"Seitenanzahl: {actual} (erwartet {expected_pages})")
    
    # Cover image
    if len(doc[0].get_images()) > 0:
        infos.append("Cover-Bild eingebettet")
    else:
        # Check for base64 embedded image
        text = doc[0].get_text()
        if text.strip():
            infos.append("Cover-Seite mit Text (kein Bild)")
        else:
            errors.append("Cover-Seite leer oder ohne Bild")
    
    # Empty pages
    for i in range(len(doc)):
        text = doc[i].get_text().strip()
        img = len(doc[i].get_images())
        if not text and not img:
            errors.append(f"Seite {i+1}: LEER")
    
    # Chapters
    full_text = ""
    for i in range(len(doc)):
        full_text += doc[i].get_text()
    
    for ch in expected_chapters:
        if ch.lower() in full_text.lower():
            infos.append(f"Kapitel \"{ch}\" gefunden")
        else:
            warnings.append(f"Kapitel \"{ch}\" NICHT gefunden")
    
    # Prompts (30 for shadow-work style eBooks)
    import collections
    prompt_pages_text = ""
    for i in range(2, len(doc)):
        text = doc[i].get_text()
        if "Prompt" in text or re.search(r'\d+\.\s(?:What|When|If|In|How|Who|Which)', text):
            prompt_pages_text += text + "\n"
    
    prompts_found = sum(1 for p in range(1, 31)
                       if re.search(rf'^{p}\.\s', prompt_pages_text, re.MULTILINE))
    if prompts_found >= 25:
        infos.append(f"{prompts_found}/30 Prompts vorhanden")
    else:
        errors.append(f"Nur {prompts_found}/30 Prompts gefunden")
    
    # Closing
    if "Closing Blessing" in full_text or "closing" in full_text.lower():
        infos.append("Closing/Blessing vorhanden")
    else:
        warnings.append("Closing/Blessing fehlt")
    
    # Journal
    if "Journal" in full_text:
        infos.append("Journal-Vorlage vorhanden")
    
    # Branding
    if branding in full_text:
        infos.append(f"{branding} Branding vorhanden")
    else:
        warnings.append(f"{branding} Branding fehlt")
    
    # Cross-selling
    if "vp-store.de" in full_text or "oracle deck" in full_text.lower():
        infos.append("Cross-Selling vorhanden")
    
    # Word count
    total_words = sum(len(doc[i].get_text().split()) for i in range(len(doc)))
    infos.append(f"~{total_words} Wörter gesamt")
    if total_words < 4000:
        warnings.append(f"Nur {total_words} Wörter — wenig für eBook")
    elif total_words > 10000:
        infos.append(f"{total_words} Wörter — sehr umfangreich")
    
    # File size
    size_mb = os.path.getsize(pdf_path) / (1024*1024)
    infos.append(f"{size_mb:.1f} MB")
    
    doc.close()
    
    passed = len(errors) == 0
    return passed, errors, warnings, infos

if __name__ == "__main__":
    pdf = sys.argv[1] if len(sys.argv) > 1 else r"D:\jerrys-brain\ebooks\shadow-work-for-beginners\Shadow_Work_for_Beginners_PREMIUM.pdf"
    expected = int(sys.argv[2]) if len(sys.argv) > 2 else 26
    
    passed, errors, warnings, infos = qa_ebook(pdf, expected)
    
    print("="*60)
    print(f"QA: {os.path.basename(pdf)}")
    print("="*60)
    print(f"✅ Infos: {len(infos)}  ⚠️ Warnings: {len(warnings)}  ❌ Errors: {len(errors)}")
    print()
    for i in infos: print(f"  ✅ {i}")
    for w in warnings: print(f"  ⚠️  {w}")
    for e in errors: print(f"  ❌ {e}")
    print()
    if passed:
        print("✅ QA BESTANDEN")
    else:
        print("❌ QA NICHT BESTANDEN")
        sys.exit(1)
