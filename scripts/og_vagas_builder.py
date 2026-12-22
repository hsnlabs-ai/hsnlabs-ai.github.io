#!/usr/bin/env python3
"""
Gera imagens Open Graph 1200x630 dedicadas no padrão Paper Wireframe UI
para /vagas/, /en/careers/, Banco de Talentos e cada vaga semanal em
/assets/images/og/vagas/.
"""
import html
import sys
from pathlib import Path
import subprocess

SITE_DIR = Path("/Users/hugosoares/site_hsn_labs")
OG_VAGAS_DIR = SITE_DIR / "assets" / "images" / "og" / "vagas"
TEMP_DIR = Path("/Users/hugosoares/.hermes/cache/scratch")
TEMP_DIR.mkdir(parents=True, exist_ok=True)
CHROME_BIN = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"

# Reaproveita cache oficial de fontes embutidas de update_og.py
sys.path.insert(0, str(SITE_DIR / "scripts"))
from update_og import get_embedded_font_css  # noqa: E402


def _split_accent(title: str):
    if " · " in title:
        left, right = title.split(" · ", 1)
        return f"{html.escape(left)} ·", html.escape(right)
    if ": " in title:
        left, right = title.split(": ", 1)
        return f"{html.escape(left)}:", html.escape(right)
    words = title.split()
    if len(words) >= 3:
        return html.escape(" ".join(words[:-2])), html.escape(" ".join(words[-2:]))
    return html.escape(title), ""


def _render_png(html_str: str, output_path: Path, slug: str):
    temp_html = TEMP_DIR / f"og_vagas_{slug}.html"
    temp_html.write_text(html_str, encoding="utf-8")
    output_path.parent.mkdir(parents=True, exist_ok=True)

    cmd = [
        CHROME_BIN,
        "--headless",
        "--disable-gpu",
        f"--screenshot={output_path}",
        "--window-size=1200,630",
        "--default-background-color=F3F4F1",
        "--hide-scrollbars",
        f"file://{temp_html}",
    ]
    subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


def _card_template(
    *,
    lang: str,
    font_css_path: Path,
    left_logo_uri: str,
    left_label: str,
    right_badge: str,
    hsn_symbol_uri: str,
    title: str,
    subtitle: str,
    chips: list,
    footer_right: str,
    left_logo_bg: str = "#FFFFFF",
):
    lead, accent = _split_accent(title)
    title_len = len(title)
    title_px = 58 if title_len <= 28 else (50 if title_len <= 42 else 44)
    chips_html = "".join(
        f'<span class="chip">{html.escape(c)}</span>' for c in chips[:4]
    )
    accent_span = f' <span class="accent">{accent}</span>' if accent else ""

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
    width: 1200px;
    height: 630px;
    background-color: #F3F4F1;
    font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
    padding: 32px;
    overflow: hidden;
  }}
  .paper-sheet {{
    width: 100%;
    height: 100%;
    background-color: #FFFFFF;
    background-image: radial-gradient(#CBD5E1 1.25px, transparent 1.25px);
    background-size: 20px 20px;
    border: 1.75px solid #14181F;
    border-radius: 12px;
    padding: 46px 56px;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
  }}
  .top-row {{
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 20px;
  }}
  .company-wrap {{
    display: flex;
    align-items: center;
    gap: 18px;
  }}
  .company-logo {{
    width: 72px;
    height: 72px;
    border: 1.5px solid #14181F;
    border-radius: 10px;
    background: {left_logo_bg};
    object-fit: contain;
    flex-shrink: 0;
  }}
  .company-name {{
    font-family: 'Plus Jakarta Sans', sans-serif;
    font-size: 30px;
    font-weight: 700;
    color: #14181F;
    letter-spacing: -0.02em;
  }}
  .hsn-pill {{
    display: inline-flex;
    align-items: center;
    gap: 10px;
    background: #F8F9F6;
    border: 1.5px solid #14181F;
    border-radius: 8px;
    padding: 10px 16px;
    font-family: 'JetBrains Mono', monospace;
    font-size: 16px;
    font-weight: 600;
    color: #14181F;
    text-transform: uppercase;
    letter-spacing: 0.04em;
  }}
  .hsn-pill img {{
    width: 24px;
    height: 24px;
    border-radius: 4px;
    border: 1px solid #14181F;
  }}
  .center-wrap {{
    display: flex;
    flex-direction: column;
    gap: 16px;
    margin: 8px 0;
  }}
  h1 {{
    font-family: 'Plus Jakarta Sans', sans-serif;
    font-size: {title_px}px;
    font-weight: 700;
    line-height: 1.12;
    letter-spacing: -0.03em;
    color: #14181F;
  }}
  h1 .accent {{
    color: #0284c7;
  }}
  .subtitle {{
    font-family: 'Inter', sans-serif;
    font-size: 25px;
    font-weight: 500;
    line-height: 1.38;
    color: #334155;
    max-width: 1000px;
  }}
  .bottom-row {{
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 20px;
    border-top: 1.25px solid #E2E8F0;
    padding-top: 22px;
  }}
  .chips {{
    display: flex;
    flex-wrap: wrap;
    gap: 10px;
  }}
  .chip {{
    font-family: 'JetBrains Mono', monospace;
    font-size: 17px;
    font-weight: 600;
    color: #14181F;
    background: #F8F9F6;
    border: 1.25px solid #14181F;
    border-radius: 7px;
    padding: 7px 14px;
  }}
  .date-stamp {{
    font-family: 'JetBrains Mono', monospace;
    font-size: 17px;
    font-weight: 600;
    color: #64748B;
    white-space: nowrap;
  }}
</style>
</head>
<body>
  <div class="paper-sheet">
    <div class="top-row">
      <div class="company-wrap">
        <img src="{left_logo_uri}" alt="" class="company-logo">
        <span class="company-name">{html.escape(left_label)}</span>
      </div>
      <div class="hsn-pill">
        <img src="{hsn_symbol_uri}" alt="">
        <span>{html.escape(right_badge)}</span>
      </div>
    </div>
    <div class="center-wrap">
      <h1>{lead}{accent_span}</h1>
      <p class="subtitle">{html.escape(subtitle)}</p>
    </div>
    <div class="bottom-row">
      <div class="chips">{chips_html}</div>
      <div class="date-stamp">{html.escape(footer_right)}</div>
    </div>
  </div>
</body>
</html>"""


def build_all_vagas_og_images(data: dict):
    OG_VAGAS_DIR.mkdir(parents=True, exist_ok=True)
    font_css = get_embedded_font_css()
    hsn_symbol_uri = f"file://{SITE_DIR}/assets/brand/symbol/symbol-square-clean.png"
    upd_pt = data["updated_pt"]
    upd_en = data["updated_en"]

    keep_files = set()

    static_specs = [
        {
            "filename": "og-vagas-pt.png",
            "lang": "pt-BR",
            "left_logo_uri": hsn_symbol_uri,
            "left_logo_bg": "#52B4FD",
            "left_label": "hsnlabs",
            "right_badge": "Curadoria Semanal",
            "title": "Vagas da Semana: Agentic AI",
            "subtitle": "Posições técnicas fora do radar no Brasil e em dólar + Banco de Talentos.",
            "chips": ["Python", "LangGraph", "MCP", "Evals"],
            "footer_right": f"Atualizado {upd_pt}",
        },
        {
            "filename": "og-careers-en.png",
            "lang": "en",
            "left_logo_uri": hsn_symbol_uri,
            "left_logo_bg": "#52B4FD",
            "left_label": "hsnlabs",
            "right_badge": "Weekly Curation",
            "title": "Jobs of the Week: Agentic AI",
            "subtitle": "Off-radar engineering roles in Brazil and USD + continuous Talent Pool.",
            "chips": ["Python", "LangGraph", "MCP", "Evals"],
            "footer_right": f"Updated {upd_en}",
        },
        {
            "filename": "og-banco-talentos-pt.png",
            "lang": "pt-BR",
            "left_logo_uri": hsn_symbol_uri,
            "left_logo_bg": "#52B4FD",
            "left_label": "hsnlabs",
            "right_badge": "Cadastro Contínuo",
            "title": "Banco de Talentos · Engenharia de IA",
            "subtitle": "Rede contínua de engenheiros Júnior a Sênior e FDE para projetos e indicações.",
            "chips": ["Python", "TypeScript", "LangGraph", "MCP"],
            "footer_right": "hsnlabs.ai/vagas",
        },
        {
            "filename": "og-talent-pool-en.png",
            "lang": "en",
            "left_logo_uri": hsn_symbol_uri,
            "left_logo_bg": "#52B4FD",
            "left_label": "hsnlabs",
            "right_badge": "Continuous Registry",
            "title": "Talent Pool · AI & Agent Engineering",
            "subtitle": "Ongoing registry for Junior to Senior and FDE engineers building production agents.",
            "chips": ["Python", "TypeScript", "LangGraph", "MCP"],
            "footer_right": "hsnlabs.ai/en/careers",
        },
        {
            "filename": "og-estagio-ia-pt.png",
            "lang": "pt-BR",
            "left_logo_uri": hsn_symbol_uri,
            "left_logo_bg": "#52B4FD",
            "left_label": "hsnlabs",
            "right_badge": "Banco de Estágio",
            "title": "Banco de Talentos · Estágio em IA",
            "subtitle": "Cadastro contínuo remoto para futuras turmas construindo protótipos e MCP.",
            "chips": ["Python", "Git", "MCP", "Testes"],
            "footer_right": "100% Remoto · Brasil",
        },
        {
            "filename": "og-intern-pool-en.png",
            "lang": "en",
            "left_logo_uri": hsn_symbol_uri,
            "left_logo_bg": "#52B4FD",
            "left_label": "hsnlabs",
            "right_badge": "Internship Pool",
            "title": "Talent Pool · AI Engineering Intern",
            "subtitle": "Continuous remote cohort registry building Python prototypes, MCP, and evals.",
            "chips": ["Python", "Git", "MCP", "Evals"],
            "footer_right": "100% Remote · Brazil",
        },
    ]

    for spec in static_specs:
        fname = spec.pop("filename")
        keep_files.add(fname)
        html_str = _card_template(
            font_css_path=font_css,
            hsn_symbol_uri=hsn_symbol_uri,
            **spec,
        )
        _render_png(html_str, OG_VAGAS_DIR / fname, fname.replace(".png", ""))

    for job in data["jobs"]:
        slug = job["slug"]
        logo_uri = f"file://{SITE_DIR}{job['logo']}"
        stack_chips = [s.strip() for s in job["stack_short"].split("·") if s.strip()][:4]

        for lang_key, fname, badge, pub_label, title_field, loc_field, comp_field, pub_field in [
            ("pt-BR", f"{slug}-pt.png", "hsnlabs · Vagas da Semana", f"Publicado em {job['published_pt']}", "title_pt", "loc_pt", "comp_pt", "published_pt"),
            ("en", f"{slug}-en.png", "hsnlabs · Jobs of the Week", f"Published {job['published_en']}", "title_en", "loc_en", "comp_en", "published_en"),
        ]:
            keep_files.add(fname)
            sub = f"{job[loc_field]} · {job[comp_field]}"
            html_str = _card_template(
                lang=lang_key,
                font_css_path=font_css,
                left_logo_uri=logo_uri,
                left_label=job["company_short"],
                right_badge=badge,
                hsn_symbol_uri=hsn_symbol_uri,
                title=job[title_field],
                subtitle=sub,
                chips=stack_chips,
                footer_right=pub_label,
            )
            _render_png(html_str, OG_VAGAS_DIR / fname, fname.replace(".png", ""))

    # Remove imagens obsoletas de semanas anteriores
    for existing in OG_VAGAS_DIR.glob("*.png"):
        if existing.name not in keep_files:
            existing.unlink()

    print(f"OG Builder: {len(keep_files)} imagens 1200x630 geradas em {OG_VAGAS_DIR}")
