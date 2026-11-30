"""
Build the single file you paste into Wix.

Wix's Embed Code box cannot load separate CSS, JS or image files, so this
script reads a page's readable source and packs everything into one HTML file.

Usage (run from the repo root):
    python3 tools/build.py neurotoxin

Result: dist/neurotoxin-main.html  (paste that into Wix)
Needs:  pip install pillow
"""
import base64
import io
import re
import sys
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
MAX_IMAGE_WIDTH = 1100   # keeps the file small enough to paste
JPEG_QUALITY = 70

PAGES = {"neurotoxin": "neurotoxin-main.html", "fillers": "dermal-fillers.html"}


def image_to_data_uri(path: Path) -> str:
    """Shrink an image and return it as a data: URI."""
    img = Image.open(path).convert("RGB")
    if img.width > MAX_IMAGE_WIDTH:
        ratio = MAX_IMAGE_WIDTH / img.width
        img = img.resize((MAX_IMAGE_WIDTH, int(img.height * ratio)))
    buffer = io.BytesIO()
    img.save(buffer, "JPEG", quality=JPEG_QUALITY, optimize=True)
    return "data:image/jpeg;base64," + base64.b64encode(buffer.getvalue()).decode()


def inline_images(css: str, css_dir: Path) -> str:
    """Replace url(path/to/image.jpg) in the CSS with embedded images."""
    def swap(match):
        target = (css_dir / match.group(1)).resolve()
        return f"url({image_to_data_uri(target)})"
    return re.sub(r"url\(([^)]+\.(?:jpg|jpeg|png))\)", swap, css)


def build(page: str) -> Path:
    source_dir = ROOT / "src" / page
    html = (source_dir / "index.html").read_text(encoding="utf-8")

    # <link rel="stylesheet" href="..."> -> <style>...</style>
    def swap_css(match):
        css_path = (source_dir / match.group(1)).resolve()
        css = inline_images(css_path.read_text(encoding="utf-8"), css_path.parent)
        return f"<style>\n{css}\n</style>"
    html = re.sub(r'<link rel="stylesheet" href="([^"]+)">', swap_css, html)

    # <script src="..."></script> -> <script>...</script>
    def swap_js(match):
        js_path = (source_dir / match.group(1)).resolve()
        return f"<script>\n{js_path.read_text(encoding='utf-8')}\n</script>"
    html = re.sub(r'<script src="([^"]+)"></script>', swap_js, html)

    out_dir = ROOT / "dist"
    out_dir.mkdir(exist_ok=True)
    out_file = out_dir / PAGES[page]
    out_file.write_text(html, encoding="utf-8")
    return out_file


if __name__ == "__main__":
    name = sys.argv[1] if len(sys.argv) > 1 else "neurotoxin"
    result = build(name)
    print(f"Built {result.relative_to(ROOT)} ({result.stat().st_size // 1024} KB)")
