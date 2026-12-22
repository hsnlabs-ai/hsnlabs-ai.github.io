#!/usr/bin/env python3
"""
Gera e sincroniza:
1. Páginas individuais SEO + Schema.org JobPosting para cada vaga de assets/data/weekly-jobs.json
   em /vagas/<slug>/ e /en/careers/<slug>/
2. Páginas canônicas honestas do Banco de Talentos (/vagas/banco-de-talentos/, /en/careers/talent-pool/)
   e atualização do Banco de Talentos de Estágio (/vagas/estagio-engenharia-ia/, /en/careers/ai-engineering-intern/)
3. Redirects limpos nas rotas antigas (/vagas/ai-engineer-jr/, /vagas/forward-deployed-engineer/ e pares EN)
4. Cards enxutos na página principal /vagas/index.html e /en/careers/index.html + .md
5. Atualização de i18n/routes-map.json, llms.txt, 404.html e execução de sync_sitemap.py
"""
import html
import json
import re
import subprocess
import sys
from pathlib import Path

SITE_DIR = Path("/Users/hugosoares/site_hsn_labs")
DATA_FILE = SITE_DIR / "assets" / "data" / "weekly-jobs.json"
sys.path.insert(0, str(SITE_DIR / "scripts"))
from og_vagas_builder import build_all_vagas_og_images  # noqa: E402

GOOGLE_FORM_TALENT = (
    "https://docs.google.com/forms/d/e/1FAIpQLSfLyILfF_rqtKnQHAvYUJ8sPvTKtRGuwXv90OBfDk_2ZfQxIA/"
    "viewform?usp=pp_url&entry.1303252941=Banco+de+Talentos+%C2%B7+Engenharia+de+IA"
)
GOOGLE_FORM_INTERN = (
    "https://docs.google.com/forms/d/e/1FAIpQLSfLyILfF_rqtKnQHAvYUJ8sPvTKtRGuwXv90OBfDk_2ZfQxIA/"
    "viewform?usp=pp_url&entry.1303252941=Banco+de+Talentos+%C2%B7+Est%C3%A1gio+em+IA"
)

JOB_META_CSS = """
    .job-back-link {
      font-size: 0.92rem;
      font-weight: 600;
      color: var(--cyan-text);
      text-decoration: none;
      display: table;
      margin-bottom: 18px;
    }
    .job-back-link:hover {
      text-decoration: underline;
    }
    .job-meta-pill {
      display: inline-block;
      font-family: 'JetBrains Mono', monospace;
      font-size: 0.72rem;
      font-weight: 600;
      text-transform: uppercase;
      letter-spacing: 0.04em;
      color: var(--cyan-text);
      background: #E0F2FE;
      border: 1px solid #BAE6FD;
      border-radius: 6px;
      padding: 4px 10px;
      margin-bottom: 14px;
    }
    .job-meta-row {
      display: flex;
      gap: 10px;
      align-items: baseline;
      line-height: 1.45;
    }
    .job-meta-label {
      font-family: 'JetBrains Mono', monospace;
      font-size: 0.72rem;
      font-weight: 600;
      text-transform: uppercase;
      letter-spacing: 0.04em;
      color: var(--muted);
      min-width: 132px;
      flex-shrink: 0;
    }
    .job-meta-val {
      color: var(--ink);
      font-size: 0.85rem;
      flex: 1 1 auto;
    }
    @media (max-width: 640px) {
      .job-meta-row {
        flex-direction: column;
        gap: 2px;
      }
      .job-meta-label {
        min-width: 0;
      }
    }
"""


def load_shell_templates():
    """Extrai casca base limpa (header + CSS + footer oficial + scripts) sem perder paridade Paper Wireframe."""
    pt_shell_path = SITE_DIR / "components" / "job_shell_pt.html"
    en_shell_path = SITE_DIR / "components" / "job_shell_en.html"
    footer_pt = (SITE_DIR / "components" / "footer_pt.html").read_text(encoding="utf-8").strip()
    footer_en = (SITE_DIR / "components" / "footer_en.html").read_text(encoding="utf-8").strip()

    if not pt_shell_path.exists() or not en_shell_path.exists():
        # Cria casca a partir de vagas/estagio-engenharia-ia e en/careers/ai-engineering-intern
        pt_src = (SITE_DIR / "vagas" / "estagio-engenharia-ia" / "index.html").read_text(encoding="utf-8")
        en_src = (SITE_DIR / "en" / "careers" / "ai-engineering-intern" / "index.html").read_text(encoding="utf-8")
        pt_shell_path.write_text(pt_src, encoding="utf-8")
        en_shell_path.write_text(en_src, encoding="utf-8")

    return (
        pt_shell_path.read_text(encoding="utf-8"),
        en_shell_path.read_text(encoding="utf-8"),
        footer_pt,
        footer_en,
    )


def inject_social_and_seo_tags(raw_html: str, *, lang: str, og_image_alt: str) -> str:
    """Garante robots index, locale, site_name, og:image:type e alts em PT e EN."""
    out = raw_html
    alt_esc = html.escape(og_image_alt, quote=True)
    is_pt = lang == "pt"
    locale_main = "pt_BR" if is_pt else "en_US"
    locale_alt = "en_US" if is_pt else "pt_BR"

    # Remove eventuais tags anteriores geradas por este helper para manter idempotencia
    out = re.sub(r'\s*<!-- HSN SEO Social Pack -->.*?<!-- /HSN SEO Social Pack -->', '', out, flags=re.S)

    pack = (
        '\n  <!-- HSN SEO Social Pack -->\n'
        '  <meta name="robots" content="index, follow, max-image-preview:large">\n'
        '  <meta property="og:site_name" content="hsnlabs">\n'
        f'  <meta property="og:locale" content="{locale_main}">\n'
        f'  <meta property="og:locale:alternate" content="{locale_alt}">\n'
        '  <meta property="og:image:type" content="image/png">\n'
        f'  <meta property="og:image:alt" content="{alt_esc}">\n'
        f'  <meta name="twitter:image:alt" content="{alt_esc}">\n'
        '  <!-- /HSN SEO Social Pack -->'
    )
    out = out.replace('  <meta property="og:image:height" content="630">', '  <meta property="og:image:height" content="630">' + pack, 1)
    return out


def build_breadcrumb_ld(items: list) -> str:
    """Gera Schema.org BreadcrumbList."""
    ld = {
        "@context": "https://schema.org",
        "@type": "BreadcrumbList",
        "itemListElement": [
            {
                "@type": "ListItem",
                "position": idx,
                "name": name,
                "item": item_url,
            }
            for idx, (name, item_url) in enumerate(items, 1)
        ],
    }
    return (
        '  <!-- BreadcrumbList Schema.org -->\n'
        '  <script type="application/ld+json">\n'
        + json.dumps(ld, ensure_ascii=False, indent=2)
        + "\n  </script>"
    )


def apply_head_metadata(raw_html, *, lang="pt", title, desc, url, md_url, en_url, pt_url, og_image, og_image_alt=None, json_ld_extra, lang_switch_href, header_cta_href, header_cta_label, header_cta_external, footer_html):
    out = raw_html
    t_esc = html.escape(title, quote=True)
    d_esc = html.escape(desc, quote=True)

    out = re.sub(r"<title>.*?</title>", f"<title>{t_esc}</title>", out, count=1, flags=re.S)
    out = re.sub(r'<meta property="og:url" content="[^"]*">', f'<meta property="og:url" content="{url}">', out, count=1)
    out = re.sub(r'<meta property="og:title" content="[^"]*">', f'<meta property="og:title" content="{t_esc}">', out, count=1)
    out = re.sub(r'<meta property="og:description" content="[^"]*">', f'<meta property="og:description" content="{d_esc}">', out, count=1)
    out = re.sub(r'<meta property="og:image" content="[^"]*">', f'<meta property="og:image" content="{og_image}">', out, count=1)

    out = re.sub(r'<meta name="twitter:url" content="[^"]*">', f'<meta name="twitter:url" content="{url}">', out, count=1)
    out = re.sub(r'<meta name="twitter:title" content="[^"]*">', f'<meta name="twitter:title" content="{t_esc}">', out, count=1)
    out = re.sub(r'<meta name="twitter:description" content="[^"]*">', f'<meta name="twitter:description" content="{d_esc}">', out, count=1)
    out = re.sub(r'<meta name="twitter:image" content="[^"]*">', f'<meta name="twitter:image" content="{og_image}">', out, count=1)

    out = inject_social_and_seo_tags(out, lang=lang, og_image_alt=og_image_alt or title)

    out = re.sub(r'<link rel="canonical" href="[^"]*">', f'<link rel="canonical" href="{url}">', out, count=1)
    out = re.sub(r'<link rel="alternate" type="text/markdown" href="[^"]*">', f'<link rel="alternate" type="text/markdown" href="{md_url}">', out, count=1)
    out = re.sub(r'<link rel="alternate" hreflang="en" href="[^"]*">', f'<link rel="alternate" hreflang="en" href="{en_url}">', out, count=1)
    out = re.sub(r'<link rel="alternate" hreflang="pt-BR" href="[^"]*">', f'<link rel="alternate" hreflang="pt-BR" href="{pt_url}">', out, count=1)
    out = re.sub(r'<link rel="alternate" hreflang="x-default" href="[^"]*">', f'<link rel="alternate" hreflang="x-default" href="{pt_url}">', out, count=1)
    out = re.sub(r'<meta name="description" content="[^"]*">', f'<meta name="description" content="{d_esc}">', out, count=1)

    # Atualiza URL do ProfessionalService no JSON-LD principal
    out = re.sub(
        r'("@id":\s*"https://hsnlabs\.ai/#service".*?"url":\s*)"[^"]*"',
        rf'\1"{url}"',
        out,
        count=1,
        flags=re.S,
    )

    # Limpa eventuais blocos anteriores BreadcrumbList/CollectionPage
    out = re.sub(r'\s*<!-- BreadcrumbList Schema\.org -->\s*<script type="application/ld\+json">.*?</script>', '', out, flags=re.S)

    # Substitui ou remove bloco JobPosting / extras
    out = re.sub(
        r'\s*<!-- Google Jobs JobPosting Schema\.org -->\s*<script type="application/ld\+json">.*?</script>',
        ("\n" + json_ld_extra) if json_ld_extra else "",
        out,
        count=1,
        flags=re.S,
    )
    if json_ld_extra and '<!-- Google Jobs JobPosting Schema.org -->' not in out:
        # Quando o template original já estava sem JobPosting, injeta logo após Schema principal
        out = out.replace('  <!-- Apollo Website Visitor Tracking -->', json_ld_extra + '\n\n  <!-- Apollo Website Visitor Tracking -->', 1)

    # Injeta CSS .job-meta-row se ainda não existir
    if ".job-meta-row" not in out:
        out = out.replace("  </style>", JOB_META_CSS + "\n  </style>", 1)

    # Atualiza lang-switch no header
    if 'href="/en/' in lang_switch_href:
        out = re.sub(
            r'<a href="/en/careers/[^"]*" class="lang-item">EN</a>',
            f'<a href="{lang_switch_href}" class="lang-item">EN</a>',
            out,
            count=1,
        )
    else:
        out = re.sub(
            r'<a href="/vagas/[^"]*" class="lang-item">PT</a>',
            f'<a href="{lang_switch_href}" class="lang-item">PT</a>',
            out,
            count=1,
        )

    # Atualiza CTA no header
    target_attrs = ' target="_blank" rel="noopener"' if header_cta_external else ""
    out = re.sub(
        r'(<div class="lang-switch">.*?</div>\s*)<a href="[^"]*"[^>]*class="btn btn-primary"[^>]*>.*?</a>',
        rf'\1<a href="{header_cta_href}"{target_attrs} class="btn btn-primary">{html.escape(header_cta_label)}</a>',
        out,
        count=1,
        flags=re.S,
    )

    # Garante footer canônico exato (Gate S9)
    out = re.sub(
        r'<footer class="site-footer">.*?</footer>',
        footer_html,
        out,
        count=1,
        flags=re.S,
    )
    return out


def replace_detail_sections(raw_html, hero_html, card_html):
    hero_fixed = hero_html.replace(
        '<section class="hero-section" style="padding: 130px 0 46px 0;">',
        '<section class="section-block" style="padding: 52px 0 34px 0;">',
    )
    out, n = re.subn(
        r'(</header>\s*).*?(\s*<footer class="site-footer">)',
        lambda m: m.group(1) + "\n" + hero_fixed + "\n\n" + card_html + "\n\n" + m.group(2),
        raw_html,
        count=1,
        flags=re.S,
    )
    assert n == 1, "Falha ao substituir conteudo principal entre </header> e <footer class=\"site-footer\">"
    return out


def build_job_posting_ld(job, lang):
    is_pt = lang == "pt"
    title = job["title_pt"] if is_pt else job["title_en"]
    about = job["about_pt"] if is_pt else job["about_en"]
    reqs = job["requirements_pt"] if is_pt else job["requirements_en"]
    desc_html = "".join(f"<p>{html.escape(p)}</p>" for p in about) + "<ul>" + "".join(f"<li>{html.escape(r)}</li>" for r in reqs) + "</ul>"
    page_url = f"https://hsnlabs.ai/{'vagas' if is_pt else 'en/careers'}/{job['slug']}/"

    ld = {
        "@context": "https://schema.org/",
        "@type": "JobPosting",
        "title": title,
        "description": desc_html,
        "identifier": {
            "@type": "PropertyValue",
            "name": job["company_short"],
            "value": f"hsn-weekly-{job['slug']}-{lang}",
        },
        "datePosted": job["published_iso"],
        "validThrough": "2027-02-28T23:59:59-03:00",
        "employmentType": job["employment_type"],
        "directApply": False,
        "url": page_url,
        "industry": "Artificial Intelligence & Software Engineering",
        "occupationalCategory": "15-1252.00",
        "skills": [s.strip() for s in job["stack_full"].split("·") if s.strip()],
        "qualifications": job["req_summary_pt"] if is_pt else job["req_summary_en"],
        "hiringOrganization": {
            "@type": "Organization",
            "name": job["company_short"],
            "logo": f"https://hsnlabs.ai{job['logo']}",
        },
    }
    if job.get("salary_schema"):
        sal = job["salary_schema"]
        val = {"@type": "QuantitativeValue", "unitText": sal["unit"]}
        if "min" in sal:
            val["minValue"] = sal["min"]
        if "max" in sal:
            val["maxValue"] = sal["max"]
        ld["baseSalary"] = {
            "@type": "MonetaryAmount",
            "currency": sal["currency"],
            "value": val,
        }
    if job["is_remote"]:
        ld["jobLocationType"] = "TELECOMMUTE"
        if job["location_country"] == "BR":
            ld["applicantLocationRequirements"] = {"@type": "Country", "name": "Brazil"}
        elif job["location_country"] == "LATAM":
            ld["applicantLocationRequirements"] = {"@type": "Place", "name": "Latin America"}
    else:
        ld["jobLocation"] = {
            "@type": "Place",
            "address": {
                "@type": "PostalAddress",
                "addressLocality": job["location_city"],
                "addressRegion": job["location_region"],
                "addressCountry": job["location_country"],
            },
        }

    bc_items = (
        [
            ("hsnlabs", "https://hsnlabs.ai/"),
            ("Vagas", "https://hsnlabs.ai/vagas/"),
            (f"{title} · {job['company_short']}", page_url),
        ]
        if is_pt
        else [
            ("hsnlabs", "https://hsnlabs.ai/en/"),
            ("Careers", "https://hsnlabs.ai/en/careers/"),
            (f"{title} · {job['company_short']}", page_url),
        ]
    )

    return (
        '  <!-- Google Jobs JobPosting Schema.org -->\n'
        '  <script type="application/ld+json">\n'
        + json.dumps(ld, ensure_ascii=False, indent=2)
        + "\n  </script>\n"
        + build_breadcrumb_ld(bc_items)
    )


def render_weekly_job_page(job, lang, shell_html, footer_html, data_meta):
    is_pt = lang == "pt"
    slug = job["slug"]
    pt_path = f"/vagas/{slug}/"
    en_path = f"/en/careers/{slug}/"
    url = f"https://hsnlabs.ai{pt_path if is_pt else en_path}"
    md_url = f"{url}index.md"
    en_url = f"https://hsnlabs.ai{en_path}"
    pt_url = f"https://hsnlabs.ai{pt_path}"
    og_img = f"https://hsnlabs.ai/assets/images/og/vagas/{slug}-{'pt' if is_pt else 'en'}.png"

    title_role = job["title_pt"] if is_pt else job["title_en"]
    page_title = f"{title_role} · {job['company_short']} · hsnlabs"
    summary = job["summary_pt"] if is_pt else job["summary_en"]
    comp = job["comp_pt"] if is_pt else job["comp_en"]
    loc = job["loc_pt"] if is_pt else job["loc_en"]
    req_sum = job["req_summary_pt"] if is_pt else job["req_summary_en"]
    pub = job["published_pt"] if is_pt else job["published_en"]
    upd = data_meta["updated_pt"] if is_pt else data_meta["updated_en"]

    meta_desc = (
        f"Vaga {title_role} na {job['company_short']}. {loc}. {comp}. Stack: {job['stack_short']}."
        if is_pt
        else f"{title_role} at {job['company_short']}. {loc}. {comp}. Stack: {job['stack_short']}."
    )
    og_alt = (
        f"Vaga {title_role} na {job['company_short']} em {loc}"
        if is_pt
        else f"{title_role} role at {job['company_short']} in {loc}"
    )

    ld_block = build_job_posting_ld(job, lang)
    apply_onclick = (
        f"if(typeof gtag==='function'){{gtag('event','weekly_job_apply_click',{{job_slug:'{slug}',company:'{job['company_short']}',locale:'{'pt-BR' if is_pt else 'en'}'}});}}"
    )

    if is_pt:
        hero_html = f'''  <section class="hero-section" style="padding: 130px 0 46px 0;">
    <div class="container">
      <div class="job-detail-wrap">
        <a href="/vagas/#mural" class="job-back-link">← Voltar para Vagas da Semana: Agentic AI</a>
        <div style="display: flex; align-items: center; gap: 14px; margin-bottom: 16px;">
          <img src="{job['logo']}" alt="{html.escape(job['company_short'])}" width="48" height="48" style="width: 48px; height: 48px; border: 1.25px solid #14181F; border-radius: 8px; object-fit: contain; background: #ffffff; flex-shrink: 0;" loading="eager" decoding="async">
          <div style="font-family: var(--font-display); font-size: 1.12rem; font-weight: 700; color: var(--ink); letter-spacing: -0.01em; line-height: 1.2;">{html.escape(job['company_short'])}</div>
        </div>
        <h1 class="display-hero" style="font-size: clamp(2rem, 4vw, 3.1rem); margin-bottom: 22px;">{html.escape(title_role)}</h1>
        <div style="display: flex; gap: 12px; flex-wrap: wrap; align-items: center;">
          <a href="{job['apply_url']}" target="_blank" rel="noopener" onclick="{apply_onclick}" class="btn btn-primary" style="padding: 15px 30px; font-size: 1rem;">Candidatar-se no site oficial ↗</a>
          <a href="/vagas/banco-de-talentos/" class="btn btn-outline" style="padding: 15px 24px; font-size: 1rem;">Entrar no Banco de Talentos</a>
        </div>
      </div>
    </div>
  </section>'''

        about_paras = "\n".join(f'        <p class="job-detail-p">{html.escape(p)}</p>' for p in job["about_pt"])
        resp_items = "\n".join(f'          <li>· {html.escape(r)}</li>' for r in job["responsibilities_pt"])
        req_items = "\n".join(f'          <li>· {html.escape(r)}</li>' for r in job["requirements_pt"])
        diff_items = "\n".join(f'          <li>· {html.escape(d)}</li>' for d in job["differentials_pt"])
        ben_items = "\n".join(f'          <li>· {html.escape(b)}</li>' for b in job["benefits_pt"])

        card_html = f'''  <section class="section-block section-alt" style="padding: 52px 0 88px 0;">
    <div class="container">
      <div class="job-detail-wrap job-detail-card">
        <div style="background: #F8F9F6; border: 1px solid #E2E8F0; border-radius: 8px; padding: 16px 18px; display: flex; flex-direction: column; gap: 9px;">
          <div class="job-meta-row">
            <span class="job-meta-label">Remuneração</span>
            <span class="job-meta-val" style="font-weight: 600;">{html.escape(comp)}</span>
          </div>
          <div class="job-meta-row">
            <span class="job-meta-label">Modelo de trabalho</span>
            <span class="job-meta-val">{html.escape(loc)}</span>
          </div>
          <div class="job-meta-row">
            <span class="job-meta-label">Stack</span>
            <span class="job-meta-val">{html.escape(job['stack_full'])}</span>
          </div>
          <div class="job-meta-row">
            <span class="job-meta-label">Pré-requisitos</span>
            <span class="job-meta-val">{html.escape(req_sum)}</span>
          </div>
          <div class="job-meta-row">
            <span class="job-meta-label">Publicação</span>
            <span class="job-meta-val" style="font-family: 'JetBrains Mono', monospace; font-size: 0.82rem; font-weight: 600;">{html.escape(pub)}</span>
          </div>
        </div>

        <h2 class="job-detail-h2">Sobre a oportunidade</h2>
{about_paras}

        <h2 class="job-detail-h2">Principais responsabilidades</h2>
        <ul class="job-detail-list">
{resp_items}
        </ul>

        <h2 class="job-detail-h2">Pré-requisitos principais</h2>
        <ul class="job-detail-list">
{req_items}
        </ul>

        <h2 class="job-detail-h2">Diferenciais</h2>
        <ul class="job-detail-list">
{diff_items}
        </ul>

        <h2 class="job-detail-h2">Pacote e benefícios</h2>
        <ul class="job-detail-list">
{ben_items}
        </ul>

        <div style="margin-top: 32px; padding-top: 28px; border-top: 1px solid var(--hairline);">
          <h2 class="job-detail-h2" style="margin-top: 0;">Candidatura oficial e preparação</h2>
          <p class="job-detail-p">A seleção ocorre diretamente no portal oficial da empresa contratante. Também recomendamos manter seu perfil no Banco de Talentos da hsnlabs para indicações diretas na nossa rede de parceiros.</p>
          <div style="display: flex; gap: 12px; flex-wrap: wrap; margin-top: 18px;">
            <a href="{job['apply_url']}" target="_blank" rel="noopener" onclick="{apply_onclick}" class="btn btn-primary" style="padding: 14px 28px;">Candidatar-se no site oficial ↗</a>
            <a href="/vagas/#mural" class="btn btn-outline" style="padding: 14px 22px;">Ver todas as vagas da semana</a>
          </div>
          <h3 id="leitura-preparatoria" class="job-detail-h2" style="margin-top: 26px;">Top 3 de leitura técnica preparatória</h3>
          <ul class="job-detail-list">
            <li>· <a href="/blog/pt/post/como-construir-ontologia-enterprise-do-zero/" style="color: var(--cyan-text); font-weight: 600; text-decoration: none;">Como Construir uma Ontologia Enterprise do Zero</a> · arquitetura em código, contratos e diagramas</li>
            <li>· <a href="/blog/pt/post/ontologia-vs-schema-banco-dados/" style="color: var(--cyan-text); font-weight: 600; text-decoration: none;">Ontologia vs Schema de Banco de Dados</a> · por que SQL puro quebra agentes em produção</li>
            <li>· <a href="/blog/pt/post/estudo-caso-lu-magalu-whatsapp-agentes-ia/" style="color: var(--cyan-text); font-weight: 600; text-decoration: none;">Lu do Magalu no WhatsApp</a> · estudo de caso brasileiro sobre trava de identidade</li>
          </ul>
          <div style="font-family: 'JetBrains Mono', monospace; font-size: 0.74rem; color: var(--muted); border-top: 1px solid #E2E8F0; padding-top: 12px; margin-top: 26px; text-align: right;">Publicada em {html.escape(pub)} · Última vez atualizado em {html.escape(upd)}</div>
        </div>
      </div>
    </div>
  </section>'''

    else:
        hero_html = f'''  <section class="hero-section" style="padding: 130px 0 46px 0;">
    <div class="container">
      <div class="job-detail-wrap">
        <a href="/en/careers/#board" class="job-back-link">← Back to Jobs of the Week: Agentic AI</a>
        <div style="display: flex; align-items: center; gap: 14px; margin-bottom: 16px;">
          <img src="{job['logo']}" alt="{html.escape(job['company_short'])}" width="48" height="48" style="width: 48px; height: 48px; border: 1.25px solid #14181F; border-radius: 8px; object-fit: contain; background: #ffffff; flex-shrink: 0;" loading="eager" decoding="async">
          <div style="font-family: var(--font-display); font-size: 1.12rem; font-weight: 700; color: var(--ink); letter-spacing: -0.01em; line-height: 1.2;">{html.escape(job['company_short'])}</div>
        </div>
        <h1 class="display-hero" style="font-size: clamp(2rem, 4vw, 3.1rem); margin-bottom: 22px;">{html.escape(title_role)}</h1>
        <div style="display: flex; gap: 12px; flex-wrap: wrap; align-items: center;">
          <a href="{job['apply_url']}" target="_blank" rel="noopener" onclick="{apply_onclick}" class="btn btn-primary" style="padding: 15px 30px; font-size: 1rem;">Apply on official portal ↗</a>
          <a href="/en/careers/talent-pool/" class="btn btn-outline" style="padding: 15px 24px; font-size: 1rem;">Join Talent Pool</a>
        </div>
      </div>
    </div>
  </section>'''

        about_paras = "\n".join(f'        <p class="job-detail-p">{html.escape(p)}</p>' for p in job["about_en"])
        resp_items = "\n".join(f'          <li>· {html.escape(r)}</li>' for r in job["responsibilities_en"])
        req_items = "\n".join(f'          <li>· {html.escape(r)}</li>' for r in job["requirements_en"])
        diff_items = "\n".join(f'          <li>· {html.escape(d)}</li>' for d in job["differentials_en"])
        ben_items = "\n".join(f'          <li>· {html.escape(b)}</li>' for b in job["benefits_en"])

        card_html = f'''  <section class="section-block section-alt" style="padding: 52px 0 88px 0;">
    <div class="container">
      <div class="job-detail-wrap job-detail-card">
        <div style="background: #F8F9F6; border: 1px solid #E2E8F0; border-radius: 8px; padding: 16px 18px; display: flex; flex-direction: column; gap: 9px;">
          <div class="job-meta-row">
            <span class="job-meta-label">Compensation</span>
            <span class="job-meta-val" style="font-weight: 600;">{html.escape(comp)}</span>
          </div>
          <div class="job-meta-row">
            <span class="job-meta-label">Work model</span>
            <span class="job-meta-val">{html.escape(loc)}</span>
          </div>
          <div class="job-meta-row">
            <span class="job-meta-label">Stack</span>
            <span class="job-meta-val">{html.escape(job['stack_full'])}</span>
          </div>
          <div class="job-meta-row">
            <span class="job-meta-label">Prerequisites</span>
            <span class="job-meta-val">{html.escape(req_sum)}</span>
          </div>
          <div class="job-meta-row">
            <span class="job-meta-label">Published</span>
            <span class="job-meta-val" style="font-family: 'JetBrains Mono', monospace; font-size: 0.82rem; font-weight: 600;">{html.escape(pub)}</span>
          </div>
        </div>

        <h2 class="job-detail-h2">About the role</h2>
{about_paras}

        <h2 class="job-detail-h2">Key responsibilities</h2>
        <ul class="job-detail-list">
{resp_items}
        </ul>

        <h2 class="job-detail-h2">Core prerequisites</h2>
        <ul class="job-detail-list">
{req_items}
        </ul>

        <h2 class="job-detail-h2">Nice to have</h2>
        <ul class="job-detail-list">
{diff_items}
        </ul>

        <h2 class="job-detail-h2">Compensation and benefits</h2>
        <ul class="job-detail-list">
{ben_items}
        </ul>

        <div style="margin-top: 32px; padding-top: 28px; border-top: 1px solid var(--hairline);">
          <h2 class="job-detail-h2" style="margin-top: 0;">Official application and preparation</h2>
          <p class="job-detail-p">Hiring runs directly through the employer's official portal. You can also register your GitHub and stack in the hsnlabs Talent Pool for partner referrals.</p>
          <div style="display: flex; gap: 12px; flex-wrap: wrap; margin-top: 18px;">
            <a href="{job['apply_url']}" target="_blank" rel="noopener" onclick="{apply_onclick}" class="btn btn-primary" style="padding: 14px 28px;">Apply on official portal ↗</a>
            <a href="/en/careers/#board" class="btn btn-outline" style="padding: 14px 22px;">Browse all weekly roles</a>
          </div>
          <h3 id="preparatory-reading" class="job-detail-h2" style="margin-top: 26px;">Top 3 preparatory technical reads</h3>
          <ul class="job-detail-list">
            <li>· <a href="/blog/post/how-to-build-an-enterprise-ontology-from-scratch/" style="color: var(--cyan-text); font-weight: 600; text-decoration: none;">How to Build an Enterprise Ontology from Scratch</a> · code architecture, contracts, and diagrams</li>
            <li>· <a href="/blog/post/ontology-vs-database-schema/" style="color: var(--cyan-text); font-weight: 600; text-decoration: none;">Ontology vs. Database Schema</a> · why raw SQL breaks agents in production</li>
            <li>· <a href="/blog/post/lu-magalu-whatsapp-ai-agent-case-study/" style="color: var(--cyan-text); font-weight: 600; text-decoration: none;">Lu do Magalu on WhatsApp</a> · production case study on identity locks</li>
          </ul>
          <div style="font-family: 'JetBrains Mono', monospace; font-size: 0.74rem; color: var(--muted); border-top: 1px solid #E2E8F0; padding-top: 12px; margin-top: 26px; text-align: right;">Published {html.escape(pub)} · Last updated {html.escape(upd)}</div>
        </div>
      </div>
    </div>
  </section>'''

    rendered = apply_head_metadata(
        shell_html,
        lang=lang,
        title=page_title,
        desc=meta_desc,
        url=url,
        md_url=md_url,
        en_url=en_url,
        pt_url=pt_url,
        og_image=og_img,
        og_image_alt=og_alt,
        json_ld_extra=ld_block,
        lang_switch_href=en_path if is_pt else pt_path,
        header_cta_href=job["apply_url"],
        header_cta_label="Candidatar-se" if is_pt else "Apply Now",
        header_cta_external=True,
        footer_html=footer_html,
    )
    rendered = replace_detail_sections(rendered, hero_html, card_html)
    return rendered


def render_weekly_job_md(job, lang, data_meta):
    is_pt = lang == "pt"
    slug = job["slug"]
    url = f"https://hsnlabs.ai/{'vagas' if is_pt else 'en/careers'}/{slug}/"
    title = job["title_pt"] if is_pt else job["title_en"]
    summary = job["summary_pt"] if is_pt else job["summary_en"]
    comp = job["comp_pt"] if is_pt else job["comp_en"]
    loc = job["loc_pt"] if is_pt else job["loc_en"]
    pub = job["published_pt"] if is_pt else job["published_en"]
    upd = data_meta["updated_pt"] if is_pt else data_meta["updated_en"]

    about = "\n\n".join(job["about_pt"] if is_pt else job["about_en"])
    resps = "\n".join(f"- {r}" for r in (job["responsibilities_pt"] if is_pt else job["responsibilities_en"]))
    reqs = "\n".join(f"- {r}" for r in (job["requirements_pt"] if is_pt else job["requirements_en"]))
    diffs = "\n".join(f"- {d}" for d in (job["differentials_pt"] if is_pt else job["differentials_en"]))
    bens = "\n".join(f"- {b}" for b in (job["benefits_pt"] if is_pt else job["benefits_en"]))

    if is_pt:
        return f"""---
title: "{title} · {job['company_short']} · hsnlabs"
description: "{summary}"
url: "{url}"
lang: "pt-BR"
---

# {title}

**Empresa:** {job['company']}
**Remuneração:** {comp}
**Modelo de trabalho:** {loc}
**Stack:** {job['stack_full']}
**Pré-requisitos:** {job['req_summary_pt']}
**Publicação:** {pub}
**Última atualização:** {upd}

{summary}

## Sobre a oportunidade

{about}

## Principais responsabilidades

{resps}

## Pré-requisitos principais

{reqs}

## Diferenciais

{diffs}

## Pacote e benefícios

{bens}

[Candidatar-se no site oficial]({job['apply_url']})
"""
    return f"""---
title: "{title} · {job['company_short']} · hsnlabs"
description: "{summary}"
url: "{url}"
lang: "en"
---

# {title}

**Company:** {job['company']}
**Compensation:** {comp}
**Work model:** {loc}
**Stack:** {job['stack_full']}
**Prerequisites:** {job['req_summary_en']}
**Published:** {pub}
**Last updated:** {upd}

{summary}

## About the role

{about}

## Key responsibilities

{resps}

## Core prerequisites

{reqs}

## Nice to have

{diffs}

## Compensation and benefits

{bens}

[Apply on official portal]({job['apply_url']})
"""


def build_talent_pool_pages(pt_shell, en_shell, footer_pt, footer_en, data_meta):
    upd_pt = data_meta["updated_pt"]
    upd_en = data_meta["updated_en"]

    # 1. /vagas/banco-de-talentos/ e /en/careers/talent-pool/
    pt_tp_dir = SITE_DIR / "vagas" / "banco-de-talentos"
    en_tp_dir = SITE_DIR / "en" / "careers" / "talent-pool"
    pt_tp_dir.mkdir(parents=True, exist_ok=True)
    en_tp_dir.mkdir(parents=True, exist_ok=True)

    pt_tp_hero = f'''  <section class="hero-section" style="padding: 130px 0 46px 0;">
    <div class="container">
      <div class="job-detail-wrap">
        <a href="/vagas/#vagas" class="job-back-link">← Voltar para Banco de Talentos e Vagas</a>
        <div class="job-meta-pill">Cadastro contínuo · Júnior a Sênior e Forward Deployed Engineer</div>
        <h1 class="display-hero" style="font-size: clamp(2.1rem, 4.2vw, 3.3rem); margin-bottom: 22px;">Banco de Talentos · Engenharia de IA e Agentes</h1>
        <div style="display: flex; gap: 12px; flex-wrap: wrap; align-items: center;">
          <a href="{GOOGLE_FORM_TALENT}" target="_blank" rel="noopener" class="btn btn-primary" style="padding: 15px 30px; font-size: 1rem;">Entrar no Banco de Talentos</a>
          <a href="/vagas/#mural" class="btn btn-outline" style="padding: 15px 24px; font-size: 1rem;">Ver Vagas da Semana abertas</a>
        </div>
      </div>
    </div>
  </section>'''

    pt_tp_card = f'''  <section class="section-block section-alt" style="padding: 52px 0 88px 0;">
    <div class="container">
      <div class="job-detail-wrap job-detail-card">
        <h2 class="job-detail-h2" style="margin-top: 0;">Como funciona o Banco de Talentos</h2>
        <p class="job-detail-p">Este espaço reúne engenheiros de software, dados e IA que já desenvolvem ou desejam atuar em arquiteturas de agentes em produção, tanto em projetos futuros da hsnlabs quanto em indicações para empresas parceiras.</p>
        <p class="job-detail-p">Não se trata de processo seletivo para uma cadeira imediata única: quando uma nova demanda técnica de cliente ou uma posição em parceiro é aberta, consultamos primeiro os perfis avaliados nesta base antes de abrir recrutamento externo amplo.</p>

        <h2 class="job-detail-h2">Perfis e trilhas mapeadas</h2>
        <ul class="job-detail-list">
          <li>· Engenheiros Júnior e Pleno focados em Python, APIs FastAPI, SQL, servidores MCP, orquestração em LangGraph e suítes de avaliação.</li>
          <li>· Engenheiros Sênior e Forward Deployed Engineers habituados a atuar junto a lideranças técnicas de clientes conectando agentes a ERPs, bancos corporativos e regras de governança.</li>
          <li>· Especialistas em Full Stack TypeScript e backends distribuídos com foco em harnesses de execução, guardrails, tracing e confiabilidade.</li>
        </ul>

        <h2 class="job-detail-h2">Critérios técnicos observados na triagem</h2>
        <ul class="job-detail-list">
          <li>· Base prática de engenharia de software com código limpo, testes automatizados, controle de falhas e separação entre fluxo determinístico e chamadas de LLM.</li>
          <li>· Ao menos um projeto ou repositório funcional no GitHub envolvendo agentes, tool calling, RAG estruturado ou MCP para revisão técnica.</li>
          <li>· Clareza para explicar escolhas arquiteturais, pontos onde o sistema falhou e como você mede qualidade e custo em produção.</li>
        </ul>

        <h2 class="job-detail-h2">Etapas quando surge uma demanda compatível</h2>
        <ul class="job-detail-list">
          <li>· Contato direto a partir do histórico e repositórios enviados no cadastro.</li>
          <li>· Conversa técnica baseada no seu projeto real e no contexto prático do projeto ou da empresa parceira.</li>
        </ul>

        <div style="margin-top: 32px; padding-top: 28px; border-top: 1px solid var(--hairline);">
          <h2 class="job-detail-h2" style="margin-top: 0;">Registrar perfil no Banco de Talentos</h2>
          <p class="job-detail-p">Deixe seu GitHub, LinkedIn, cidade e principais stacks para futuras chamadas da rede hsnlabs.</p>
          <div style="display: flex; gap: 12px; flex-wrap: wrap; margin-top: 18px;">
            <a href="{GOOGLE_FORM_TALENT}" target="_blank" rel="noopener" class="btn btn-primary" style="padding: 14px 28px;">Preencher cadastro de talentos</a>
            <a href="/vagas/#mural" class="btn btn-outline" style="padding: 14px 22px;">Ver Vagas da Semana abertas</a>
          </div>
          <h3 id="leitura-preparatoria" class="job-detail-h2" style="margin-top: 26px;">Top 3 de leitura técnica preparatória</h3>
          <ul class="job-detail-list">
            <li>· <a href="/blog/pt/post/como-construir-ontologia-enterprise-do-zero/" style="color: var(--cyan-text); font-weight: 600; text-decoration: none;">Como Construir uma Ontologia Enterprise do Zero</a> · arquitetura em código, contratos e diagramas</li>
            <li>· <a href="/blog/pt/post/ontologia-vs-schema-banco-dados/" style="color: var(--cyan-text); font-weight: 600; text-decoration: none;">Ontologia vs Schema de Banco de Dados</a> · por que SQL puro quebra agentes em produção</li>
            <li>· <a href="/blog/pt/post/estudo-caso-lu-magalu-whatsapp-agentes-ia/" style="color: var(--cyan-text); font-weight: 600; text-decoration: none;">Lu do Magalu no WhatsApp</a> · estudo de caso brasileiro sobre trava de identidade</li>
          </ul>
          <div style="font-family: 'JetBrains Mono', monospace; font-size: 0.74rem; color: var(--muted); border-top: 1px solid #E2E8F0; padding-top: 12px; margin-top: 26px; text-align: right;">Última vez atualizado em {upd_pt}</div>
        </div>
      </div>
    </div>
  </section>'''

    pt_tp_html = apply_head_metadata(
        pt_shell,
        lang="pt",
        title="Banco de Talentos · Engenharia de IA e Agentes · hsnlabs",
        desc="Cadastro contínuo no Banco de Talentos da hsnlabs para futuras alocações e indicações em engenharia agêntica, Python, TypeScript, LangGraph, MCP e evals.",
        url="https://hsnlabs.ai/vagas/banco-de-talentos/",
        md_url="https://hsnlabs.ai/vagas/banco-de-talentos/index.md",
        en_url="https://hsnlabs.ai/en/careers/talent-pool/",
        pt_url="https://hsnlabs.ai/vagas/banco-de-talentos/",
        og_image="https://hsnlabs.ai/assets/images/og/vagas/og-banco-talentos-pt.png",
        og_image_alt="Banco de Talentos hsnlabs em Engenharia de IA e Agentes",
        json_ld_extra=build_breadcrumb_ld([
            ("hsnlabs", "https://hsnlabs.ai/"),
            ("Vagas", "https://hsnlabs.ai/vagas/"),
            ("Banco de Talentos · Engenharia de IA", "https://hsnlabs.ai/vagas/banco-de-talentos/"),
        ]),
        lang_switch_href="/en/careers/talent-pool/",
        header_cta_href=GOOGLE_FORM_TALENT,
        header_cta_label="Entrar no Banco",
        header_cta_external=True,
        footer_html=footer_pt,
    )
    pt_tp_html = replace_detail_sections(pt_tp_html, pt_tp_hero, pt_tp_card)
    (pt_tp_dir / "index.html").write_text(pt_tp_html, encoding="utf-8")
    (pt_tp_dir / "index.md").write_text(
        f"""---
title: "Banco de Talentos · Engenharia de IA e Agentes · hsnlabs"
description: "Cadastro contínuo no Banco de Talentos da hsnlabs para futuras alocações e indicações em engenharia agêntica."
url: "https://hsnlabs.ai/vagas/banco-de-talentos/"
lang: "pt-BR"
---

# Banco de Talentos · Engenharia de IA e Agentes

Cadastro contínuo para futuras alocações de engenharia na hsnlabs e indicações diretas em times parceiros no Brasil, cobrindo perfis Júnior a Sênior e Forward Deployed Engineers.

[Entrar no Banco de Talentos]({GOOGLE_FORM_TALENT})
""",
        encoding="utf-8",
    )

    en_tp_hero = f'''  <section class="hero-section" style="padding: 130px 0 46px 0;">
    <div class="container">
      <div class="job-detail-wrap">
        <a href="/en/careers/#roles" class="job-back-link">← Back to Talent Pool and Careers</a>
        <div class="job-meta-pill">Continuous Registry · Junior to Senior &amp; Forward Deployed Engineers</div>
        <h1 class="display-hero" style="font-size: clamp(2.1rem, 4.2vw, 3.3rem); margin-bottom: 22px;">Talent Pool · AI &amp; Agent Engineering</h1>
        <div style="display: flex; gap: 12px; flex-wrap: wrap; align-items: center;">
          <a href="{GOOGLE_FORM_TALENT}" target="_blank" rel="noopener" class="btn btn-primary" style="padding: 15px 30px; font-size: 1rem;">Join Talent Pool</a>
          <a href="/en/careers/#board" class="btn btn-outline" style="padding: 15px 24px; font-size: 1rem;">View Open Weekly Roles</a>
        </div>
      </div>
    </div>
  </section>'''

    en_tp_card = f'''  <section class="section-block section-alt" style="padding: 52px 0 88px 0;">
    <div class="container">
      <div class="job-detail-wrap job-detail-card">
        <h2 class="job-detail-h2" style="margin-top: 0;">How the Talent Pool works</h2>
        <p class="job-detail-p">This registry connects software, data, and AI engineers building production agent architectures with future hsnlabs engagements and vetted partner company referrals.</p>
        <p class="job-detail-p">Submitting your profile places your GitHub and stack directly on our radar whenever new client deployments or partner engineering seats open.</p>

        <h2 class="job-detail-h2">Profiles we keep on radar</h2>
        <ul class="job-detail-list">
          <li>· Junior and Mid-level engineers working with Python, FastAPI, SQL, MCP servers, LangGraph orchestration, and automated evaluation suites.</li>
          <li>· Senior and Forward Deployed Engineers experienced in pairing with enterprise CTOs to connect agents to ERPs, databases, and governance layers.</li>
          <li>· Full Stack TypeScript and backend specialists focused on agent harnesses, guardrails, tracing, and runtime reliability.</li>
        </ul>

        <h2 class="job-detail-h2">What we review in profiles</h2>
        <ul class="job-detail-list">
          <li>· Clean software engineering practices covering error handling, automated tests, and strict separation between deterministic code and LLM reasoning.</li>
          <li>· At least one working GitHub project demonstrating agent workflows, tool calling, structured RAG, or MCP servers.</li>
          <li>· Clear explanation of architecture choices, failure modes, latency, and evaluation results.</li>
        </ul>

        <div style="margin-top: 32px; padding-top: 28px; border-top: 1px solid var(--hairline);">
          <h2 class="job-detail-h2" style="margin-top: 0;">Register your profile</h2>
          <p class="job-detail-p">Share your GitHub, LinkedIn, location, and primary agent engineering stack.</p>
          <div style="display: flex; gap: 12px; flex-wrap: wrap; margin-top: 18px;">
            <a href="{GOOGLE_FORM_TALENT}" target="_blank" rel="noopener" class="btn btn-primary" style="padding: 14px 28px;">Submit Talent Profile</a>
            <a href="/en/careers/#board" class="btn btn-outline" style="padding: 14px 22px;">Browse Open Weekly Roles</a>
          </div>
          <h3 id="preparatory-reading" class="job-detail-h2" style="margin-top: 26px;">Top 3 preparatory technical reads</h3>
          <ul class="job-detail-list">
            <li>· <a href="/blog/post/how-to-build-an-enterprise-ontology-from-scratch/" style="color: var(--cyan-text); font-weight: 600; text-decoration: none;">How to Build an Enterprise Ontology from Scratch</a> · code architecture, contracts, and diagrams</li>
            <li>· <a href="/blog/post/ontology-vs-database-schema/" style="color: var(--cyan-text); font-weight: 600; text-decoration: none;">Ontology vs. Database Schema</a> · why raw SQL breaks agents in production</li>
            <li>· <a href="/blog/post/lu-magalu-whatsapp-ai-agent-case-study/" style="color: var(--cyan-text); font-weight: 600; text-decoration: none;">Lu do Magalu on WhatsApp</a> · production case study on identity locks</li>
          </ul>
          <div style="font-family: 'JetBrains Mono', monospace; font-size: 0.74rem; color: var(--muted); border-top: 1px solid #E2E8F0; padding-top: 12px; margin-top: 26px; text-align: right;">Last updated {upd_en}</div>
        </div>
      </div>
    </div>
  </section>'''

    en_tp_html = apply_head_metadata(
        en_shell,
        lang="en",
        title="Talent Pool · AI & Agent Engineering · hsnlabs",
        desc="Continuous hsnlabs Talent Pool registry for upcoming agentic AI engineering engagements and partner company referrals.",
        url="https://hsnlabs.ai/en/careers/talent-pool/",
        md_url="https://hsnlabs.ai/en/careers/talent-pool/index.md",
        en_url="https://hsnlabs.ai/en/careers/talent-pool/",
        pt_url="https://hsnlabs.ai/vagas/banco-de-talentos/",
        og_image="https://hsnlabs.ai/assets/images/og/vagas/og-talent-pool-en.png",
        og_image_alt="hsnlabs Talent Pool for AI and Agent Engineering",
        json_ld_extra=build_breadcrumb_ld([
            ("hsnlabs", "https://hsnlabs.ai/en/"),
            ("Careers", "https://hsnlabs.ai/en/careers/"),
            ("Talent Pool · AI Engineering", "https://hsnlabs.ai/en/careers/talent-pool/"),
        ]),
        lang_switch_href="/vagas/banco-de-talentos/",
        header_cta_href=GOOGLE_FORM_TALENT,
        header_cta_label="Join Pool",
        header_cta_external=True,
        footer_html=footer_en,
    )
    en_tp_html = replace_detail_sections(en_tp_html, en_tp_hero, en_tp_card)
    (en_tp_dir / "index.html").write_text(en_tp_html, encoding="utf-8")
    (en_tp_dir / "index.md").write_text(
        f"""---
title: "Talent Pool · AI & Agent Engineering · hsnlabs"
description: "Continuous hsnlabs Talent Pool registry for upcoming agentic AI engineering engagements and partner company referrals."
url: "https://hsnlabs.ai/en/careers/talent-pool/"
lang: "en"
---

# Talent Pool · AI & Agent Engineering

Continuous registry for upcoming hsnlabs projects and partner company referrals spanning Junior to Senior and Forward Deployed Engineers.

[Join Talent Pool]({GOOGLE_FORM_TALENT})
""",
        encoding="utf-8",
    )

    # 2. Atualiza /vagas/estagio-engenharia-ia/ e /en/careers/ai-engineering-intern/ para Banco de Talentos de Estágio
    pt_int_hero = f'''  <section class="hero-section" style="padding: 130px 0 46px 0;">
    <div class="container">
      <div class="job-detail-wrap">
        <a href="/vagas/#vagas" class="job-back-link">← Voltar para Banco de Talentos e Vagas</a>
        <div class="job-meta-pill">Banco de Talentos · Cadastro contínuo de Estágio · Remoto no Brasil</div>
        <h1 class="display-hero" style="font-size: clamp(2.1rem, 4.2vw, 3.3rem); margin-bottom: 22px;">Banco de Talentos · Estágio em Engenharia de IA</h1>
        <div style="display: flex; gap: 12px; flex-wrap: wrap; align-items: center;">
          <a href="{GOOGLE_FORM_INTERN}" target="_blank" rel="noopener" class="btn btn-primary" style="padding: 15px 30px; font-size: 1rem;">Entrar no Banco de Estágio</a>
          <a href="/vagas/#mural" class="btn btn-outline" style="padding: 15px 24px; font-size: 1rem;">Ver Vagas da Semana abertas</a>
        </div>
      </div>
    </div>
  </section>'''

    pt_int_card = f'''  <section class="section-block section-alt" style="padding: 52px 0 88px 0;">
    <div class="container">
      <div class="job-detail-wrap job-detail-card">
        <h2 class="job-detail-h2" style="margin-top: 0;">Como funciona o Banco de Estágio</h2>
        <p class="job-detail-p">Mantemos um banco de talentos contínuo voltado a estudantes de graduação interessados em engenharia aplicada de agentes de IA. Assim que abrimos uma nova janela de projetos ou turmas internas, acionamos primeiro quem já compartilhou código e projetos práticos aqui.</p>

        <h2 class="job-detail-h2">O que o estagiário desenvolve nos projetos</h2>
        <ul class="job-detail-list">
          <li>· Construir protótipos técnicos, ferramentas em Python e conectores MCP para validação em fluxos reais.</li>
          <li>· Criar scripts de avaliação, conjuntos de testes automatizados e checagens de regressão para saídas de LLMs.</li>
          <li>· Apoiar preparação de dados, limpeza de schemas, scripts SQL e instrumentação de logs de execução.</li>
          <li>· Documentar aprendizados técnicos, experimentos que falharam e guias de uso para o restante do time.</li>
        </ul>

        <h2 class="job-detail-h2">Critérios de preparação que valorizamos</h2>
        <ul class="job-detail-list">
          <li>· Graduação em curso em Ciência da Computação, Engenharia, Sistemas de Informação ou áreas exatas.</li>
          <li>· Base prática em Python e Git escrevendo funções organizadas e módulos além de notebooks de aula.</li>
          <li>· Curiosidade ativa e código autoral fora das disciplinas da faculdade para discutir arquitetura e falhas.</li>
          <li>· Boa leitura técnica em inglês para acompanhar documentações, repositórios e artigos primários.</li>
        </ul>

        <div style="margin-top: 32px; padding-top: 28px; border-top: 1px solid var(--hairline);">
          <h2 class="job-detail-h2" style="margin-top: 0;">Inscrever-se no Banco de Estágio</h2>
          <p class="job-detail-p">Preencha o formulário com seu GitHub, período da graduação e projetos já construídos.</p>
          <div style="display: flex; gap: 12px; flex-wrap: wrap; margin-top: 18px;">
            <a href="{GOOGLE_FORM_INTERN}" target="_blank" rel="noopener" class="btn btn-primary" style="padding: 14px 28px;">Entrar no Banco de Estágio</a>
            <a href="/vagas/#mural" class="btn btn-outline" style="padding: 14px 22px;">Ver Vagas da Semana abertas</a>
          </div>
          <h3 id="leitura-preparatoria" class="job-detail-h2" style="margin-top: 26px;">Top 3 de leitura técnica preparatória</h3>
          <ul class="job-detail-list">
            <li>· <a href="/blog/pt/post/como-construir-ontologia-enterprise-do-zero/" style="color: var(--cyan-text); font-weight: 600; text-decoration: none;">Como Construir uma Ontologia Enterprise do Zero</a> · arquitetura em código, contratos e diagramas</li>
            <li>· <a href="/blog/pt/post/ontologia-vs-schema-banco-dados/" style="color: var(--cyan-text); font-weight: 600; text-decoration: none;">Ontologia vs Schema de Banco de Dados</a> · por que SQL puro quebra agentes em produção</li>
            <li>· <a href="/blog/pt/post/estudo-caso-lu-magalu-whatsapp-agentes-ia/" style="color: var(--cyan-text); font-weight: 600; text-decoration: none;">Lu do Magalu no WhatsApp</a> · estudo de caso brasileiro sobre trava de identidade</li>
          </ul>
          <div style="font-family: 'JetBrains Mono', monospace; font-size: 0.74rem; color: var(--muted); border-top: 1px solid #E2E8F0; padding-top: 12px; margin-top: 26px; text-align: right;">Última vez atualizado em {upd_pt}</div>
        </div>
      </div>
    </div>
  </section>'''

    pt_int_html = apply_head_metadata(
        pt_shell,
        lang="pt",
        title="Banco de Talentos · Estágio em Engenharia de IA · hsnlabs",
        desc="Cadastro contínuo no Banco de Talentos de Estágio da hsnlabs para futuras janelas de estágio remoto em Python, MCP, testes automatizados e agentes de IA.",
        url="https://hsnlabs.ai/vagas/estagio-engenharia-ia/",
        md_url="https://hsnlabs.ai/vagas/estagio-engenharia-ia/index.md",
        en_url="https://hsnlabs.ai/en/careers/ai-engineering-intern/",
        pt_url="https://hsnlabs.ai/vagas/estagio-engenharia-ia/",
        og_image="https://hsnlabs.ai/assets/images/og/vagas/og-estagio-ia-pt.png",
        og_image_alt="Banco de Talentos hsnlabs para Estágio em Engenharia de IA",
        json_ld_extra=build_breadcrumb_ld([
            ("hsnlabs", "https://hsnlabs.ai/"),
            ("Vagas", "https://hsnlabs.ai/vagas/"),
            ("Estágio em Engenharia de IA", "https://hsnlabs.ai/vagas/estagio-engenharia-ia/"),
        ]),
        lang_switch_href="/en/careers/ai-engineering-intern/",
        header_cta_href=GOOGLE_FORM_INTERN,
        header_cta_label="Banco de Estágio",
        header_cta_external=True,
        footer_html=footer_pt,
    )
    pt_int_html = replace_detail_sections(pt_int_html, pt_int_hero, pt_int_card)
    (SITE_DIR / "vagas" / "estagio-engenharia-ia" / "index.html").write_text(pt_int_html, encoding="utf-8")
    (SITE_DIR / "vagas" / "estagio-engenharia-ia" / "index.md").write_text(
        f"""---
title: "Banco de Talentos · Estágio em Engenharia de IA · hsnlabs"
description: "Cadastro contínuo no Banco de Talentos de Estágio da hsnlabs para futuras janelas em engenharia agêntica."
url: "https://hsnlabs.ai/vagas/estagio-engenharia-ia/"
lang: "pt-BR"
---

# Banco de Talentos · Estágio em Engenharia de IA

Cadastro contínuo de estudantes de graduação para futuras janelas e projetos de estágio remoto em Python, MCP, testes automatizados e engenharia de agentes.

[Entrar no Banco de Estágio]({GOOGLE_FORM_INTERN})
""",
        encoding="utf-8",
    )

    en_int_hero = f'''  <section class="hero-section" style="padding: 130px 0 46px 0;">
    <div class="container">
      <div class="job-detail-wrap">
        <a href="/en/careers/#roles" class="job-back-link">← Back to Talent Pool and Careers</a>
        <div class="job-meta-pill">Internship Talent Pool · Continuous Registry · Remote in Brazil</div>
        <h1 class="display-hero" style="font-size: clamp(2.1rem, 4.2vw, 3.3rem); margin-bottom: 22px;">Talent Pool · AI Engineering Internship</h1>
        <div style="display: flex; gap: 12px; flex-wrap: wrap; align-items: center;">
          <a href="{GOOGLE_FORM_INTERN}" target="_blank" rel="noopener" class="btn btn-primary" style="padding: 15px 30px; font-size: 1rem;">Join Internship Pool</a>
          <a href="/en/careers/#board" class="btn btn-outline" style="padding: 15px 24px; font-size: 1rem;">View Open Weekly Roles</a>
        </div>
      </div>
    </div>
  </section>'''

    en_int_card = f'''  <section class="section-block section-alt" style="padding: 52px 0 88px 0;">
    <div class="container">
      <div class="job-detail-wrap job-detail-card">
        <h2 class="job-detail-h2" style="margin-top: 0;">How the Internship Talent Pool works</h2>
        <p class="job-detail-p">We keep an ongoing registry for undergraduates passionate about applied AI agent engineering. Whenever a new internal cohort or partner internship window opens, we reach out first to registered students who have shared practical code.</p>

        <h2 class="job-detail-h2">What interns build in projects</h2>
        <ul class="job-detail-list">
          <li>· Build technical prototypes, Python tools, and MCP connectors to validate real-world workflow integrations.</li>
          <li>· Create evaluation scripts, automated test harnesses, and regression checks for LLM outputs.</li>
          <li>· Support data preparation, schema cleanup, SQL utilities, and execution log instrumentation.</li>
        </ul>

        <h2 class="job-detail-h2">Background we value</h2>
        <ul class="job-detail-list">
          <li>· Enrolled undergraduate in Computer Science, Engineering, Information Systems, or quantitative majors.</li>
          <li>· Practical Python and Git skills writing modular code beyond classroom notebooks.</li>
          <li>· At least one original project built outside coursework to discuss architecture and bugs.</li>
          <li>· Comfortable reading technical documentation and papers in English.</li>
        </ul>

        <div style="margin-top: 32px; padding-top: 28px; border-top: 1px solid var(--hairline);">
          <h2 class="job-detail-h2" style="margin-top: 0;">Register for future cohorts</h2>
          <p class="job-detail-p">Submit your GitHub, expected graduation window, and original projects.</p>
          <div style="display: flex; gap: 12px; flex-wrap: wrap; margin-top: 18px;">
            <a href="{GOOGLE_FORM_INTERN}" target="_blank" rel="noopener" class="btn btn-primary" style="padding: 14px 28px;">Join Internship Pool</a>
            <a href="/en/careers/#board" class="btn btn-outline" style="padding: 14px 22px;">Browse Open Weekly Roles</a>
          </div>
          <h3 id="preparatory-reading" class="job-detail-h2" style="margin-top: 26px;">Top 3 preparatory technical reads</h3>
          <ul class="job-detail-list">
            <li>· <a href="/blog/post/how-to-build-an-enterprise-ontology-from-scratch/" style="color: var(--cyan-text); font-weight: 600; text-decoration: none;">How to Build an Enterprise Ontology from Scratch</a> · code architecture, contracts, and diagrams</li>
            <li>· <a href="/blog/post/ontology-vs-database-schema/" style="color: var(--cyan-text); font-weight: 600; text-decoration: none;">Ontology vs. Database Schema</a> · why raw SQL breaks agents in production</li>
            <li>· <a href="/blog/post/lu-magalu-whatsapp-ai-agent-case-study/" style="color: var(--cyan-text); font-weight: 600; text-decoration: none;">Lu do Magalu on WhatsApp</a> · production case study on identity locks</li>
          </ul>
          <div style="font-family: 'JetBrains Mono', monospace; font-size: 0.74rem; color: var(--muted); border-top: 1px solid #E2E8F0; padding-top: 12px; margin-top: 26px; text-align: right;">Last updated {upd_en}</div>
        </div>
      </div>
    </div>
  </section>'''

    en_int_html = apply_head_metadata(
        en_shell,
        lang="en",
        title="Talent Pool · AI Engineering Internship · hsnlabs",
        desc="Continuous hsnlabs Internship Talent Pool registry for upcoming remote cohorts in Python, MCP, automated evals, and AI agent engineering.",
        url="https://hsnlabs.ai/en/careers/ai-engineering-intern/",
        md_url="https://hsnlabs.ai/en/careers/ai-engineering-intern/index.md",
        en_url="https://hsnlabs.ai/en/careers/ai-engineering-intern/",
        pt_url="https://hsnlabs.ai/vagas/estagio-engenharia-ia/",
        og_image="https://hsnlabs.ai/assets/images/og/vagas/og-intern-pool-en.png",
        og_image_alt="hsnlabs Internship Talent Pool for AI Engineering",
        json_ld_extra=build_breadcrumb_ld([
            ("hsnlabs", "https://hsnlabs.ai/en/"),
            ("Careers", "https://hsnlabs.ai/en/careers/"),
            ("AI Engineering Internship Pool", "https://hsnlabs.ai/en/careers/ai-engineering-intern/"),
        ]),
        lang_switch_href="/vagas/estagio-engenharia-ia/",
        header_cta_href=GOOGLE_FORM_INTERN,
        header_cta_label="Join Intern Pool",
        header_cta_external=True,
        footer_html=footer_en,
    )
    en_int_html = replace_detail_sections(en_int_html, en_int_hero, en_int_card)
    (SITE_DIR / "en" / "careers" / "ai-engineering-intern" / "index.html").write_text(en_int_html, encoding="utf-8")
    (SITE_DIR / "en" / "careers" / "ai-engineering-intern" / "index.md").write_text(
        f"""---
title: "Talent Pool · AI Engineering Internship · hsnlabs"
description: "Continuous hsnlabs Internship Talent Pool registry for upcoming remote cohorts."
url: "https://hsnlabs.ai/en/careers/ai-engineering-intern/"
lang: "en"
---

# Talent Pool · AI Engineering Internship

Continuous undergraduate registry for upcoming remote AI agent engineering internship cohorts alongside senior engineers.

[Join Internship Pool]({GOOGLE_FORM_INTERN})
""",
        encoding="utf-8",
    )

    # 3. Redirects limpos nas rotas antigas ai-engineer-jr e forward-deployed-engineer
    redirects = [
        (SITE_DIR / "vagas" / "ai-engineer-jr", "/vagas/banco-de-talentos/", "pt-BR"),
        (SITE_DIR / "vagas" / "forward-deployed-engineer", "/vagas/banco-de-talentos/", "pt-BR"),
        (SITE_DIR / "en" / "careers" / "ai-engineer-jr", "/en/careers/talent-pool/", "en"),
        (SITE_DIR / "en" / "careers" / "forward-deployed-engineer", "/en/careers/talent-pool/", "en"),
    ]
    for folder, target_rel, lang in redirects:
        folder.mkdir(parents=True, exist_ok=True)
        target_abs = f"https://hsnlabs.ai{target_rel}"
        label = "Redirecionando para" if lang == "pt-BR" else "Redirecting to"
        title_txt = "Banco de Talentos · hsnlabs" if lang == "pt-BR" else "Talent Pool · hsnlabs"
        (folder / "index.html").write_text(
            f"""<!DOCTYPE html>
<html lang="{lang}">
<head>
  <meta charset="UTF-8">
  <title>{title_txt}</title>
  <meta name="robots" content="noindex, follow">
  <link rel="canonical" href="{target_abs}">
  <meta http-equiv="refresh" content="0; url={target_rel}">
  <script>window.location.replace("{target_rel}" + window.location.search + window.location.hash);</script>
</head>
<body style="font-family: Inter, sans-serif; padding: 40px; color: #14181F; background: #F3F4F1;">
  <p>{label} <a href="{target_rel}">{target_rel}</a>...</p>
</body>
</html>
""",
            encoding="utf-8",
        )
        (folder / "index.md").write_text(
            f"""---
title: "{title_txt}"
url: "{target_abs}"
lang: "{lang}"
---

{label} [{target_abs}]({target_abs}).
""",
            encoding="utf-8",
        )


def update_main_careers_pages(data):
    jobs = data["jobs"]
    upd_pt = data["updated_pt"]
    upd_en = data["updated_en"]

    # --- PT: /vagas/index.html ---
    pt_p = SITE_DIR / "vagas" / "index.html"
    pt = pt_p.read_text(encoding="utf-8")

    # Hero actions focadas em Vagas da Semana + Banco de Talentos
    pt = re.sub(
        r'<div class="hero-actions"[^>]*>.*?</div>',
        '''<div class="hero-actions" style="display: flex; gap: 12px; justify-content: center; align-items: center; flex-wrap: wrap;">
        <a href="#mural" class="btn btn-primary" style="padding: 15px 30px; font-size: 1rem;">Vagas da Semana: Agentic AI</a>
        <a href="#vagas" class="btn btn-outline" style="padding: 15px 24px; font-size: 1rem;">Banco de Talentos</a>
        <a href="#empresas" class="btn btn-outline" style="padding: 15px 24px; font-size: 1rem;">Divulgar Vaga</a>
      </div>''',
        pt,
        count=1,
        flags=re.S,
    )

    pt_title = "Vagas da Semana: Agentic AI e Banco de Talentos · hsnlabs"
    pt_desc = "Curadoria semanal de vagas técnicas em Agentic AI fora do óbvio no Brasil e em dólar e Banco de Talentos contínuo da hsnlabs."
    pt_og = "https://hsnlabs.ai/assets/images/og/vagas/og-vagas-pt.png"
    pt_og_alt = "Vagas da Semana: Agentic AI e Banco de Talentos da hsnlabs"
    pt = re.sub(r"<title>.*?</title>", f"<title>{pt_title}</title>", pt, count=1, flags=re.S)
    pt = re.sub(r'<meta property="og:title" content="[^"]*">', f'<meta property="og:title" content="{pt_title}">', pt, count=1)
    pt = re.sub(r'<meta name="twitter:title" content="[^"]*">', f'<meta name="twitter:title" content="{pt_title}">', pt, count=1)
    pt = re.sub(r'<meta property="og:description" content="[^"]*">', f'<meta property="og:description" content="{pt_desc}">', pt, count=1)
    pt = re.sub(r'<meta name="twitter:description" content="[^"]*">', f'<meta name="twitter:description" content="{pt_desc}">', pt, count=1)
    pt = re.sub(r'<meta name="description" content="[^"]*">', f'<meta name="description" content="{pt_desc}">', pt, count=1)
    pt = re.sub(r'<meta property="og:image" content="[^"]*">', f'<meta property="og:image" content="{pt_og}">', pt, count=1)
    pt = re.sub(r'<meta name="twitter:image" content="[^"]*">', f'<meta name="twitter:image" content="{pt_og}">', pt, count=1)
    pt = inject_social_and_seo_tags(pt, lang="pt", og_image_alt=pt_og_alt)

    # CollectionPage + ItemList + BreadcrumbList JSON-LD
    pt_collection_ld = {
        "@context": "https://schema.org",
        "@type": "CollectionPage",
        "name": pt_title,
        "description": pt_desc,
        "url": "https://hsnlabs.ai/vagas/",
        "inLanguage": "pt-BR",
        "mainEntity": {
            "@type": "ItemList",
            "itemListElement": [
                {
                    "@type": "ListItem",
                    "position": idx,
                    "url": f"https://hsnlabs.ai/vagas/{j['slug']}/",
                    "name": f"{j['title_pt']} · {j['company_short']}",
                }
                for idx, j in enumerate(jobs, 1)
            ],
        },
    }
    pt = re.sub(r'\s*<!-- Vagas Collection & Breadcrumb Schema\.org -->.*?<!-- /Vagas Collection & Breadcrumb Schema\.org -->', '', pt, flags=re.S)
    pt_hub_schemas = (
        '\n  <!-- Vagas Collection & Breadcrumb Schema.org -->\n'
        '  <script type="application/ld+json">\n'
        + json.dumps(pt_collection_ld, ensure_ascii=False, indent=2)
        + '\n  </script>\n'
        + build_breadcrumb_ld([("hsnlabs", "https://hsnlabs.ai/"), ("Vagas", "https://hsnlabs.ai/vagas/")])
        + '\n  <!-- /Vagas Collection & Breadcrumb Schema.org -->'
    )
    pt = pt.replace('  <!-- Apollo Website Visitor Tracking -->', pt_hub_schemas + '\n\n  <!-- Apollo Website Visitor Tracking -->', 1)

    pt = pt.replace(
        "Oportunidades na hsnlabs, posições abertas em empresas parceiras e um mural independente de vagas selecionadas para quem constrói agentes de IA.",
        "Curadoria semanal de vagas técnicas em engenharia agêntica fora do óbvio e Banco de Talentos contínuo para futuras demandas na hsnlabs e parceiros.",
    )

    # Substitui seção #vagas inteira pelos 2 cards enxutos no mesmo padrao do mural
    pt_vagas_section = '''  <!-- BANCO DE TALENTOS HSNLABS E REDE PARCEIRA -->
  <section class="section-block section-alt" id="vagas" style="padding: 76px 0;">
    <div class="container">
      <div style="text-align: center; max-width: 760px; margin: 0 auto 44px auto;">
        <h2 style="font-family: var(--font-display); font-size: clamp(2rem, 3.6vw, 2.65rem); font-weight: 700; color: var(--ink); letter-spacing: -0.02em; margin-bottom: 12px;">
          Banco de Talentos
        </h2>
        <p style="font-size: 1.02rem; color: var(--body); line-height: 1.6;">
          Cadastro contínuo para projetos futuros na hsnlabs e indicações diretas em times parceiros.
        </p>
      </div>

      <div class="jobs-grid-2">
        <!-- BANCO DE TALENTOS ENGENHARIA -->
        <div class="card" style="background: #ffffff; border: 1.25px solid #14181F; border-radius: 10px; padding: 24px; display: flex; flex-direction: column; justify-content: space-between; gap: 16px;">
          <div>
            <div style="display: flex; align-items: flex-start; justify-content: space-between; gap: 10px 12px; flex-wrap: wrap; margin-bottom: 14px;">
              <div style="display: flex; align-items: center; gap: 12px; min-width: 210px; flex: 1 1 220px;">
                <img src="/assets/brand/symbol/symbol-square-clean.png" alt="hsnlabs" width="44" height="44" style="width: 44px; height: 44px; border: 1px solid #CBD5E1; border-radius: 6px; flex-shrink: 0; object-fit: cover; background: #52B4FD;" loading="eager" decoding="async">
                <div style="min-width: 0;">
                  <div style="font-size: 0.82rem; font-weight: 600; color: var(--muted);">hsnlabs</div>
                  <h3 style="font-family: var(--font-display); font-size: 1.16rem; font-weight: 700; color: var(--ink); line-height: 1.25;">Engenharia de IA e Agentes</h3>
                </div>
              </div>
            </div>

            <p style="font-size: 0.91rem; color: var(--body); line-height: 1.55; margin-bottom: 14px;">
              Cadastro contínuo para futuras alocações de engenharia na hsnlabs e indicações na nossa rede de clientes.
            </p>

            <div style="background: #F8F9F6; border: 1px solid #E2E8F0; border-radius: 6px; padding: 11px 14px; display: flex; flex-direction: column; gap: 6px; font-size: 0.84rem;">
              <div class="job-meta-row">
                <span class="job-meta-label">Modelo</span>
                <span class="job-meta-val">Cadastro contínuo · Remoto ou Híbrido</span>
              </div>
              <div class="job-meta-row">
                <span class="job-meta-label">Perfis</span>
                <span class="job-meta-val">Júnior a Sênior e FDE</span>
              </div>
              <div class="job-meta-row">
                <span class="job-meta-label">Stack</span>
                <span class="job-meta-val">Python · TypeScript · LangGraph · MCP · Evals</span>
              </div>
            </div>
          </div>
          <div style="display: flex; flex-direction: column; gap: 10px;">
            <a href="/vagas/banco-de-talentos/" class="btn btn-primary" style="width: 100%; text-align: center; justify-content: center; padding: 11px 18px; font-size: 0.9rem;">Ver detalhes e entrar no banco →</a>
          </div>
        </div>

        <!-- BANCO DE TALENTOS ESTAGIO -->
        <div class="card" style="background: #ffffff; border: 1.25px solid #14181F; border-radius: 10px; padding: 24px; display: flex; flex-direction: column; justify-content: space-between; gap: 16px;">
          <div>
            <div style="display: flex; align-items: flex-start; justify-content: space-between; gap: 10px 12px; flex-wrap: wrap; margin-bottom: 14px;">
              <div style="display: flex; align-items: center; gap: 12px; min-width: 210px; flex: 1 1 220px;">
                <img src="/assets/brand/symbol/symbol-square-clean.png" alt="hsnlabs" width="44" height="44" style="width: 44px; height: 44px; border: 1px solid #CBD5E1; border-radius: 6px; flex-shrink: 0; object-fit: cover; background: #52B4FD;" loading="eager" decoding="async">
                <div style="min-width: 0;">
                  <div style="font-size: 0.82rem; font-weight: 600; color: var(--muted);">hsnlabs</div>
                  <h3 style="font-family: var(--font-display); font-size: 1.16rem; font-weight: 700; color: var(--ink); line-height: 1.25;">Estágio em Engenharia de IA</h3>
                </div>
              </div>
            </div>

            <p style="font-size: 0.91rem; color: var(--body); line-height: 1.55; margin-bottom: 14px;">
              Cadastro contínuo para futuras janelas de estágio remoto construindo protótipos, MCP e automações em Python.
            </p>

            <div style="background: #F8F9F6; border: 1px solid #E2E8F0; border-radius: 6px; padding: 11px 14px; display: flex; flex-direction: column; gap: 6px; font-size: 0.84rem;">
              <div class="job-meta-row">
                <span class="job-meta-label">Modelo</span>
                <span class="job-meta-val">Cadastro contínuo · Remoto no Brasil</span>
              </div>
              <div class="job-meta-row">
                <span class="job-meta-label">Perfis</span>
                <span class="job-meta-val">Graduação em Computação ou exatas</span>
              </div>
              <div class="job-meta-row">
                <span class="job-meta-label">Stack</span>
                <span class="job-meta-val">Python · Git · MCP · Testes · LLMs</span>
              </div>
            </div>
          </div>
          <div style="display: flex; flex-direction: column; gap: 10px;">
            <a href="/vagas/estagio-engenharia-ia/" class="btn btn-primary" style="width: 100%; text-align: center; justify-content: center; padding: 11px 18px; font-size: 0.9rem;">Ver detalhes e entrar no banco →</a>
          </div>
        </div>
      </div>
    </div>
  </section>'''

    pt, n_sec_pt = re.subn(
        r'  <!-- VAGAS ABERTAS NA HSNLABS.*?<section class="section-block section-alt" id="vagas".*?</section>',
        pt_vagas_section,
        pt,
        count=1,
        flags=re.S,
    )
    if n_sec_pt == 0:
        pt, n_sec_pt = re.subn(
            r'  <!-- BANCO DE TALENTOS HSNLABS.*?<section class="section-block section-alt" id="vagas".*?</section>',
            pt_vagas_section,
            pt,
            count=1,
            flags=re.S,
        )
    assert n_sec_pt == 1, "Falha ao atualizar secao #vagas PT"

    # Substitui cards do mural por versões enxutas apontando para /vagas/<slug>/
    pt_cards = []
    for j in jobs:
        slug = j["slug"]
        click_evt = f"if(typeof gtag==='function'){{gtag('event','weekly_job_card_click',{{job_slug:'{slug}',company:'{j['company_short']}',locale:'pt-BR'}});}}"
        pt_cards.append(f'''        <div class="card mural-job-card" data-cats="{j['filter_cats']}" style="background: #ffffff; border: 1.25px solid #14181F; border-radius: 10px; padding: 24px; display: flex; flex-direction: column; justify-content: space-between; gap: 16px;">
          <div>
            <div style="display: flex; align-items: flex-start; justify-content: space-between; gap: 10px 12px; flex-wrap: wrap; margin-bottom: 14px;">
              <div style="display: flex; align-items: center; gap: 12px; min-width: 210px; flex: 1 1 220px;">
                <img src="{j['logo']}" alt="{html.escape(j['company_short'])}" width="44" height="44" style="width: 44px; height: 44px; border: 1px solid #CBD5E1; border-radius: 6px; flex-shrink: 0; object-fit: contain; background: #ffffff;" loading="eager" decoding="async">
                <div style="min-width: 0;">
                  <div style="font-size: 0.82rem; font-weight: 600; color: var(--muted);">{html.escape(j['company_short'])}</div>
                  <h3 style="font-family: var(--font-display); font-size: 1.16rem; font-weight: 700; color: var(--ink); line-height: 1.25;">{html.escape(j['title_pt'])}</h3>
                </div>
              </div>
            </div>

            <p style="font-size: 0.91rem; color: var(--body); line-height: 1.55; margin-bottom: 14px;">
              {html.escape(j['summary_pt'])}
            </p>

            <div style="background: #F8F9F6; border: 1px solid #E2E8F0; border-radius: 6px; padding: 11px 14px; display: flex; flex-direction: column; gap: 6px; font-size: 0.84rem;">
              <div class="job-meta-row">
                <span class="job-meta-label">Modelo</span>
                <span class="job-meta-val">{html.escape(j['loc_pt'])}</span>
              </div>
              <div class="job-meta-row">
                <span class="job-meta-label">Stack</span>
                <span class="job-meta-val">{html.escape(j['stack_short'])}</span>
              </div>
              <div class="job-meta-row">
                <span class="job-meta-label">Publicação</span>
                <span class="job-meta-val" style="font-family: 'JetBrains Mono', monospace; font-size: 0.8rem; font-weight: 600;">{html.escape(j['published_pt'])}</span>
              </div>
            </div>
          </div>
          <div style="display: flex; flex-direction: column; gap: 10px;">
            <a href="/vagas/{slug}/" onclick="{click_evt}" class="btn btn-primary" style="width: 100%; text-align: center; justify-content: center; padding: 11px 18px; font-size: 0.9rem;">Ver detalhes e candidatar-se →</a>
          </div>
        </div>''')

    # Atualiza carimbo único logo abaixo do título Vagas da Semana: Agentic AI
    pt = re.sub(
        r'(<h2[^>]*>\s*Vagas da Semana: Agentic AI\s*</h2>\s*)(?:<div class="mural-updated-stamp"[^>]*>.*?</div>\s*)?(<p[^>]*>)',
        lambda m: m.group(1) + f'<div class="mural-updated-stamp" style="font-family: \'JetBrains Mono\', monospace; font-size: 0.78rem; color: var(--muted); margin-bottom: 12px;">Última vez atualizado em {upd_pt}</div>\n        ' + m.group(2),
        pt,
        count=1,
        flags=re.S,
    )

    pt, n_grid_pt = re.subn(
        r'(<section[^>]*id="mural"[^>]*>.*?<div class="jobs-grid-2">).*?(\n\s*</div>\s*\n\s*<div class="mural-pagination-bar")',
        lambda m: m.group(1) + "\n" + "\n\n".join(pt_cards) + "\n" + m.group(2),
        pt,
        count=1,
        flags=re.S,
    )
    assert n_grid_pt == 1, "Falha ao atualizar grid mural PT"
    assert pt.count("Última vez atualizado em") == 1, f"PT timestamp count={pt.count('Última vez atualizado em')}, esperado 1!"
    assert 'id="empresas"' in pt and 'id="comunidade"' in pt and 'id="vagas"' in pt, "Secao faltando em vagas/index.html"
    pt = pt.replace(
        "entry.1303252941=Nenhuma+das+vagas+abertas+%C2%B7+Aplicar+para+o+Banco+de+Talentos",
        "entry.1303252941=Banco+de+Talentos+%C2%B7+Engenharia+de+IA",
    )
    pt_p.write_text(pt, encoding="utf-8")

    # --- EN: /en/careers/index.html ---
    en_p = SITE_DIR / "en" / "careers" / "index.html"
    en = en_p.read_text(encoding="utf-8")

    en = re.sub(
        r'<div class="hero-actions"[^>]*>.*?</div>',
        '''<div class="hero-actions" style="display: flex; gap: 12px; justify-content: center; align-items: center; flex-wrap: wrap;">
        <a href="#board" class="btn btn-primary" style="padding: 15px 30px; font-size: 1rem;">Jobs of the Week: Agentic AI</a>
        <a href="#roles" class="btn btn-outline" style="padding: 15px 24px; font-size: 1rem;">Talent Pool</a>
        <a href="#hiring" class="btn btn-outline" style="padding: 15px 24px; font-size: 1rem;">Post a Role</a>
      </div>''',
        en,
        count=1,
        flags=re.S,
    )
    en_title = "Jobs of the Week: Agentic AI & Talent Pool · hsnlabs"
    en_desc = "Weekly off-radar Agentic AI engineering roles across Brazil and global USD remote plus continuous Talent Pool at hsnlabs."
    en_og = "https://hsnlabs.ai/assets/images/og/vagas/og-careers-en.png"
    en_og_alt = "hsnlabs Jobs of the Week: Agentic AI and Talent Pool"
    en = re.sub(r"<title>.*?</title>", f"<title>{en_title}</title>", en, count=1, flags=re.S)
    en = re.sub(r'<meta property="og:title" content="[^"]*">', f'<meta property="og:title" content="{en_title}">', en, count=1)
    en = re.sub(r'<meta name="twitter:title" content="[^"]*">', f'<meta name="twitter:title" content="{en_title}">', en, count=1)
    en = re.sub(r'<meta property="og:description" content="[^"]*">', f'<meta property="og:description" content="{en_desc}">', en, count=1)
    en = re.sub(r'<meta name="twitter:description" content="[^"]*">', f'<meta name="twitter:description" content="{en_desc}">', en, count=1)
    en = re.sub(r'<meta name="description" content="[^"]*">', f'<meta name="description" content="{en_desc}">', en, count=1)
    en = re.sub(r'<meta property="og:image" content="[^"]*">', f'<meta property="og:image" content="{en_og}">', en, count=1)
    en = re.sub(r'<meta name="twitter:image" content="[^"]*">', f'<meta name="twitter:image" content="{en_og}">', en, count=1)
    en = inject_social_and_seo_tags(en, lang="en", og_image_alt=en_og_alt)

    en_collection_ld = {
        "@context": "https://schema.org",
        "@type": "CollectionPage",
        "name": en_title,
        "description": en_desc,
        "url": "https://hsnlabs.ai/en/careers/",
        "inLanguage": "en",
        "mainEntity": {
            "@type": "ItemList",
            "itemListElement": [
                {
                    "@type": "ListItem",
                    "position": idx,
                    "url": f"https://hsnlabs.ai/en/careers/{j['slug']}/",
                    "name": f"{j['title_en']} · {j['company_short']}",
                }
                for idx, j in enumerate(jobs, 1)
            ],
        },
    }
    en = re.sub(r'\s*<!-- Vagas Collection & Breadcrumb Schema\.org -->.*?<!-- /Vagas Collection & Breadcrumb Schema\.org -->', '', en, flags=re.S)
    en_hub_schemas = (
        '\n  <!-- Vagas Collection & Breadcrumb Schema.org -->\n'
        '  <script type="application/ld+json">\n'
        + json.dumps(en_collection_ld, ensure_ascii=False, indent=2)
        + '\n  </script>\n'
        + build_breadcrumb_ld([("hsnlabs", "https://hsnlabs.ai/en/"), ("Careers", "https://hsnlabs.ai/en/careers/")])
        + '\n  <!-- /Vagas Collection & Breadcrumb Schema.org -->'
    )
    en = en.replace('  <!-- Apollo Website Visitor Tracking -->', en_hub_schemas + '\n\n  <!-- Apollo Website Visitor Tracking -->', 1)

    en = en.replace(
        "Open roles at hsnlabs, partner opportunities, and an independent board of curated positions for engineers building AI agents.",
        "Weekly off-radar technical roles in agentic engineering plus a continuous Talent Pool for upcoming hsnlabs projects and partner referrals.",
    )

    en_roles_section = '''  <!-- TALENT POOL -->
  <section class="section-block section-alt" id="roles" style="padding: 76px 0;">
    <div class="container">
      <div style="text-align: center; max-width: 760px; margin: 0 auto 44px auto;">
        <h2 style="font-family: var(--font-display); font-size: clamp(2rem, 3.6vw, 2.65rem); font-weight: 700; color: var(--ink); letter-spacing: -0.02em; margin-bottom: 12px;">
          Talent Pool
        </h2>
        <p style="font-size: 1.02rem; color: var(--body); line-height: 1.6;">
          Continuous registry for upcoming hsnlabs agent engineering projects and partner team referrals.
        </p>
      </div>

      <div class="jobs-grid-2">
        <!-- TALENT POOL ENGINEERING -->
        <div class="card" style="background: #ffffff; border: 1.25px solid #14181F; border-radius: 10px; padding: 24px; display: flex; flex-direction: column; justify-content: space-between; gap: 16px;">
          <div>
            <div style="display: flex; align-items: flex-start; justify-content: space-between; gap: 10px 12px; flex-wrap: wrap; margin-bottom: 14px;">
              <div style="display: flex; align-items: center; gap: 12px; min-width: 210px; flex: 1 1 220px;">
                <img src="/assets/brand/symbol/symbol-square-clean.png" alt="hsnlabs" width="44" height="44" style="width: 44px; height: 44px; border: 1px solid #CBD5E1; border-radius: 6px; flex-shrink: 0; object-fit: cover; background: #52B4FD;" loading="eager" decoding="async">
                <div style="min-width: 0;">
                  <div style="font-size: 0.82rem; font-weight: 600; color: var(--muted);">hsnlabs</div>
                  <h3 style="font-family: var(--font-display); font-size: 1.16rem; font-weight: 700; color: var(--ink); line-height: 1.25;">AI &amp; Agent Engineering</h3>
                </div>
              </div>
            </div>

            <p style="font-size: 0.91rem; color: var(--body); line-height: 1.55; margin-bottom: 14px;">
              Continuous registry for future hsnlabs client engagements and direct engineering referrals across partner teams.
            </p>

            <div style="background: #F8F9F6; border: 1px solid #E2E8F0; border-radius: 6px; padding: 11px 14px; display: flex; flex-direction: column; gap: 6px; font-size: 0.84rem;">
              <div class="job-meta-row">
                <span class="job-meta-label">Model</span>
                <span class="job-meta-val">Continuous Registry · Remote or Hybrid</span>
              </div>
              <div class="job-meta-row">
                <span class="job-meta-label">Tracks</span>
                <span class="job-meta-val">Junior to Senior &amp; FDE</span>
              </div>
              <div class="job-meta-row">
                <span class="job-meta-label">Stack</span>
                <span class="job-meta-val">Python · TypeScript · LangGraph · MCP · Evals</span>
              </div>
            </div>
          </div>
          <div style="display: flex; flex-direction: column; gap: 10px;">
            <a href="/en/careers/talent-pool/" class="btn btn-primary" style="width: 100%; text-align: center; justify-content: center; padding: 11px 18px; font-size: 0.9rem;">View details &amp; join pool →</a>
          </div>
        </div>

        <!-- INTERNSHIP TALENT POOL -->
        <div class="card" style="background: #ffffff; border: 1.25px solid #14181F; border-radius: 10px; padding: 24px; display: flex; flex-direction: column; justify-content: space-between; gap: 16px;">
          <div>
            <div style="display: flex; align-items: flex-start; justify-content: space-between; gap: 10px 12px; flex-wrap: wrap; margin-bottom: 14px;">
              <div style="display: flex; align-items: center; gap: 12px; min-width: 210px; flex: 1 1 220px;">
                <img src="/assets/brand/symbol/symbol-square-clean.png" alt="hsnlabs" width="44" height="44" style="width: 44px; height: 44px; border: 1px solid #CBD5E1; border-radius: 6px; flex-shrink: 0; object-fit: cover; background: #52B4FD;" loading="eager" decoding="async">
                <div style="min-width: 0;">
                  <div style="font-size: 0.82rem; font-weight: 600; color: var(--muted);">hsnlabs</div>
                  <h3 style="font-family: var(--font-display); font-size: 1.16rem; font-weight: 700; color: var(--ink); line-height: 1.25;">AI Engineering Internship</h3>
                </div>
              </div>
            </div>

            <p style="font-size: 0.91rem; color: var(--body); line-height: 1.55; margin-bottom: 14px;">
              Continuous registry for upcoming remote internship cohorts building Python prototypes, MCP tools, and evals.
            </p>

            <div style="background: #F8F9F6; border: 1px solid #E2E8F0; border-radius: 6px; padding: 11px 14px; display: flex; flex-direction: column; gap: 6px; font-size: 0.84rem;">
              <div class="job-meta-row">
                <span class="job-meta-label">Model</span>
                <span class="job-meta-val">Continuous Registry · Remote in Brazil</span>
              </div>
              <div class="job-meta-row">
                <span class="job-meta-label">Tracks</span>
                <span class="job-meta-val">Enrolled CS &amp; STEM Undergrads</span>
              </div>
              <div class="job-meta-row">
                <span class="job-meta-label">Stack</span>
                <span class="job-meta-val">Python · Git · MCP · Tests · LLMs</span>
              </div>
            </div>
          </div>
          <div style="display: flex; flex-direction: column; gap: 10px;">
            <a href="/en/careers/ai-engineering-intern/" class="btn btn-primary" style="width: 100%; text-align: center; justify-content: center; padding: 11px 18px; font-size: 0.9rem;">View details &amp; join pool →</a>
          </div>
        </div>
      </div>
    </div>
  </section>'''

    en, n_sec_en = re.subn(
        r'  <!-- OPEN ROLES -->\s*<section class="section-block section-alt" id="roles".*?</section>',
        en_roles_section,
        en,
        count=1,
        flags=re.S,
    )
    if n_sec_en == 0:
        en, n_sec_en = re.subn(
            r'  <!-- TALENT POOL -->\s*<section class="section-block section-alt" id="roles".*?</section>',
            en_roles_section,
            en,
            count=1,
            flags=re.S,
        )
    assert n_sec_en == 1, "Falha ao atualizar secao #roles EN"

    en_cards = []
    for j in jobs:
        slug = j["slug"]
        click_evt = f"if(typeof gtag==='function'){{gtag('event','weekly_job_card_click',{{job_slug:'{slug}',company:'{j['company_short']}',locale:'en'}});}}"
        en_cards.append(f'''        <div class="card mural-job-card" data-cats="{j['filter_cats']}" style="background: #ffffff; border: 1.25px solid #14181F; border-radius: 10px; padding: 24px; display: flex; flex-direction: column; justify-content: space-between; gap: 16px;">
          <div>
            <div style="display: flex; align-items: flex-start; justify-content: space-between; gap: 10px 12px; flex-wrap: wrap; margin-bottom: 14px;">
              <div style="display: flex; align-items: center; gap: 12px; min-width: 210px; flex: 1 1 220px;">
                <img src="{j['logo']}" alt="{html.escape(j['company_short'])}" width="44" height="44" style="width: 44px; height: 44px; border: 1px solid #CBD5E1; border-radius: 6px; flex-shrink: 0; object-fit: contain; background: #ffffff;" loading="eager" decoding="async">
                <div style="min-width: 0;">
                  <div style="font-size: 0.82rem; font-weight: 600; color: var(--muted);">{html.escape(j['company_short'])}</div>
                  <h3 style="font-family: var(--font-display); font-size: 1.16rem; font-weight: 700; color: var(--ink); line-height: 1.25;">{html.escape(j['title_en'])}</h3>
                </div>
              </div>
            </div>

            <p style="font-size: 0.91rem; color: var(--body); line-height: 1.55; margin-bottom: 14px;">
              {html.escape(j['summary_en'])}
            </p>

            <div style="background: #F8F9F6; border: 1px solid #E2E8F0; border-radius: 6px; padding: 11px 14px; display: flex; flex-direction: column; gap: 6px; font-size: 0.84rem;">
              <div class="job-meta-row">
                <span class="job-meta-label">Work model</span>
                <span class="job-meta-val">{html.escape(j['loc_en'])}</span>
              </div>
              <div class="job-meta-row">
                <span class="job-meta-label">Stack</span>
                <span class="job-meta-val">{html.escape(j['stack_short'])}</span>
              </div>
              <div class="job-meta-row">
                <span class="job-meta-label">Published</span>
                <span class="job-meta-val" style="font-family: 'JetBrains Mono', monospace; font-size: 0.8rem; font-weight: 600;">{html.escape(j['published_en'])}</span>
              </div>
            </div>
          </div>
          <div style="display: flex; flex-direction: column; gap: 10px;">
            <a href="/en/careers/{slug}/" onclick="{click_evt}" class="btn btn-primary" style="width: 100%; text-align: center; justify-content: center; padding: 11px 18px; font-size: 0.9rem;">View details &amp; apply →</a>
          </div>
        </div>''')

    en = re.sub(
        r'(<h2[^>]*>\s*Jobs of the Week: Agentic AI\s*</h2>\s*)(?:<div class="mural-updated-stamp"[^>]*>.*?</div>\s*)?(<p[^>]*>)',
        lambda m: m.group(1) + f'<div class="mural-updated-stamp" style="font-family: \'JetBrains Mono\', monospace; font-size: 0.78rem; color: var(--muted); margin-bottom: 12px;">Last updated {upd_en}</div>\n        ' + m.group(2),
        en,
        count=1,
        flags=re.S,
    )

    en, n_grid_en = re.subn(
        r'(<section[^>]*id="board"[^>]*>.*?<div class="jobs-grid-2">).*?(\n\s*</div>\s*\n\s*<div class="mural-pagination-bar")',
        lambda m: m.group(1) + "\n" + "\n\n".join(en_cards) + "\n" + m.group(2),
        en,
        count=1,
        flags=re.S,
    )
    assert n_grid_en == 1, "Falha ao atualizar grid mural EN"
    assert en.count("Last updated") == 1, f"EN timestamp count={en.count('Last updated')}, esperado 1!"
    assert 'id="hiring"' in en and 'id="community"' in en and 'id="roles"' in en, "Secao faltando em en/careers/index.html"
    en = en.replace(
        "entry.1303252941=Nenhuma+das+vagas+abertas+%C2%B7+Aplicar+para+o+Banco+de+Talentos",
        "entry.1303252941=Banco+de+Talentos+%C2%B7+Engenharia+de+IA",
    )
    en_p.write_text(en, encoding="utf-8")

    # --- Markdown index PT e EN ---
    md_pt_jobs = "\n".join(
        f"- [{j['title_pt']} · {j['company_short']}](https://hsnlabs.ai/vagas/{j['slug']}/) · {j['loc_pt']} · {j['stack_short']} · Publicação {j['published_pt']}"
        for j in jobs
    )
    (SITE_DIR / "vagas" / "index.md").write_text(
        f"""---
title: "Vagas para o mercado de engenharia agêntica · hsnlabs"
description: "Vagas da semana em Agentic AI fora do óbvio e Banco de Talentos contínuo para engenheiros e estagiários de IA na rede hsnlabs."
url: "https://hsnlabs.ai/vagas/"
lang: "pt-BR"
---

# Vagas para o mercado de engenharia agêntica

Curadoria semanal de vagas técnicas em Agentic AI e Banco de Talentos contínuo da hsnlabs.

## Banco de Talentos · hsnlabs e Parceiros

- [Banco de Talentos · Engenharia de IA e Agentes](https://hsnlabs.ai/vagas/banco-de-talentos/) · Cadastro contínuo para perfis Júnior a Sênior e FDE
- [Banco de Talentos · Estágio em Engenharia de IA](https://hsnlabs.ai/vagas/estagio-engenharia-ia/) · Cadastro contínuo para futuras janelas de estágio

## Vagas da Semana: Agentic AI

{md_pt_jobs}
""",
        encoding="utf-8",
    )

    md_en_jobs = "\n".join(
        f"- [{j['title_en']} · {j['company_short']}](https://hsnlabs.ai/en/careers/{j['slug']}/) · {j['loc_en']} · {j['stack_short']} · Published {j['published_en']}"
        for j in jobs
    )
    (SITE_DIR / "en" / "careers" / "index.md").write_text(
        f"""---
title: "Careers across the agentic engineering market · hsnlabs"
description: "Weekly off-radar Agentic AI engineering roles and continuous Talent Pool at hsnlabs."
url: "https://hsnlabs.ai/en/careers/"
lang: "en"
---

# Careers across the agentic engineering market

Weekly off-radar technical roles in Agentic AI and continuous hsnlabs Talent Pool.

## Talent Pool · hsnlabs & Partner Network

- [Talent Pool · AI & Agent Engineering](https://hsnlabs.ai/en/careers/talent-pool/) · Continuous registry from Junior to Senior & FDE
- [Talent Pool · AI Engineering Internship](https://hsnlabs.ai/en/careers/ai-engineering-intern/) · Continuous registry for upcoming cohorts

## Jobs of the Week: Agentic AI

{md_en_jobs}
""",
        encoding="utf-8",
    )


def update_routes_map_and_supporting_files(data):
    jobs = data["jobs"]
    routes_path = SITE_DIR / "i18n" / "routes-map.json"
    rmap = json.loads(routes_path.read_text(encoding="utf-8"))

    # Remove rotas fantasmas antigas e entradas weekly antigas
    pages = [
        r for r in rmap["site_pages"]
        if r.get("id") not in {"site_careers_ai_engineer_jr", "site_careers_fde"}
        and not r.get("id", "").startswith("site_weekly_job_")
        and r.get("id") != "site_careers_banco_talentos"
    ]

    # Atualiza site_careers e site_careers_estagio
    for r in pages:
        if r.get("id") == "site_careers":
            r["title_en"] = "Jobs of the Week: Agentic AI & Talent Pool · hsnlabs"
            r["title_pt"] = "Vagas da Semana: Agentic AI e Banco de Talentos · hsnlabs"
            r["description_en"] = "Weekly off-radar Agentic AI engineering roles across Brazil and global USD remote plus continuous Talent Pool at hsnlabs."
            r["description_pt"] = "Curadoria semanal de vagas técnicas em Agentic AI fora do óbvio no Brasil e em dólar e Banco de Talentos contínuo da hsnlabs."
            r["og_image_en"] = "/assets/images/og/vagas/og-careers-en.png"
            r["og_image_pt"] = "/assets/images/og/vagas/og-vagas-pt.png"
        if r.get("id") == "site_careers_estagio":
            r["title_en"] = "Talent Pool · AI Engineering Internship · hsnlabs"
            r["title_pt"] = "Banco de Talentos · Estágio em Engenharia de IA · hsnlabs"
            r["description_en"] = "Continuous hsnlabs Internship Talent Pool registry for upcoming remote cohorts in Python, MCP, automated evals, and AI agent engineering."
            r["description_pt"] = "Cadastro contínuo no Banco de Talentos de Estágio da hsnlabs para futuras janelas de estágio remoto em Python, MCP, testes automatizados e agentes de IA."
            r["og_image_en"] = "/assets/images/og/vagas/og-intern-pool-en.png"
            r["og_image_pt"] = "/assets/images/og/vagas/og-estagio-ia-pt.png"

    # Insere site_careers_banco_talentos + todas as 8 vagas semanais logo após site_careers_estagio
    insert_idx = next((i + 1 for i, r in enumerate(pages) if r.get("id") == "site_careers_estagio"), len(pages))
    new_entries = [
        {
            "id": "site_careers_banco_talentos",
            "en_path": "/en/careers/talent-pool/",
            "pt_path": "/vagas/banco-de-talentos/",
            "title_en": "Talent Pool · AI & Agent Engineering · hsnlabs",
            "title_pt": "Banco de Talentos · Engenharia de IA e Agentes · hsnlabs",
            "description_en": "Continuous hsnlabs Talent Pool registry for upcoming agentic AI engineering engagements and partner company referrals.",
            "description_pt": "Cadastro contínuo no Banco de Talentos da hsnlabs para futuras alocações e indicações em engenharia agêntica, Python, TypeScript, LangGraph, MCP e evals.",
            "og_image_en": "/assets/images/og/vagas/og-talent-pool-en.png",
            "og_image_pt": "/assets/images/og/vagas/og-banco-talentos-pt.png",
        }
    ]
    for j in jobs:
        slug = j["slug"]
        new_entries.append({
            "id": f"site_weekly_job_{slug.replace('-', '_')}",
            "en_path": f"/en/careers/{slug}/",
            "pt_path": f"/vagas/{slug}/",
            "title_en": f"{j['title_en']} · {j['company_short']} · hsnlabs",
            "title_pt": f"{j['title_pt']} · {j['company_short']} · hsnlabs",
            "description_en": f"{j['title_en']} at {j['company_short']}. {j['loc_en']}. {j['comp_en']}. Stack: {j['stack_short']}.",
            "description_pt": f"Vaga {j['title_pt']} na {j['company_short']}. {j['loc_pt']}. {j['comp_pt']}. Stack: {j['stack_short']}.",
            "og_image_en": f"/assets/images/og/vagas/{slug}-en.png",
            "og_image_pt": f"/assets/images/og/vagas/{slug}-pt.png",
        })

    rmap["site_pages"] = pages[:insert_idx] + new_entries + pages[insert_idx:]
    routes_path.write_text(json.dumps(rmap, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    # Atualiza llms.txt
    llms_path = SITE_DIR / "llms.txt"
    llms = llms_path.read_text(encoding="utf-8")
    weekly_llms = "\n".join(
        f"- [{j['title_pt']} ({j['company_short']})](https://hsnlabs.ai/vagas/{j['slug']}/): {j['summary_pt']}"
        for j in jobs
    )
    new_careers_block = f"""## Open Roles & Careers
- [Vagas para o mercado de engenharia agêntica (PT-BR)](https://hsnlabs.ai/vagas/): Curadoria semanal de vagas técnicas em Agentic AI e Banco de Talentos da hsnlabs atualizado em {data['updated_pt']}.
- [Careers in Agentic Engineering (EN)](https://hsnlabs.ai/en/careers/): Weekly curated AI agent roles and continuous Talent Pool updated {data['updated_en']}.
- [Banco de Talentos · Engenharia de IA e Agentes](https://hsnlabs.ai/vagas/banco-de-talentos/): Continuous talent registry from Junior to Senior and Forward Deployed Engineers.
- [Banco de Talentos · Estágio em Engenharia de IA](https://hsnlabs.ai/vagas/estagio-engenharia-ia/): Continuous undergraduate talent pool for upcoming remote AI engineering internship windows.
{weekly_llms}"""
    llms = re.sub(r"## Open Roles & Careers.*$", new_careers_block, llms, count=1, flags=re.S)
    llms_path.write_text(llms.rstrip() + "\n", encoding="utf-8")

    # Atualiza 404.html com fallback das antigas urls
    f404_path = SITE_DIR / "404.html"
    f404 = f404_path.read_text(encoding="utf-8")
    if "/vagas/ai-engineer-jr" not in f404:
        f404 = f404.replace(
            "      if (norm === '/vagas/estagio-engenharia-de-ia') {\n        if (go('/vagas/estagio-engenharia-ia/')) return;\n      }",
            "      if (norm === '/vagas/estagio-engenharia-de-ia') {\n        if (go('/vagas/estagio-engenharia-ia/')) return;\n      }\n      if (norm === '/vagas/ai-engineer-jr' || norm === '/vagas/forward-deployed-engineer') {\n        if (go('/vagas/banco-de-talentos/')) return;\n      }\n      if (norm === '/en/careers/ai-engineer-jr' || norm === '/en/careers/forward-deployed-engineer') {\n        if (go('/en/careers/talent-pool/')) return;\n      }",
        )
        f404_path.write_text(f404, encoding="utf-8")


def update_test_spec(data):
    spec_path = SITE_DIR / "scripts" / "test_site_i18n_spec.py"
    spec = spec_path.read_text(encoding="utf-8")

    # Constrói novas entradas para PAGES, en_pages, pt_pages, target_files
    job_pages_block = '    {"id": "careers_banco_talentos", "pt": SITE_DIR / "vagas" / "banco-de-talentos" / "index.html", "en": SITE_DIR / "en" / "careers" / "talent-pool" / "index.html", "path_pt": "/vagas/banco-de-talentos/", "path_en": "/en/careers/talent-pool/"},\n'
    for j in data["jobs"]:
        s = j["slug"]
        sid = "weekly_" + s.replace("-", "_")
        job_pages_block += f'    {{"id": "{sid}", "pt": SITE_DIR / "vagas" / "{s}" / "index.html", "en": SITE_DIR / "en" / "careers" / "{s}" / "index.html", "path_pt": "/vagas/{s}/", "path_en": "/en/careers/{s}/"}},\n'

    old_pages_re = re.compile(
        r'    \{"id": "careers_estagio".*?\n(?:    \{"id": "(?:careers_fde|careers_ai_engineer_jr|careers_banco_talentos|weekly_[^"]+)"[^\n]*\n)+',
        re.S,
    )
    estagio_line = '    {"id": "careers_estagio", "pt": SITE_DIR / "vagas" / "estagio-engenharia-ia" / "index.html", "en": SITE_DIR / "en" / "careers" / "ai-engineering-intern" / "index.html", "path_pt": "/vagas/estagio-engenharia-ia/", "path_en": "/en/careers/ai-engineering-intern/"},\n'
    spec, n1 = old_pages_re.subn(estagio_line + job_pages_block, spec, count=1)
    assert n1 == 1, "Falha ao atualizar PAGES em test_site_i18n_spec.py"

    # en_pages footer check
    en_footer_block = '        SITE_DIR / "en" / "careers" / "ai-engineering-intern" / "index.html",\n        SITE_DIR / "en" / "careers" / "talent-pool" / "index.html",\n'
    for j in data["jobs"]:
        en_footer_block += f'        SITE_DIR / "en" / "careers" / "{j["slug"]}" / "index.html",\n'
    old_en_footer_re = re.compile(
        r'        SITE_DIR / "en" / "careers" / "ai-engineering-intern" / "index\.html",\n(?:        SITE_DIR / "en" / "careers" / [^\n]+\n)+(?=(?:        SITE_DIR / "en" / "privacy-policy"))',
        re.S,
    )
    spec, n2 = old_en_footer_re.subn(en_footer_block, spec, count=1)
    assert n2 == 1, "Falha ao atualizar en_pages em test_site_i18n_spec.py"

    # pt_pages footer check
    pt_footer_block = '        SITE_DIR / "vagas" / "estagio-engenharia-ia" / "index.html",\n        SITE_DIR / "vagas" / "banco-de-talentos" / "index.html",\n'
    for j in data["jobs"]:
        pt_footer_block += f'        SITE_DIR / "vagas" / "{j["slug"]}" / "index.html",\n'
    old_pt_footer_re = re.compile(
        r'        SITE_DIR / "vagas" / "estagio-engenharia-ia" / "index\.html",\n(?:        SITE_DIR / "vagas" / [^\n]+\n)+(?=(?:        SITE_DIR / "privacy-policy"))',
        re.S,
    )
    spec, n3 = old_pt_footer_re.subn(pt_footer_block, spec, count=1)
    assert n3 == 1, "Falha ao atualizar pt_pages em test_site_i18n_spec.py"

    # Gate S14 target_files
    s14_block = '        SITE_DIR / "vagas" / "estagio-engenharia-ia" / "index.html",\n        SITE_DIR / "vagas" / "banco-de-talentos" / "index.html",\n'
    for j in data["jobs"]:
        s14_block += f'        SITE_DIR / "vagas" / "{j["slug"]}" / "index.html",\n'
    old_s14_re = re.compile(
        r'        SITE_DIR / "vagas" / "estagio-engenharia-ia" / "index\.html",\n(?:        SITE_DIR / "vagas" / [^\n]+\n)+(?=(?:        SITE_DIR / "agents-swarm"))',
        re.S,
    )
    spec, n4 = old_s14_re.subn(s14_block, spec, count=1)
    assert n4 == 1, "Falha ao atualizar target_files em test_site_i18n_spec.py"

    spec_path.write_text(spec, encoding="utf-8")


def main():
    data = json.loads(DATA_FILE.read_text(encoding="utf-8"))
    if "--skip-og" not in sys.argv:
        build_all_vagas_og_images(data, force=("--force-og" in sys.argv))
    pt_shell, en_shell, footer_pt, footer_en = load_shell_templates()

    # Gera páginas do Banco de Talentos e atualiza Estágio + Redirects
    build_talent_pool_pages(pt_shell, en_shell, footer_pt, footer_en, data)

    # Gera cada vaga semanal PT e EN
    active_slugs = set()
    for job in data["jobs"]:
        slug = job["slug"]
        active_slugs.add(slug)
        for lang in ("pt", "en"):
            base_dir = (SITE_DIR / "vagas" / slug) if lang == "pt" else (SITE_DIR / "en" / "careers" / slug)
            base_dir.mkdir(parents=True, exist_ok=True)
            shell = pt_shell if lang == "pt" else en_shell
            footer = footer_pt if lang == "pt" else footer_en
            page_html = render_weekly_job_page(job, lang, shell, footer, data)
            (base_dir / "index.html").write_text(page_html, encoding="utf-8")
            (base_dir / "index.md").write_text(render_weekly_job_md(job, lang, data), encoding="utf-8")

    # Atualiza página principal /vagas/ e /en/careers/
    update_main_careers_pages(data)

    # Atualiza routes-map.json, llms.txt, 404.html, test_site_i18n_spec.py
    update_routes_map_and_supporting_files(data)
    update_test_spec(data)

    # Roda sync_sitemap.py
    subprocess.run([sys.executable, str(SITE_DIR / "scripts" / "sync_sitemap.py")], check=True, cwd=str(SITE_DIR))
    print(f"OK: {len(data['jobs'])} weekly job pairs + Talent Pool pages generated & sitemap synced.")


if __name__ == "__main__":
    main()
