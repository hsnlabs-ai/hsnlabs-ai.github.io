#!/usr/bin/env python3
"""
Render hsnlabs Architecture Diagram PNG & WebP (2160x1280 @ 2x retina)
Exports the canonical Paper Wireframe UI vector blueprint directly from
assets/diagrams/hsn_labs_agentic_architecture.svg into transparent retina PNG and WebP.
"""
import pathlib
from playwright.sync_api import sync_playwright
from PIL import Image

ROOT = pathlib.Path(__file__).resolve().parent.parent
SVG_PATH = ROOT / "assets" / "diagrams" / "hsn_labs_agentic_architecture.svg"
OUT_PNG = ROOT / "assets" / "diagrams" / "hsn_labs_agentic_architecture.png"
OUT_WEBP = ROOT / "assets" / "diagrams" / "hsn_labs_agentic_architecture.webp"

W, H = 2160, 1320


def render():
    svg_markup = SVG_PATH.read_text(encoding="utf-8")
    html = f"""<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=JetBrains+Mono:wght@500;600;700&family=Plus+Jakarta+Sans:wght@600;700&display=swap" rel="stylesheet">
<style>html,body{{margin:0;padding:0;background:transparent;}}</style>
</head>
<body>{svg_markup}</body>
</html>"""
    tmp = ROOT / ".cache_render_arch.html"
    tmp.write_text(html, encoding="utf-8")
    try:
        with sync_playwright() as p:
            browser = p.chromium.launch()
            page = browser.new_page(viewport={"width": W, "height": H}, device_scale_factor=1)
            page.goto(f"file://{tmp}", wait_until="networkidle")
            page.evaluate("document.fonts.ready")
            page.wait_for_timeout(450)
            svg = page.locator("svg.blueprint-svg")
            svg.screenshot(path=str(OUT_PNG), omit_background=True)
            browser.close()
    finally:
        if tmp.exists():
            tmp.unlink()

    im = Image.open(OUT_PNG)
    im.save(OUT_WEBP, "WEBP", quality=92, method=6)
    print(f"✓ PNG sincronizado: {OUT_PNG} ({im.size[0]}x{im.size[1]})")
    print(f"✓ WebP sincronizado: {OUT_WEBP} ({OUT_WEBP.stat().st_size} bytes)")


if __name__ == "__main__":
    render()
