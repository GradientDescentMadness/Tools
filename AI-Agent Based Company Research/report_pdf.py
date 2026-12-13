"""
Turn the research brief (Markdown) into a PDF, using Playwright's headless Chromium.
Needs: pip install markdown-it-py playwright, then playwright install chromium
"""

import html

from markdown_it import MarkdownIt

CSS = """
body { font-family: "Segoe UI", Arial, sans-serif; font-size: 10.5pt; line-height: 1.45; color: #1a1a1a; }
h1 { font-size: 19pt; margin: 0 0 4pt; }
.meta { color: #555; font-size: 9.5pt; margin-bottom: 12pt; padding-bottom: 8pt; border-bottom: 1px solid #ccc; }
h2 { font-size: 13.5pt; margin: 16pt 0 6pt; padding-bottom: 2pt; border-bottom: 1px solid #ddd; break-after: avoid; }
h3 { font-size: 11.5pt; margin: 12pt 0 4pt; break-after: avoid; }
p, li { orphans: 2; widows: 2; }
li { margin: 2pt 0; }
table { border-collapse: collapse; width: 100%; margin: 8pt 0; font-size: 9.5pt; }
th, td { border: 1px solid #bbb; padding: 4pt 6pt; vertical-align: top; text-align: left; }
th { background: #f0f0f0; }
tr { break-inside: avoid; }
blockquote { margin: 6pt 0; padding-left: 10pt; border-left: 3px solid #ccc; color: #333; }
code { font-family: Consolas, monospace; font-size: 9.5pt; }
a { color: #0b57d0; text-decoration: none; overflow-wrap: anywhere; }
"""

FOOTER = (
    '<div style="font-size:8px; width:100%; text-align:center; color:#888;">'
    '<span class="pageNumber"></span> / <span class="totalPages"></span></div>'
)


def markdown_to_html(markdown_text):
    """Render Markdown with tables. Raw HTML in the text is shown as text, not run."""
    try:
        import linkify_it  # noqa: F401  optional: makes bare URLs clickable
        md = MarkdownIt("commonmark", {"html": False, "linkify": True}).enable(["table", "strikethrough", "linkify"])
    except ImportError:
        md = MarkdownIt("commonmark", {"html": False}).enable(["table", "strikethrough"])
    return md.render(markdown_text)


def save_pdf(markdown_text, path, title, subtitle=""):
    """Write the Markdown as an A4 PDF at path, under a title and a line of details."""
    from playwright.sync_api import sync_playwright

    page_html = f"""<!DOCTYPE html>
<html><head><meta charset="utf-8"><title>{html.escape(title)}</title><style>{CSS}</style></head>
<body>
<h1>{html.escape(title)}</h1>
<div class="meta">{html.escape(subtitle)}</div>
{markdown_to_html(markdown_text)}
</body></html>"""

    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(headless=True)  # PDFs need headless Chromium
        try:
            page = browser.new_page(java_script_enabled=False)
            page.set_content(page_html, wait_until="load")
            page.pdf(
                path=str(path),
                format="A4",
                print_background=True,
                margin={"top": "16mm", "bottom": "18mm", "left": "15mm", "right": "15mm"},
                display_header_footer=True,
                header_template="<div></div>",
                footer_template=FOOTER,
            )
        finally:
            browser.close()
    return path
