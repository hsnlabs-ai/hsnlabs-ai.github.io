#!/usr/bin/env python3
"""
Gera imagens Open Graph 1200x630 minimalistas de alto contraste (legiveis em 300px no WhatsApp)
seguindo rigorosamente o BRAND.md da hsnlabs (zero pills, zero chips, zero fake HTML cards,
simbolo em border-radius: 0) e desacopladas de campos volateis da vaga.
"""
import hashlib
import html
import json
import subprocess
import sys
from pathlib import Path

try:
    from PIL import Image
except ImportError:
    Image = None

SITE_DIR = Path("/Users/hugosoares/site_hsn_labs")
OG_VAGAS_DIR = SITE_DIR / "assets" / "images" / "og" / "vagas"
TEMP_DIR = Path("/Users/hugosoares/.hermes/cache/scratch")
CACHE_DIR = Path("/Users/hugosoares/.hermes/cache/vagas_semanais")
OG_CACHE_FILE = CACHE_DIR / "og_render_cache.json"
TEMP_DIR.mkdir(parents=True, exist_ok=True)
CACHE_DIR.mkdir(parents=True, exist_ok=True)
CHROME_BIN = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
TEMPLATE_VERSION = "v3-square-safe-1200x630"

sys.path.insert(0, str(SITE_DIR / "scripts"))
from update_og import get_embedded_font_css  # noqa: E402


def _split_headline_lines(title: str):
    """Divide manchete curta em linha principal (#14181F) + destaque (#0284c7)."""
    if " · " in title:
        left, right = title.split(" · ", 1)
        return left.strip(), right.strip()
    if ": " in title:
        left, right = title.split(": ", 1)
        return left.strip(), right.strip()
    words = title.split()
    if len(words) >= 3:
        mid = len(words) // 2
        return " ".join(words[:mid]), " ".join(words[mid:])
    return title.strip(), ""


def _file_sha256(path: Path) -> str:
    if not path.exists():
        return "missing"
    return hashlib.sha256(path.read_bytes()).hexdigest()[:16]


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
        "--default-background-color=F8F9F6",
        "--hide-scrollbars",
        f"file://{temp_html}",
    ]
    subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    # Mantem abaixo de ~150 KB (limite seguro para WhatsApp/iMessage < 300 KB) com tipografia nitida
    if Image is not None and output_path.exists():
        im = Image.open(output_path).convert("RGB")
        pal = im.quantize(colors=256, method=Image.Quantize.FASTOCTREE)
        pal.save(output_path, format="PNG", optimize=True)


def _editorial_template(
    *,
    lang: str,
    font_css_path: Path,
    left_logo_uri: str,
    left_label: str,
    is_hsn_primary: bool,
    hsn_symbol_uri: str,
    headline: str,
    context_line: str,
    footer_domain: str,
):
    line1, line2 = _split_headline_lines(headline)
    longest_line = max(len(line1), len(line2))
    if longest_line <= 14:
        title_px = 54
    elif longest_line <= 19:
        title_px = 46
    elif longest_line <= 25:
        title_px = 39
    else:
        title_px = 33

    right_brand_html = (
        ""
        if is_hsn_primary
        else f"""
      <div class="hsn-mark">
        <img src="{hsn_symbol_uri}" alt="">
        <span>hsnlabs</span>
      </div>"""
    )

    left_logo_class = "brand-logo hsn-square" if is_hsn_primary else "brand-logo company-square"
    line2_html = f'<span class="line-accent">{html.escape(line2)}</span>' if line2 else ""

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
    background-color: #F8F9F6;
    color: #14181F;
    font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
    display: flex;
    justify-content: center;
    align-items: stretch;
    overflow: hidden;
    border: 1px solid rgba(20, 24, 31, 0.08);
  }}
  /* Mantem 100% do conteudo dentro do quadrado central 560x630 para nao cortar em miniaturas 1:1 do WhatsApp Desktop */
  .safe-square {{
    width: 560px;
    height: 630px;
    padding: 52px 0;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
  }}
  .top-bar {{
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 14px;
  }}
  .identity {{
    display: flex;
    align-items: center;
    gap: 14px;
    min-width: 0;
  }}
  .brand-logo {{
    width: 56px;
    height: 56px;
    object-fit: contain;
    flex-shrink: 0;
  }}
  .brand-logo.hsn-square {{
    border-radius: 0;
    background: #52B4FD;
    border: 1.5px solid #14181F;
  }}
  .brand-logo.company-square {{
    border-radius: 10px;
    background: #FFFFFF;
    border: 1px solid rgba(20, 24, 31, 0.14);
  }}
  .company-name {{
    font-family: 'Plus Jakarta Sans', sans-serif;
    font-size: 26px;
    font-weight: 700;
    letter-spacing: -0.025em;
    color: #14181F;
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
  }}
  .hsn-mark {{
    display: inline-flex;
    align-items: center;
    gap: 8px;
    flex-shrink: 0;
  }}
  .hsn-mark img {{
    width: 28px;
    height: 28px;
    border-radius: 0;
    border: 1.25px solid #14181F;
  }}
  .hsn-mark span {{
    font-family: 'Plus Jakarta Sans', sans-serif;
    font-size: 20px;
    font-weight: 700;
    letter-spacing: -0.02em;
    color: #14181F;
  }}
  .hero-block {{
    display: flex;
    flex-direction: column;
    justify-content: center;
    margin: 4px 0;
  }}
  h1 {{
    font-family: 'Plus Jakarta Sans', sans-serif;
    font-size: {title_px}px;
    font-weight: 700;
    line-height: 1.1;
    letter-spacing: -0.03em;
    color: #14181F;
    display: flex;
    flex-direction: column;
    gap: 6px;
    word-wrap: break-word;
  }}
  .line-main {{
    color: #14181F;
  }}
  .line-accent {{
    color: #0284c7;
  }}
  .bottom-bar {{
    display: flex;
    align-items: baseline;
    justify-content: space-between;
    gap: 14px;
    border-top: 1.5px solid #CBD5E1;
    padding-top: 20px;
  }}
  .context-line {{
    font-family: 'Inter', sans-serif;
    font-size: 21px;
    font-weight: 500;
    letter-spacing: -0.01em;
    color: #526071;
  }}
  .domain-stamp {{
    font-family: 'JetBrains Mono', monospace;
    font-size: 16px;
    font-weight: 500;
    color: #526071;
    white-space: nowrap;
  }}
</style>
</head>
<body>
  <div class="safe-square">
    <div class="top-bar">
      <div class="identity">
        <img src="{left_logo_uri}" alt="" class="{left_logo_class}">
        <span class="company-name">{html.escape(left_label)}</span>
      </div>{right_brand_html}
    </div>
    <div class="hero-block">
      <h1><span class="line-main">{html.escape(line1)}</span>{line2_html}</h1>
    </div>
    <div class="bottom-bar">
      <span class="context-line">{html.escape(context_line)}</span>
      <span class="domain-stamp">{html.escape(footer_domain)}</span>
    </div>
  </div>
</body>
</html>"""


def _default_context(job: dict, lang: str) -> str:
    if lang == "pt":
        if job.get("og_context_pt"):
            return job["og_context_pt"]
        if job.get("is_remote"):
            return "Remoto Global · Dólar" if job.get("location_country") == "GLOBAL" else "Brasil · 100% Remoto"
        return f"{job.get('location_city', 'Brasil')} · Híbrido"
    if job.get("og_context_en"):
        return job["og_context_en"]
    if job.get("is_remote"):
        return "Remote Global · USD" if job.get("location_country") == "GLOBAL" else "Brazil · 100% Remote"
    return f"{job.get('location_city', 'Brazil')} · Hybrid"


def build_all_vagas_og_images(data: dict, *, force: bool = False):
    OG_VAGAS_DIR.mkdir(parents=True, exist_ok=True)
    font_css = get_embedded_font_css()
    hsn_symbol_path = SITE_DIR / "assets" / "brand" / "symbol" / "symbol-square-clean.png"
    hsn_symbol_uri = f"file://{hsn_symbol_path}"
    hsn_symbol_sha = _file_sha256(hsn_symbol_path)

    prev_cache = {}
    if OG_CACHE_FILE.exists() and not force:
        try:
            prev_cache = json.loads(OG_CACHE_FILE.read_text(encoding="utf-8"))
        except Exception:
            prev_cache = {}
    next_cache = {}

    specs = [
        {
            "filename": "og-vagas-pt.png",
            "lang": "pt-BR",
            "left_logo_uri": hsn_symbol_uri,
            "logo_sha": hsn_symbol_sha,
            "left_label": "hsnlabs",
            "is_hsn_primary": True,
            "headline": "Vagas da Semana · Agentic AI",
            "context_line": "Brasil e Remoto em Dólar",
            "footer_domain": "hsnlabs.ai/vagas",
        },
        {
            "filename": "og-careers-en.png",
            "lang": "en",
            "left_logo_uri": hsn_symbol_uri,
            "logo_sha": hsn_symbol_sha,
            "left_label": "hsnlabs",
            "is_hsn_primary": True,
            "headline": "Jobs of the Week · Agentic AI",
            "context_line": "Brazil & Global USD Remote",
            "footer_domain": "hsnlabs.ai/en/careers",
        },
        {
            "filename": "og-banco-talentos-pt.png",
            "lang": "pt-BR",
            "left_logo_uri": hsn_symbol_uri,
            "logo_sha": hsn_symbol_sha,
            "left_label": "hsnlabs",
            "is_hsn_primary": True,
            "headline": "Banco de Talentos · Engenharia de IA",
            "context_line": "Cadastro Contínuo · Júnior a Staff",
            "footer_domain": "hsnlabs.ai/vagas",
        },
        {
            "filename": "og-talent-pool-en.png",
            "lang": "en",
            "left_logo_uri": hsn_symbol_uri,
            "logo_sha": hsn_symbol_sha,
            "left_label": "hsnlabs",
            "is_hsn_primary": True,
            "headline": "Talent Pool · AI Engineering",
            "context_line": "Continuous Registry · Junior to Staff",
            "footer_domain": "hsnlabs.ai/en/careers",
        },
        {
            "filename": "og-estagio-ia-pt.png",
            "lang": "pt-BR",
            "left_logo_uri": hsn_symbol_uri,
            "logo_sha": hsn_symbol_sha,
            "left_label": "hsnlabs",
            "is_hsn_primary": True,
            "headline": "Banco de Talentos · Estágio em IA",
            "context_line": "100% Remoto · Brasil",
            "footer_domain": "hsnlabs.ai/vagas",
        },
        {
            "filename": "og-intern-pool-en.png",
            "lang": "en",
            "left_logo_uri": hsn_symbol_uri,
            "logo_sha": hsn_symbol_sha,
            "left_label": "hsnlabs",
            "is_hsn_primary": True,
            "headline": "Talent Pool · AI Internship",
            "context_line": "100% Remote · Brazil",
            "footer_domain": "hsnlabs.ai/en/careers",
        },
    ]

    all_jobs = list(data["jobs"])
    for w in data.get("archived_weeks", []):
        all_jobs.extend(w.get("jobs", []))

    for job in all_jobs:
        slug = job["slug"]
        logo_path = SITE_DIR / job["logo"].lstrip("/")
        logo_uri = f"file://{logo_path}"
        logo_sha = _file_sha256(logo_path)

        specs.append({
            "filename": f"{slug}-pt.png",
            "lang": "pt-BR",
            "left_logo_uri": logo_uri,
            "logo_sha": logo_sha,
            "left_label": job["company_short"],
            "is_hsn_primary": False,
            "headline": job.get("og_title_pt") or job["title_pt"],
            "context_line": _default_context(job, "pt"),
            "footer_domain": "hsnlabs.ai/vagas",
        })
        specs.append({
            "filename": f"{slug}-en.png",
            "lang": "en",
            "left_logo_uri": logo_uri,
            "logo_sha": logo_sha,
            "left_label": job["company_short"],
            "is_hsn_primary": False,
            "headline": job.get("og_title_en") or job["title_en"],
            "context_line": _default_context(job, "en"),
            "footer_domain": "hsnlabs.ai/en/careers",
        })

    rendered_count = 0
    reused_count = 0
    keep_files = set()

    for spec in specs:
        fname = spec["filename"]
        keep_files.add(fname)
        out_path = OG_VAGAS_DIR / fname
        sig_payload = json.dumps({
            "v": TEMPLATE_VERSION,
            "lang": spec["lang"],
            "left_label": spec["left_label"],
            "logo_sha": spec["logo_sha"],
            "is_hsn": spec["is_hsn_primary"],
            "headline": spec["headline"],
            "context": spec["context_line"],
            "footer": spec["footer_domain"],
        }, sort_keys=True)
        sig = hashlib.sha256(sig_payload.encode()).hexdigest()[:20]
        next_cache[fname] = sig

        if not force and out_path.exists() and prev_cache.get(fname) == sig:
            reused_count += 1
            continue

        html_str = _editorial_template(
            lang=spec["lang"],
            font_css_path=font_css,
            left_logo_uri=spec["left_logo_uri"],
            left_label=spec["left_label"],
            is_hsn_primary=spec["is_hsn_primary"],
            hsn_symbol_uri=hsn_symbol_uri,
            headline=spec["headline"],
            context_line=spec["context_line"],
            footer_domain=spec["footer_domain"],
        )
        _render_png(html_str, out_path, fname.replace(".png", ""))
        rendered_count += 1

    for existing in OG_VAGAS_DIR.glob("*.png"):
        if existing.name not in keep_files:
            existing.unlink()

    OG_CACHE_FILE.write_text(json.dumps(next_cache, indent=2, sort_keys=True), encoding="utf-8")
    max_kb = max((p.stat().st_size / 1024.0 for p in OG_VAGAS_DIR.glob("*.png")), default=0.0)
    print(f"OG Builder: {rendered_count} geradas, {reused_count} reutilizadas (cache), max={max_kb:.1f} KB")
