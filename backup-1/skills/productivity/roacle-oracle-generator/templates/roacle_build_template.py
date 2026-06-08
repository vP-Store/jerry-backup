#!/usr/bin/env python3
"""
Roacle Master Builder — generates all 6 PDFs from config.json + source MDs.
See full version at: C:\Users\kevin\Desktop\Rick Sanchez\Jerry\roacle_build.py

Usage: python3 roacle_build.py
Reads config from: C:\Users\kevin\Desktop\Rick Sanchez\roacle_config.json

Dependencies: pip install fpdf2
"""
# Full source code at the path above. This template documents the interface:
# - build_product_v1(cfg) -> Product v1.pdf (33p, 89x127mm)
# - build_welcome(cfg) -> Welcome Guide.pdf (3p, A5)
# - build_rituals(cfg) -> Ritual Companion.pdf (6-7p, A4)
# - build_journal(cfg) -> Journal.pdf (33p, A4)
# - build_closing(cfg) -> Closing Blessing.pdf (2p, A4)
# - build_cards(cfg) -> Cards.pdf (29p, A4)
# - copy_to_fertig(cfg) -> copies to fertig fur claude/ with PDFs/ + MDs/
