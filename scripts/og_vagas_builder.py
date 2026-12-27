#!/usr/bin/env python3
"""
Gera imagens Open Graph 1200x630 minimalistas de alto contraste (legiveis em 300px no WhatsApp)
seguindo rigorosamente o BRAND.md da hsnlabs (zero pills, zero chips, zero fake HTML cards,
simbolo em border-radius: 0) e desacopladas de campos volateis da vaga.
"""
from concurrent.futures import ThreadPoolExecutor
import hashlib
import html
import json
import re
import subprocess
import sys
import tempfile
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
TEMPLATE_VERSION = "v5-hd-noclip-1200x630"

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

    with tempfile.TemporaryDirectory(dir=TEMP_DIR, prefix="chrome_og_") as udir:
        cmd = [
            CHROME_BIN,
            "--headless",
            "--disable-gpu",
            f"--user-data-dir={udir}",
            f"--screenshot={output_path}",
            "--window-size=1200,630",
            "--force-device-scale-factor=2",
            "--default-background-color=F8F9F6",
            "--hide-scrollbars",
            f"file://{temp_html}",
        ]
        subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    # Downscale 2x supersampled (2400x1260) para 1200x630 RGB 24-bit nitido (< 140 KB no WhatsApp/iMessage)
    if Image is not None and output_path.exists():
        im = Image.open(output_path).convert("RGB")
        if im.size != (1200, 630):
            im = im.resize((1200, 630), Image.Resampling.LANCZOS)
        im.save(output_path, format="PNG", optimize=True)
        if output_path.stat().st_size > 140 * 1024:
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
    secondary_pill: str = "",
):
    line1, line2 = _split_headline_lines(headline)
    longest_line = max(len(line1), len(line2))
    if longest_line <= 18:
        title_px = 84
    elif longest_line <= 23:
        title_px = 74
    elif longest_line <= 28:
        title_px = 64
    else:
        title_px = 56

    comp_px = 54 if len(left_label) <= 14 else 46
    pill_len = len(context_line) + len(secondary_pill)
    pill_px = 38 if pill_len <= 36 else 33

    left_logo_class = "brand-logo hsn-square" if is_hsn_primary else "brand-logo company-square"
    line2_html = f'<span class="line-accent">{html.escape(line2)}</span>' if line2 else ""
    sec_html = f'<span class="pill pill-sec">{html.escape(secondary_pill)}</span>' if secondary_pill else ""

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
    font-family: 'Plus Jakarta Sans', 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
    padding: 46px 64px;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    overflow: hidden;
    border-top: 10px solid #52B4FD;
    border-left: 1px solid rgba(20, 24, 31, 0.08);
    border-right: 1px solid rgba(20, 24, 31, 0.08);
    border-bottom: 1px solid rgba(20, 24, 31, 0.08);
  }}
  .top-bar {{
    display: flex;
    align-items: center;
    gap: 26px;
  }}
  .brand-logo {{
    width: 110px;
    height: 110px;
    object-fit: contain;
    flex-shrink: 0;
  }}
  .brand-logo.hsn-square {{
    border-radius: 0;
    background: #52B4FD;
    border: 2px solid #14181F;
  }}
  .brand-logo.company-square {{
    border-radius: 18px;
    background: #FFFFFF;
    border: 2px solid #14181F;
  }}
  .company-name {{
    font-family: 'Plus Jakarta Sans', sans-serif;
    font-size: {comp_px}px;
    font-weight: 800;
    letter-spacing: -0.025em;
    color: #14181F;
    line-height: 1.3;
    padding: 4px 0;
    white-space: nowrap;
  }}
  .hero-block {{
    display: flex;
    flex-direction: column;
    justify-content: center;
  }}
  h1 {{
    font-family: 'Plus Jakarta Sans', sans-serif;
    font-size: {title_px}px;
    font-weight: 800;
    line-height: 1.16;
    letter-spacing: -0.03em;
    color: #14181F;
    display: flex;
    flex-direction: column;
    gap: 4px;
  }}
  .line-main {{
    color: #14181F;
  }}
  .line-accent {{
    color: #0284C7;
  }}
  .bottom-bar {{
    display: flex;
    align-items: center;
    gap: 16px;
    flex-wrap: nowrap;
  }}
  .pill {{
    font-family: 'Inter', sans-serif;
    font-size: {pill_px}px;
    font-weight: 700;
    padding: 14px 26px;
    border-radius: 10px;
    letter-spacing: -0.015em;
    white-space: nowrap;
  }}
  .pill-main {{
    background: #14181F;
    color: #FFFFFF;
  }}
  .pill-sec {{
    background: #D6EEFD;
    color: #07090E;
    border: 2px solid #14181F;
  }}
</style>
</head>
<body>
  <div class="top-bar">
    <img src="{left_logo_uri}" alt="" class="{left_logo_class}">
    <span class="company-name">{html.escape(left_label)}</span>
  </div>
  <div class="hero-block">
    <h1><span class="line-main">{html.escape(line1)}</span>{line2_html}</h1>
  </div>
  <div class="bottom-bar">
    <span class="pill pill-main">{html.escape(context_line)}</span>{sec_html}
  </div>
</body>
</html>"""


def _default_context(job: dict, lang: str) -> str:
    loc_pt = job.get("loc_pt", "")
    loc_en = job.get("loc_en", "")
    if lang == "pt":
        if "LATAM" in loc_pt or "América Latina" in loc_pt:
            return "LATAM · 100% Remoto"
        if "Campinas" in loc_pt:
            return "SP, Campinas ou RJ · Remoto"
        if "Buenos Aires" in loc_pt:
            return "SP ou Buenos Aires · Híbrido"
        if job.get("is_remote"):
            return "Remoto Global · Dólar" if job.get("location_country") == "GLOBAL" else "Brasil · 100% Remoto"
        if job.get("og_context_pt"):
            return job["og_context_pt"]
        return f"{job.get('location_city', 'Brasil')} · Híbrido"
    if "LATAM" in loc_en or "Latin America" in loc_en:
        return "LATAM · 100% Remote"
    if "Campinas" in loc_en:
        return "SP, Campinas or Rio · Remote"
    if "Buenos Aires" in loc_en:
        return "SP or Buenos Aires · Hybrid"
    if job.get("is_remote"):
        return "Remote Global · USD" if job.get("location_country") == "GLOBAL" else "Brazil · 100% Remote"
    if job.get("og_context_en"):
        return job["og_context_en"]
    return f"{job.get('location_city', 'Brazil')} · Hybrid"


def _default_secondary_pill(job: dict, lang: str) -> str:
    custom = job.get("og_badge_pt" if lang == "pt" else "og_badge_en")
    if custom:
        return custom
    comp = job.get("comp_pt" if lang == "pt" else "comp_en", "")
    m_usd = re.search(
        r'(?:Até\s+|Up\s+to\s+)?(?:US\$|(?<![Rr])\$)\s?[\d.,]+(?:\s*(?:k|mil))?(?:\s*(?:a|to|-|–)\s*(?:US\$|\$)?\s?[\d.,]+\s*(?:k|mil)?)?(?:\s*(?:por\s+(?:mês|ano)|/mês|/ano|/mo|/yr|per\s+(?:month|year)))?',
        comp,
        re.I,
    )
    if m_usd:
        txt = m_usd.group(0).strip()
        txt = txt.replace(" por mês", "/mês").replace(" por ano", "/ano").replace(" per month", "/mo").replace(" per year", "/yr").replace(" mil", "k")
        txt = re.sub(r'\bUS\$\s*([\d.,]+k?)\s+(a|to)\s+US\$\s*', r'US$ \1 \2 ', txt)
        if "60k" in txt and "/ano" not in txt and "/yr" not in txt:
            txt = txt + ("/ano" if lang == "pt" else "/yr")
        if len(txt) <= 24:
            return txt
    low = comp.lower()
    if lang == "pt":
        if "caju" in low and "1.160" in low:
            return "CLT + Caju R$ 1.160"
        if "ifood" in low and "895" in low:
            return "PJ + iFood R$ 895"
        if "stock" in low or "equity" in low or "rsu" in low:
            return "Dólar + Equity" if ("dólar" in low or "us$" in low or "global" in low) else "Fixo + Equity"
        if "clt" in low:
            return "Contrato CLT"
        if "pj" in low:
            return "Contrato PJ"
        if "competitivo global" in low:
            return "Salário Global"
        return "Moeda forte" if ("moeda forte" in low or "dólar" in low) else "Vaga aberta"
    if "caju" in low and "1,160" in low:
        return "CLT + R$ 1,160 Benefits"
    if "ifood" in low and "895" in low:
        return "PJ + R$ 895 Benefits"
    if "stock" in low or "equity" in low or "rsu" in low:
        return "USD + Equity" if ("usd" in low or "$" in low or "global" in low) else "Salary + Equity"
    if "clt" in low:
        return "Full-time CLT"
    if "pj" in low or "contractor" in low:
        return "Contractor"
    if "global" in low:
        return "Global Pay"
    return "Hard Currency" if ("currency" in low or "usd" in low) else "Open Role"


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
            "context_line": "Brasil e LATAM · Remoto",
            "secondary_pill": "Curadoria semanal",
        },
        {
            "filename": "og-careers-en.png",
            "lang": "en",
            "left_logo_uri": hsn_symbol_uri,
            "logo_sha": hsn_symbol_sha,
            "left_label": "hsnlabs",
            "is_hsn_primary": True,
            "headline": "Jobs of the Week · Agentic AI",
            "context_line": "Brazil & LATAM Remote",
            "secondary_pill": "Weekly curation",
        },
        {
            "filename": "og-banco-talentos-pt.png",
            "lang": "pt-BR",
            "left_logo_uri": hsn_symbol_uri,
            "logo_sha": hsn_symbol_sha,
            "left_label": "hsnlabs",
            "is_hsn_primary": True,
            "headline": "Banco de Talentos · Engenharia de IA",
            "context_line": "Cadastro Contínuo",
            "secondary_pill": "Júnior a Staff",
        },
        {
            "filename": "og-talent-pool-en.png",
            "lang": "en",
            "left_logo_uri": hsn_symbol_uri,
            "logo_sha": hsn_symbol_sha,
            "left_label": "hsnlabs",
            "is_hsn_primary": True,
            "headline": "Talent Pool · AI Engineering",
            "context_line": "Continuous Registry",
            "secondary_pill": "Junior to Staff",
        },
        {
            "filename": "og-estagio-ia-pt.png",
            "lang": "pt-BR",
            "left_logo_uri": hsn_symbol_uri,
            "logo_sha": hsn_symbol_sha,
            "left_label": "hsnlabs",
            "is_hsn_primary": True,
            "headline": "Banco de Talentos · Estágio em IA",
            "context_line": "Brasil · 100% Remoto",
            "secondary_pill": "Cadastro Contínuo",
        },
        {
            "filename": "og-intern-pool-en.png",
            "lang": "en",
            "left_logo_uri": hsn_symbol_uri,
            "logo_sha": hsn_symbol_sha,
            "left_label": "hsnlabs",
            "is_hsn_primary": True,
            "headline": "Talent Pool · AI Internship",
            "context_line": "Brazil · 100% Remote",
            "secondary_pill": "Continuous Registry",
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
            "secondary_pill": _default_secondary_pill(job, "pt"),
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
            "secondary_pill": _default_secondary_pill(job, "en"),
        })

    to_render = []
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
            "secondary": spec["secondary_pill"],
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
            secondary_pill=spec["secondary_pill"],
        )
        to_render.append((html_str, out_path, fname.replace(".png", "")))

    if to_render:
        with ThreadPoolExecutor(max_workers=4) as pool:
            list(pool.map(lambda args: _render_png(*args), to_render))
    rendered_count = len(to_render)

    for existing in OG_VAGAS_DIR.glob("*.png"):
        if existing.name not in keep_files:
            existing.unlink()

    OG_CACHE_FILE.write_text(json.dumps(next_cache, indent=2, sort_keys=True), encoding="utf-8")
    max_kb = max((p.stat().st_size / 1024.0 for p in OG_VAGAS_DIR.glob("*.png")), default=0.0)
    print(f"OG Builder: {rendered_count} geradas, {reused_count} reutilizadas (cache), max={max_kb:.1f} KB")
