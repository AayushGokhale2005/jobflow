
from typing import Optional
import bleach
import markdown
try:
    from weasyprint import HTML, CSS
except Exception:  # pragma: no cover
    HTML = CSS = None  # type: ignore

ALLOWED_TAGS = bleach.sanitizer.ALLOWED_TAGS.union({
    "p", "h1", "h2", "h3", "h4", "h5", "h6", "br", "hr", "div", "span",
    "ul", "ol", "li", "strong", "em", "blockquote", "code", "pre", "table",
    "thead", "tbody", "tr", "th", "td",
})
ALLOWED_ATTRS = {"*": ["class"], "a": ["href", "title", "rel"], "img": ["src", "alt"]}

PDF_CSS = """
@page { size: Letter; margin: 1in; }
body { font-family: Georgia, 'Times New Roman', serif; font-size: 11pt; line-height: 1.45; color: #111; }
h1, h2, h3 { font-family: Helvetica, Arial, sans-serif; color: #0f766e; margin-top: 0; }
p { margin: 0 0 0.75em; }
"""

def markdown_to_html(md_text: str) -> str:
    raw = markdown.markdown(md_text or "", extensions=["extra", "sane_lists", "smarty"])
    return bleach.clean(raw, tags=ALLOWED_TAGS, attributes=ALLOWED_ATTRS, strip=True)

def html_to_pdf(html: str, title: Optional[str] = None) -> bytes:
    if HTML is None or CSS is None:
        raise RuntimeError("WeasyPrint is not installed. Install system deps and weasyprint.")
    wrapped = f"""<!DOCTYPE html><html><head><meta charset='utf-8'><title>{title or 'Document'}</title></head>
    <body>{html}</body></html>"""
    document = HTML(string=wrapped)
    return document.write_pdf(stylesheets=[CSS(string=PDF_CSS)])

def markdown_to_pdf(md_text: str, title: Optional[str] = None) -> tuple[str, bytes]:
    html = markdown_to_html(md_text)
    return html, html_to_pdf(html, title=title)
