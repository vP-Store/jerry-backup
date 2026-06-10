#!/usr/bin/env python3
"""
eBook Universal Builder v3 — PREMIUM EDITION
HTML-Gradient-Cover (kein Bild nötig) + Gold-Akzente + Playwright PDF
"""
import os, re, sys, base64, json

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
CONTENT_PATH = os.path.join(BASE_DIR, "content.md")
COVER_PATH = os.path.join(BASE_DIR, "cover.jpg")

# === CONFIG — anpassbar pro eBook ===
CONFIG_PATH = os.path.join(BASE_DIR, "ebook_config.json")
if os.path.exists(CONFIG_PATH):
    with open(CONFIG_PATH, "r", encoding="utf-8") as f:
        config = json.load(f)
else:
    config = {}

DECK_NAME = config.get("title", os.path.basename(BASE_DIR).replace("-", " ").title())
SUBTITLE = config.get("subtitle", "A Complete Guide")
TAGLINE = config.get("tagline", '"Your journey to healing begins here."')
SLUG = config.get("slug", os.path.basename(BASE_DIR))
COVER_GRADIENT = config.get("cover_gradient", "linear-gradient(135deg, #1a1a2e 0%, #16213e 50%, #0f3460 100%)")
COVER_ACCENT = config.get("cover_accent", "#c4a24a")
COVER_TEXT_COLOR = config.get("cover_text_color", "#f5f0e6")
BG_COLOR = config.get("bg_color", "#f5f0e6")
PAGE_COUNT = config.get("page_count", 25)

PDF_NAME = f"{SLUG}_PREMIUM.pdf"
PDF_PATH = os.path.join(BASE_DIR, PDF_NAME)

# Cover image (optional)
cover_data_uri = None
if os.path.exists(COVER_PATH):
    with open(COVER_PATH, "rb") as f:
        cover_b64 = base64.b64encode(f.read()).decode()
    cover_data_uri = f"data:image/jpeg;base64,{cover_b64}"


def read_content(path):
    with open(path, "r", encoding="utf-8") as f:
        text = f.read()
    pages = re.split(r'<!-- PAGE \d+[^>]*-->', text, flags=re.IGNORECASE)
    result = []
    for i, content in enumerate(pages):
        if i == 0:
            continue
        content = content.strip()
        if content:
            result.append((i, content))
    return result


def escape_html(text):
    t = text.replace("&", "&amp;")
    t = t.replace("<", "&lt;")
    t = t.replace(">", "&gt;")
    return t


def md_to_html(text):
    lines = text.split("\n")
    html = []
    in_list = False
    for line in lines:
        s = line.strip()
        if s.startswith("### "):
            if in_list: html.append("</ul>"); in_list = False
            html.append(f'<h3>{escape_html(s[4:])}</h3>')
        elif s.startswith("## "):
            if in_list: html.append("</ul>"); in_list = False
            html.append(f'<h2>{escape_html(s[3:])}</h2>')
        elif s.startswith("# "):
            if in_list: html.append("</ul>"); in_list = False
            html.append(f'<h1>{escape_html(s[2:])}</h1>')
        elif s.startswith("---") or s.startswith("___"):
            if in_list: html.append("</ul>"); in_list = False
            html.append('<div class="divider"></div>')
        elif s.startswith("**") and s.endswith("**") and len(s) > 4:
            if in_list: html.append("</ul>"); in_list = False
            html.append(f'<p class="bold-highlight">{escape_html(s[2:-2])}</p>')
        elif s.startswith("*") and s.endswith("*") and len(s) > 2:
            if in_list: html.append("</ul>"); in_list = False
            html.append(f'<p class="italic-quote">{escape_html(s[1:-1])}</p>')
        elif s.startswith("- "):
            if not in_list: html.append('<ul class="bullet-list">'); in_list = True
            html.append(f'<li><span class="bullet">◆</span> {escape_html(s[2:])}</li>')
        elif re.match(r"^\d+[\.\)]\s", s):
            if in_list: html.append("</ul>"); in_list = False
            html.append(f'<p class="num-item">{escape_html(s)}</p>')
        elif s == "":
            if in_list: html.append("</ul>"); in_list = False
        else:
            if in_list: html.append("</ul>"); in_list = False
            t = escape_html(s)
            t = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", t)
            t = re.sub(r"\*(.+?)\*", r"<em>\1</em>", t)
            html.append(f"<p>{t}</p>")
    if in_list: html.append("</ul>")
    return "\n".join(html)


def build_html(pages, has_image_cover):
    page_divs = []
    for idx, (page_num, content) in enumerate(pages):
        html_content = md_to_html(content)
        extra_classes = "title-page" if page_num == 1 else ""
        page_div = f'''
<div class="page {extra_classes}" id="p{page_num}">
    <div class="page-content">
        {html_content}
    </div>
    <div class="page-footer">
        <span class="footer-line"></span>
        <span class="footer-text">{DECK_NAME} — vpdeDigital</span>
        <span class="footer-page">{page_num}</span>
    </div>
</div>'''
        page_divs.append(page_div)
    all_pages = "\n".join(page_divs)

    if has_image_cover:
        cover_style = f"background: url('{cover_data_uri}') center/cover no-repeat;"
        cover_overlay = '<div class="cover-overlay"></div>'
    else:
        cover_style = f"background: {COVER_GRADIENT};"
        cover_overlay = ""

    html = f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<title>{DECK_NAME}</title>
<link href="https://fonts.googleapis.com/css2?family=Playfair+Display:wght@400;700;900&family=Cormorant+Garamond:ital,wght@0,300;0,400;0,500;0,600;0,700;1,300;1,400;1,500&family=Dancing+Script:wght@400;700&display=swap" rel="stylesheet">
<style>
@page {{ margin: 0; size: A4; }}
* {{ margin: 0; padding: 0; box-sizing: border-box; }}
body {{
    font-family: 'Cormorant Garamond', Georgia, serif;
    color: #2a2a2a;
    background: {BG_COLOR};
    line-height: 1.65;
}}
.cover-page {{
    width: 210mm; height: 297mm;
    position: relative;
    overflow: hidden;
    page-break-after: always;
    break-after: page;
    {cover_style}
}}
.cover-overlay {{
    position: absolute; top: 0; left: 0;
    width: 100%; height: 100%;
    background: linear-gradient(to bottom,
        rgba(26,26,46,0.2) 0%,
        rgba(26,26,46,0.7) 50%,
        rgba(26,26,46,0.95) 100%
    );
}}
.cover-content {{
    position: absolute;
    bottom: 60mm;
    left: 0; right: 0;
    text-align: center;
    z-index: 2;
    padding: 0 20mm;
}}
.cover-accent-line {{
    width: 40mm; height: 2px;
    background: linear-gradient(to right, transparent, {COVER_ACCENT}, transparent);
    margin: 0 auto 15mm;
}}
.cover-title {{
    font-family: 'Playfair Display', Georgia, serif;
    font-size: 42pt;
    font-weight: 900;
    color: {COVER_TEXT_COLOR};
    letter-spacing: 3px;
    line-height: 1.15;
    text-shadow: 0 4px 30px rgba(0,0,0,0.5);
    margin-bottom: 8mm;
}}
.cover-subtitle {{
    font-family: 'Cormorant Garamond', Georgia, serif;
    font-size: 18pt;
    font-weight: 300;
    color: {COVER_ACCENT};
    letter-spacing: 6px;
    text-transform: uppercase;
    margin-bottom: 10mm;
}}
.cover-tagline {{
    font-family: 'Dancing Script', cursive;
    font-size: 16pt;
    color: rgba(245,240,230,0.7);
    font-style: italic;
}}
.cover-footer {{
    position: absolute;
    bottom: 15mm;
    left: 0; right: 0;
    text-align: center;
    color: rgba(245,240,230,0.3);
    font-size: 8pt;
    letter-spacing: 3px;
    z-index: 2;
}}
.page {{
    width: 210mm; min-height: 297mm;
    padding: 20mm 25mm 18mm;
    overflow: hidden;
    page-break-after: always;
    break-after: page;
    position: relative;
    background: {BG_COLOR};
}}
.page-content {{ position: relative; z-index: 1; }}
.title-page {{ padding-top: 35mm; text-align: center; }}
.title-page h1 {{ font-size: 28pt; color: #1a1a2e; margin-bottom: 5mm; }}
.title-page .divider {{ width: 50mm; margin: 8mm auto; }}
h1 {{
    font-family: 'Playfair Display', Georgia, serif;
    font-size: 22pt; font-weight: 700;
    color: #1a1a2e; margin-bottom: 5mm; line-height: 1.25;
}}
h2 {{
    font-family: 'Playfair Display', Georgia, serif;
    font-size: 15pt; font-weight: 700;
    color: {COVER_ACCENT}; margin-bottom: 4mm; margin-top: 4mm;
    letter-spacing: 0.5px; line-height: 1.3;
}}
h3 {{
    font-family: 'Playfair Display', Georgia, serif;
    font-size: 12pt; font-weight: 600;
    color: #1a1a2e; margin-bottom: 2mm; margin-top: 3mm;
}}
p {{
    margin-bottom: 2.5mm; text-align: justify;
    font-size: 11pt; line-height: 1.65; color: #2a2a2a;
}}
p.bold-highlight {{
    font-weight: 600; font-size: 11.5pt;
    color: #1a1a2e; margin: 3mm 0; text-align: center;
}}
p.italic-quote {{
    font-style: italic; color: #7a7a7a;
    text-align: center; font-size: 10.5pt;
    margin: 3mm 0; padding: 2mm 10mm; line-height: 1.5;
}}
p.num-item {{ font-size: 11pt; margin: 1.5mm 0; padding-left: 5mm; }}
strong {{ font-weight: 700; color: #1a1a2e; }}
em {{ font-style: italic; }}
ul.bullet-list {{ list-style: none; margin: 2mm 0 3mm 3mm; padding: 0; }}
ul.bullet-list li {{
    margin-bottom: 1.5mm; padding-left: 3mm;
    font-size: 10.5pt; line-height: 1.5; position: relative;
}}
span.bullet {{ color: {COVER_ACCENT}; font-size: 7pt; margin-right: 3mm; }}
.divider {{
    border: none; height: 1px;
    background: linear-gradient(to right, transparent, {COVER_ACCENT}, transparent);
    margin: 5mm 0;
}}
.page-footer {{
    position: absolute; bottom: 8mm; left: 25mm; right: 25mm;
    display: flex; justify-content: space-between; align-items: center;
    font-size: 7.5pt; color: #bbb;
    font-family: 'Cormorant Garamond', Georgia, serif;
}}
.footer-line {{ flex: 1; height: 1px; background: #ddd; margin-right: 5mm; }}
.footer-text {{ letter-spacing: 1px; white-space: nowrap; }}
.footer-page {{ margin-left: 5mm; font-weight: 600; color: {COVER_ACCENT}; }}
.closing-page {{ text-align: center; display: flex; flex-direction: column; justify-content: center; }}
.closing-page h1 {{ text-align: center; margin-bottom: 10mm; }}
.closing-page p {{ text-align: center; font-size: 11pt; line-height: 1.8; }}
.closing-page .divider {{ width: 40mm; margin: 6mm auto; }}
.cover-page .page-footer {{ display: none; }}
</style>
</head>
<body>
<div class="cover-page">
    {cover_overlay}
    <div class="cover-content">
        <div class="cover-accent-line"></div>
        <div class="cover-title">{DECK_NAME}</div>
        <div class="cover-subtitle">{SUBTITLE}</div>
        <div class="cover-tagline">{TAGLINE}</div>
    </div>
    <div class="cover-footer">vpdeDigital</div>
</div>
{all_pages}
</body>
</html>'''
    return html


def main():
    raw_pages = read_content(CONTENT_PATH)
    print(f"Read {len(raw_pages)} content sections")
    has_image_cover = os.path.exists(COVER_PATH)
    html = build_html(raw_pages, has_image_cover)

    html_path = os.path.join(BASE_DIR, f"{SLUG}.html")
    with open(html_path, "w", encoding="utf-8") as f:
        f.write(html)

    html_size_mb = len(html) / (1024 * 1024)
    print(f"HTML written: {html_path}")
    print(f"HTML size: {html_size_mb:.1f} MB")
    print(f"Cover: {'📷 Image' if has_image_cover else '🎨 Gradient (no-cost)'}")

    print("Rendering PDF via Playwright...")
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page()
        page.goto(f"file:///{html_path}", wait_until="networkidle", timeout=60000)
        page.pdf(
            path=PDF_PATH,
            width="210mm", height="297mm",
            margin={"top": "0", "bottom": "0", "left": "0", "right": "0"},
            print_background=True,
        )
        browser.close()

    size_mb = os.path.getsize(PDF_PATH) / (1024 * 1024)
    print(f"PDF written: {PDF_PATH}")
    print(f"PDF size: {size_mb:.1f} MB")
    print(f"\n✅ {DECK_NAME} — Fertig!")


if __name__ == "__main__":
    main()
