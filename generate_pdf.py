"""Convert Q-SAND_Project_Report.md → Q-SAND_Project_Report.pdf"""

import pathlib, markdown, re
from weasyprint import HTML

BASE_DIR = pathlib.Path(__file__).parent
SRC = BASE_DIR / "Q-SAND_Project_Report.md"
DST = BASE_DIR / "Q-SAND_Project_Report.pdf"

md_text = SRC.read_text(encoding="utf-8")

html_body = markdown.markdown(
    md_text,
    extensions=["tables", "fenced_code", "codehilite", "toc"],
)

# Convert relative image paths to absolute file:// URIs for WeasyPrint
# Handles both regular paths and URL-encoded paths (spaces → %20)
def _abs_img(match):
    tag_before = match.group(1)
    src = match.group(2)
    tag_after = match.group(3)
    # Decode %20 back to spaces for filesystem lookup
    fs_path = src.replace("%20", " ")
    abs_path = (BASE_DIR / fs_path).resolve()
    # SVG: convert to PNG first (WeasyPrint handles PNG better)
    if str(abs_path).endswith(".svg"):
        png_path = abs_path.with_suffix(".png")
        if not png_path.exists():
            import cairosvg
            cairosvg.svg2png(url=str(abs_path), write_to=str(png_path), output_width=1400)
        abs_path = png_path
    return f'{tag_before}{abs_path.as_uri()}{tag_after}'

html_body = re.sub(r'(<img\s[^>]*src=["\'])([^"\']+)(["\'][^>]*>)', _abs_img, html_body)

full_html = f"""<!DOCTYPE html>
<html><head><meta charset="utf-8">
<style>
@page {{
    size: A4;
    margin: 2.2cm 2cm 2.2cm 2cm;
    @bottom-center {{ content: counter(page); font-size: 9pt; color: #666; }}
}}
body {{
    font-family: 'DejaVu Sans', 'Liberation Sans', Arial, sans-serif;
    font-size: 11pt;
    line-height: 1.55;
    color: #1a1a1a;
}}
h1 {{
    font-size: 22pt;
    color: #0D1B4B;
    border-bottom: 2.5px solid #00897B;
    padding-bottom: 8px;
    margin-top: 40px;
    page-break-after: avoid;
}}
h2 {{
    font-size: 16pt;
    color: #0D1B4B;
    border-bottom: 1.2px solid #B2DFDB;
    padding-bottom: 5px;
    margin-top: 32px;
    page-break-before: always;
    page-break-after: avoid;
}}
h3 {{
    font-size: 13pt;
    color: #37474F;
    margin-top: 22px;
    page-break-after: avoid;
}}
h4 {{ font-size: 11.5pt; color: #37474F; }}
table {{
    border-collapse: collapse;
    width: 100%;
    margin: 14px 0;
    font-size: 10pt;
    page-break-inside: avoid;
}}
th {{
    background: #0D1B4B;
    color: #fff;
    padding: 7px 10px;
    text-align: left;
    font-weight: 600;
}}
td {{
    padding: 6px 10px;
    border: 1px solid #ddd;
}}
tr:nth-child(even) td {{ background: #f7fafa; }}
code {{
    font-family: 'DejaVu Sans Mono', 'Liberation Mono', monospace;
    font-size: 9pt;
    background: #f4f4f4;
    padding: 1px 4px;
    border-radius: 3px;
}}
pre {{
    background: #f4f4f4;
    border: 1px solid #ddd;
    border-radius: 4px;
    padding: 12px 14px;
    font-size: 8.5pt;
    line-height: 1.45;
    overflow-x: auto;
    page-break-inside: avoid;
    white-space: pre-wrap;
    word-wrap: break-word;
}}
pre code {{
    background: none;
    padding: 0;
}}
blockquote {{
    border-left: 3px solid #00897B;
    padding-left: 14px;
    color: #555;
    margin: 12px 0;
}}
hr {{
    border: none;
    border-top: 1.5px solid #B2DFDB;
    margin: 28px 0;
}}
strong {{ color: #0D1B4B; }}
em {{ color: #37474F; }}
/* Image styling */
img {{
    max-width: 100%;
    height: auto;
    border: 1px solid #ddd;
    border-radius: 6px;
    margin: 10px 0;
    display: block;
    box-shadow: 0 2px 8px rgba(0,0,0,0.08);
}}
/* Figure captions (bold paragraphs before images) */
p > strong:first-child {{
    display: block;
    font-size: 10pt;
    color: #37474F;
    margin-bottom: 4px;
}}
/* Cover page styling */
body > h1:first-of-type {{
    text-align: center;
    font-size: 26pt;
    border-bottom: 3px solid #00897B;
    margin-top: 60px;
    margin-bottom: 20px;
}}
</style></head><body>
{html_body}
</body></html>"""

HTML(string=full_html, base_url=str(BASE_DIR)).write_pdf(str(DST))
print(f"✅ PDF generated: {DST}")
