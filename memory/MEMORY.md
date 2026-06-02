Roacle 6-PDF: Product_v1(33p,89×127mm)+Welcome(A5,3p)+Ritual(A4,1/Seite)+Journal(A4,33p)+Closing(A4,2p)+Cards(A4,29p). Build via roacle_build.py. Templates in jerry_tools.py. Wissen in second_brain/. Kritisch: mm NOT pts; footer y=278(A4)/195(A5); lm() vor multi_cell; strip **; new_x/YPos.
§
Silent="mach alles fertig"=keine Zwischen-Updates. Morty Watch bei "zeig mir",Deutsch,nervös,Excel,DeepSeek. Produkte: Englisch,33 Seiten,8.99$,Inventory in ALLE CSV. Wissen in second_brain/.
§
Token-Spar-Tricks: execute_code mit sys.path.insert(0, jerry_path) für Batch-Ops. second_brain/ statt skill_view() (-90%). Memory kompakt halten (<800 chars). jerry_tools.py für batch read/write/run.
§
Inventory: 2 CSV copies (roacle alles - Kopie & Kopie - Kopie) + 1 XLSX in Rick Sanchez/. CSV=semicolons, cols: Product Name;Full Folder Name;Main Theme;Status(Existing/New/Planned);Version(v1/v3);Cards(28/33);Price(8.99);Priority;Notes. Status green=New(fertig), blue=Existing(v3), red=Planned. After every build: update BOTH CSVs + optionally regenerate XLSX via inventory-xlsx-generator ref.
§
Rick: Grok --output-format json REQUIRED (no browser). 1/min. 3/batch max. Pastel watercolor. Abs path needed.
§
Card source MD: **Card N — Title** + **Prompts** (NOT ### Card N: Title). Wrong format → Cards.pdf skipped + Product v1 nur 5 Seiten. Verify mit scripts/verify-pdfs.py.
§
Team-Rollen (2026-06-02): Jerry=Orchestrator (delegiert, koordiniert). Morty startet: wählt Thema aus Inventory, schreibt ALLE Inhalte (28 Karten, Welcome, Ritual, Journal, Closing, Etsy). Rick generiert Bilder per Grok CLI (grok agent headless -m grok-composer-2.5-fast). Summer baut 6 PDFs aus Inhalten+Bildern via roacle_build.py. Beth reviewt ALLE PDFs mit QA-Checkliste.md, meldet Fehler an Jerry. Jerry prüft Kritik, leitet Verbesserungstask an Summer/Morty/Rick weiter. Morty verschiebt Files + updated Inventory. Alle DeepSeek (ausser Rick=nur Grok für Bilder).
§
Pinterest: Scott will Pin-Automation für Oracle Decks. API-Weg (App auf developers.pinterest.com, Access Token von dort, kein Browser-Login). Ich baue pinterest_poster.py nach Token-Erhalt.