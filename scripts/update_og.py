#!/usr/bin/env python3
"""
Dynamic Open Graph & Repository Banner Generator for hsnlabs (hsnlabs.ai)
Generates unified Paper Wireframe UI 1200x630 Open Graph cards and 1280x640 GitHub repository banners:
- Matte #F3F4F1 canvas, #FFFFFF sheet with 20px #CBD5E1 dotted drafting grid
- 1.5px solid #14181F structural border, 10px panel radius
- 0px official square emblem (#52B4FD, 1.5px solid #14181F)
- Plus Jakarta Sans 700 display title + #0284c7 accent + Inter subtitle
"""

import base64
import re
import shutil
import subprocess
import urllib.request
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
BLOG_DIR = ROOT_DIR.parent / "blog_hsn_labs"
INDEX_PT = ROOT_DIR / "index.html"
INDEX_EN = ROOT_DIR / "en" / "index.html"
OG_EN_OUTPUT = ROOT_DIR / "assets" / "brand" / "og-image.png"
OG_PT_OUTPUT = ROOT_DIR / "assets" / "brand" / "og-image-pt.png"
TEMP_DIR = Path("/Users/hugosoares/.hermes/cache/scratch")
TEMP_DIR.mkdir(parents=True, exist_ok=True)


def get_embedded_font_css() -> Path:
    css_path = TEMP_DIR / "embedded_paper_fonts.css"
    if css_path.exists() and css_path.stat().st_size > 10000:
        return css_path

    headers = {
        "User-Agent": (
            "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
            "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36"
        )
    }
    css_url = (
        "https://fonts.googleapis.com/css2?"
        "family=Plus+Jakarta+Sans:wght@600;700&family=Inter:wght@400;500;600&family=JetBrains+Mono:wght@500;600&display=swap"
    )
    req = urllib.request.Request(css_url, headers=headers)
    css_text = urllib.request.urlopen(req).read().decode("utf-8")

    def inline_url(match):
        url = match.group(1).strip("'\"")
        font_bytes = urllib.request.urlopen(urllib.request.Request(url, headers=headers)).read()
        b64 = base64.b64encode(font_bytes).decode("utf-8")
        return f"url('data:font/woff2;base64,{b64}')"

    embedded = re.sub(r"url\((https://[^)]+)\)", inline_url, css_text)
    css_path.write_text(embedded, encoding="utf-8")
    return css_path


def extract_hero_data(html_path: Path, lang: str):
    content = html_path.read_text(encoding="utf-8")
    m_h1 = re.search(r'<h1 class="display-hero">\s*(.*?)\s*</h1>', content, re.DOTALL)
    if m_h1:
        raw_h1 = m_h1.group(1).strip()
        m_span = re.search(r'^(.*?)<span[^>]*>(.*?)</span>(.*)$', raw_h1, re.DOTALL)
        if m_span:
            raw_lead = re.sub(r'<br\s*/?>', ' __BR__ ', m_span.group(1), flags=re.IGNORECASE)
            lead = " ".join(raw_lead.split()).replace(' __BR__ ', '<br>').replace('__BR__', '<br>')
            accent = " ".join(m_span.group(2).split())
        else:
            lead = " ".join(re.sub(r'<[^>]+>', '', raw_h1).split())
            accent = ""
    else:
        if lang == "pt":
            lead, accent = "Adoção e Governança<br>de", "Agentic AI."
        else:
            lead, accent = "Agentic AI Adoption<br>", "&amp; Governance."

    return {
        "lang": "pt-BR" if lang == "pt" else "en",
        "lead": lead,
        "accent": accent,
    }


def build_paper_card_html(
    *,
    lang: str,
    lead: str,
    accent: str,
    subtitle: str = "",
    emblem_rel: str = "elements/origami-carp-clean.png",
    width: int = 1200,
    height: int = 630,
    title_size: int = 68,
    centered_emblem: bool = True,
) -> str:
    emblem_path = f"file://{ROOT_DIR}/assets/brand/{emblem_rel}"
    font_css_path = get_embedded_font_css()

    if centered_emblem:
        emblem_css = """
          width: 60px;
          height: 60px;
          top: 7px;
          right: 7px;
        """
        if "symbol/" in emblem_rel:
            emblem_css = """
              width: 104px;
              height: 104px;
              top: 0;
              left: 0;
              object-fit: cover;
            """
        elif "carp" not in emblem_rel:
            emblem_css = """
              width: 72px;
              height: 72px;
              top: 50%;
              left: 50%;
              transform: translate(-50%, -50%);
            """
    else:
        emblem_css = """
          width: 60px;
          height: 60px;
          top: 7px;
          right: 7px;
        """

    subtitle_html = f'<p class="subtitle">{subtitle}</p>' if subtitle else ""
    margin_bottom_box = "26px" if subtitle else "34px"

    return f"""<!DOCTYPE html>
<html lang="{lang}">
<head>
<meta charset="UTF-8">
<link rel="stylesheet" href="file://{font_css_path}">
<style>
  * {{
    box-sizing: border-box;
    margin: 0;
    padding: 0;
    -webkit-font-smoothing: antialiased;
  }}

  body {{
    width: {width}px;
    height: {height}px;
    background-color: #F3F4F1;
    position: relative;
    overflow: hidden;
    font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    text-align: center;
    padding: 36px;
  }}

  .paper-sheet {{
    width: 100%;
    height: 100%;
    background-color: #FFFFFF;
    background-image: radial-gradient(#CBD5E1 1.15px, transparent 1.15px);
    background-size: 20px 20px;
    border: 1.5px solid #14181F;
    border-radius: 10px;
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    padding: 0 72px;
    position: relative;
  }}

  .brand-symbol-box {{
    width: 104px;
    height: 104px;
    border-radius: 0;
    margin: 0 auto {margin_bottom_box} auto;
    background: #52B4FD;
    border: 1.5px solid #14181F;
    position: relative;
    overflow: hidden;
    flex-shrink: 0;
  }}

  .symbol-emblem {{
    position: absolute;
    {emblem_css}
    object-fit: contain;
    z-index: 2;
  }}

  .display-hero {{
    font-family: 'Plus Jakarta Sans', 'Inter', sans-serif;
    font-size: {title_size}px;
    font-weight: 700;
    letter-spacing: -0.03em;
    line-height: 1.14;
    color: #14181F;
    max-width: 1020px;
  }}

  .display-hero .accent {{
    color: #0284c7;
    font-weight: 700;
  }}

  .subtitle {{
    margin-top: 18px;
    font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
    font-size: 23px;
    font-weight: 500;
    line-height: 1.45;
    color: #475569;
    max-width: 820px;
  }}
</style>
</head>
<body>
  <div class="paper-sheet">
    <div class="brand-symbol-box">
      <img src="{emblem_path}" alt="hsnlabs" class="symbol-emblem">
    </div>

    <h1 class="display-hero">
      {lead} <span class="accent">{accent}</span>
    </h1>
    {subtitle_html}
  </div>
</body>
</html>
"""


def render_png(html: str, output_path: Path, slug: str, width: int = 1200, height: int = 630):
    temp_html = TEMP_DIR / f"hsn_og_{slug}.html"
    temp_html.write_text(html, encoding="utf-8")
    output_path.parent.mkdir(parents=True, exist_ok=True)

    cmd = [
        "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
        "--headless",
        "--disable-gpu",
        f"--screenshot={output_path}",
        f"--window-size={width},{height}",
        "--default-background-color=F3F4F1",
        "--hide-scrollbars",
        f"file://{temp_html}",
    ]
    subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    print(f"Generated {output_path} ({output_path.stat().st_size} bytes)")


def main():
    # 1. Core Home / Blog OG cards
    for html_src, lang, out in [
        (INDEX_EN, "en", OG_EN_OUTPUT),
        (INDEX_PT, "pt", OG_PT_OUTPUT),
    ]:
        if html_src.exists():
            data = extract_hero_data(html_src, lang)
            card_size = 56 if "<br>" in data["lead"] else 68
            html = build_paper_card_html(lang=data["lang"], lead=data["lead"], accent=data["accent"], title_size=card_size)
            render_png(html, out, f"home_{lang}")

    # 2. Secondary Site OG Cards (1200x630)
    secondary_cards = [
        ("og-master-en.png", "en", "hsnlabs", "Agentic AI.", "Enterprise Agentic Architecture, ontologies, governance, and systems in production.", "elements/origami-carp-clean.png", 64),
        ("og-master-pt.png", "pt-BR", "hsnlabs", "Agentic AI.", "Arquitetura corporativa de Agentic AI, ontologias, governança e sistemas em produção.", "elements/origami-carp-clean.png", 64),
        ("og-products.png", "en", "Products &", "Platforms", "Proprietary systems and open infrastructure for observability and governance in production.", "elements/origami-carp-clean.png", 60),
        ("og-products-pt.png", "pt-BR", "Produtos &", "Plataformas", "Sistemas proprietários e infraestrutura aberta para observabilidade e governança em produção.", "elements/origami-carp-clean.png", 60),
        ("og-agents-swarm.png", "en", "Agents", "Swarm", "Biomimetic hive for black-box conversational observability and production audit.", "elements/origami-bee-clean.png", 62),
        ("og-agents-swarm-pt.png", "pt-BR", "Agents", "Swarm", "Governança de superfície para agentes de IA no WhatsApp e na Web com auditoria caixa-preta.", "elements/origami-bee-clean.png", 62),
        ("og-agent-analyzer.png", "en", "Agent", "Analyzer", "Single-probe black-box conversational agent topology mapper for WhatsApp & LangGraph.", "elements/origami-analyzer-clean.png", 62),
        ("og-agent-analyzer-pt.png", "pt-BR", "Agent", "Analyzer", "Mapeador de topologia caixa-preta para agentes conversacionais no WhatsApp e LangGraph.", "elements/origami-analyzer-clean.png", 62),
        ("og-honeycomb-protocol.png", "en", "Honeycomb", "Protocol", "Stigmergic agent coordination, typed graph envelopes, and SQLite WAL idempotency.", "elements/origami-honeycomb-clean.png", 60),
        ("og-honeycomb-protocol-pt.png", "pt-BR", "Honeycomb", "Protocol", "Coordenação estigmérgica de agentes, envelopes tipados e idempotência em SQLite WAL.", "elements/origami-honeycomb-clean.png", 60),
        ("og-stigmergy-mesh.png", "en", "Stigmergy", "Mesh", "Biomimetic indirect coordination and collective immune memory for multi-agent swarms.", "elements/origami-stigmergy-clean.png", 62),
        ("og-stigmergy-mesh-pt.png", "pt-BR", "Stigmergy", "Mesh", "Coordenação indireta biomimética e memória imune coletiva para enxames multiagente.", "elements/origami-stigmergy-clean.png", 62),
        ("og-swarm-self-healing.png", "en", "Swarm", "Self-Healing", "Deterministic homeostasis, sub-5s hot failover, and circuit breakers for AI swarms.", "elements/origami-self-healing-clean.png", 58),
        ("og-swarm-self-healing-pt.png", "pt-BR", "Swarm", "Self-Healing", "Homeostase determinística, failover abaixo de 5s e disjuntores para enxames de IA.", "elements/origami-self-healing-clean.png", 58),
        ("og-leveson.png", "en", "Leve", "son", "Governance and intelligence suite linking every agentic workflow to its business owner.", "symbol/symbol-leveson-square-clean.png", 68),
        ("og-leveson-pt.png", "pt-BR", "Leve", "son", "Suíte de governança e inteligência ligando cada fluxo agêntico ao seu dono no negócio.", "symbol/symbol-leveson-square-clean.png", 68),
    ]
    for filename, lang, lead, accent, subtitle, emblem, size in secondary_cards:
        html = build_paper_card_html(
            lang=lang,
            lead=lead,
            accent=accent,
            subtitle=subtitle,
            emblem_rel=emblem,
            width=1200,
            height=630,
            title_size=size,
        )
        if lead == "Leve":
            html = html.replace("Leve <span class=\"accent\">son</span>", "Leve<span class=\"accent\">son</span>")
        render_png(html, ROOT_DIR / "assets" / "brand" / filename, filename.replace(".png", ""))

    # 3. GitHub Repository Banners (1280x640)
    repo_banners = [
        (Path("/Users/hugosoares/GitHub/leveson/assets/banner.png"), "en", "Leve", "son", "Human homologation and compliance plane for mission-critical AI agents.", "elements/origami-carp-clean.png", 68),
        (Path("/Users/hugosoares/GitHub/swarm2audit/assets/banner.png"), "en", "Agents", "Swarm", "Autonomous Agents Swarm for surface agentic-observability and behavioral diagnosis.", "elements/origami-bee-clean.png", 66),
        (Path("/Users/hugosoares/Apps/agents-swarm-playground/assets/banner.png"), "en", "Agents", "Swarm", "Autonomous Agents Swarm for surface agentic-observability and behavioral diagnosis.", "elements/origami-bee-clean.png", 66),
        (Path("/Users/hugosoares/GitHub/agent-analyzer/assets/banner.png"), "en", "Agent", "Analyzer", "Single-probe black-box conversational agent topology mapper for WhatsApp & LangGraph.", "elements/origami-analyzer-clean.png", 64),
        (Path("/Users/hugosoares/GitHub/honeycomb-protocol/assets/banner.png"), "en", "Honeycomb", "Protocol", "Stigmergic coordination, typed graph envelopes, and SQLite WAL atomic idempotency.", "elements/origami-honeycomb-clean.png", 62),
        (Path("/Users/hugosoares/GitHub/stigmergy-mesh/assets/banner.png"), "en", "Stigmergy", "Mesh", "Biomimetic indirect coordination and collective immune memory for multi-agent systems.", "elements/origami-stigmergy-clean.png", 64),
        (Path("/Users/hugosoares/GitHub/swarm-self-healing/assets/banner.png"), "en", "Swarm", "Self-Healing", "Deterministic homeostasis, sub-5s hot failover, and circuit breakers for AI swarms.", "elements/origami-self-healing-clean.png", 60),
    ]
    for dest, lang, lead, accent, subtitle, emblem, size in repo_banners:
        if dest.parent.exists():
            # Keep Leveson continuous wordmark if desired (no space before 'son')
            lead_html = lead if lead != "Leve" else "Leve"
            html = build_paper_card_html(
                lang=lang,
                lead=lead_html,
                accent=accent,
                subtitle=subtitle,
                emblem_rel=emblem,
                width=1280,
                height=640,
                title_size=size,
            )
            if lead == "Leve":
                html = html.replace("Leve <span class=\"accent\">son</span>", "Leve<span class=\"accent\">son</span>")
            render_png(html, dest, f"repo_{dest.parent.parent.name}", width=1280, height=640)

    # 4. Sync to blog
    blog_brand_dir = BLOG_DIR / "docs" / "assets" / "brand"
    if blog_brand_dir.exists():
        shutil.copy2(OG_EN_OUTPUT, blog_brand_dir / "og-image.png")
        if OG_PT_OUTPUT.exists():
            shutil.copy2(OG_PT_OUTPUT, blog_brand_dir / "og-image-pt.png")
        print(f"Synchronized OG images to {blog_brand_dir}")


if __name__ == "__main__":
    main()
