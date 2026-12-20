#!/usr/bin/env python3
"""
scripts/sync_footer.py — hsnlabs Official Footer Synchronization Engine.

Maintains strict parity across all website routes by treating
components/footer_en.html and components/footer_pt.html as the single source of truth,
and synchronizing the 5-column editorial footer CSS across all pages.
"""

import re
from pathlib import Path

SITE_DIR = Path("/Users/hugosoares/site_hsn_labs")
FOOTER_EN = (SITE_DIR / "components" / "footer_en.html").read_text(encoding="utf-8").strip()
FOOTER_PT = (SITE_DIR / "components" / "footer_pt.html").read_text(encoding="utf-8").strip()

EN_PAGES = [
    SITE_DIR / "en" / "index.html",
    SITE_DIR / "en" / "bootcamp" / "index.html",
    SITE_DIR / "en" / "assessment" / "index.html",
    SITE_DIR / "en" / "advisory" / "index.html",
    SITE_DIR / "en" / "portfolio" / "index.html",
    SITE_DIR / "en" / "leveson" / "index.html",
    SITE_DIR / "en" / "products" / "agents-swarm" / "index.html",
    SITE_DIR / "en" / "products" / "agent-analyzer" / "index.html",
    SITE_DIR / "en" / "products" / "honeycomb-protocol" / "index.html",
    SITE_DIR / "en" / "products" / "honeycomb-protocol" / "whitepaper" / "index.html",
    SITE_DIR / "en" / "products" / "agents-swarm" / "protocol" / "index.html",
    SITE_DIR / "en" / "products" / "stigmergy-mesh" / "index.html",
    SITE_DIR / "en" / "products" / "swarm-self-healing" / "index.html",
    SITE_DIR / "en" / "mcp" / "index.html",
    SITE_DIR / "en" / "langchain" / "index.html",
    SITE_DIR / "en" / "snowflake" / "index.html",
    SITE_DIR / "en" / "databricks" / "index.html",
    SITE_DIR / "en" / "braintrust" / "index.html",
    SITE_DIR / "en" / "canvas" / "index.html",
    SITE_DIR / "en" / "careers" / "index.html",
    SITE_DIR / "en/careers/ai-engineering-intern" / "index.html",
    SITE_DIR / "en/careers/forward-deployed-engineer" / "index.html",
    SITE_DIR / "en/careers/ai-engineer-jr" / "index.html",
    SITE_DIR / "en" / "privacy-policy" / "index.html",
    SITE_DIR / "en" / "modern-slavery-statement" / "index.html",
    SITE_DIR / "404.html",
]

PT_PAGES = [
    SITE_DIR / "index.html",
    SITE_DIR / "bootcamp" / "index.html",
    SITE_DIR / "assessment" / "index.html",
    SITE_DIR / "advisory" / "index.html",
    SITE_DIR / "portfolio" / "index.html",
    SITE_DIR / "leveson" / "index.html",
    SITE_DIR / "produtos" / "agents-swarm" / "index.html",
    SITE_DIR / "produtos" / "agent-analyzer" / "index.html",
    SITE_DIR / "produtos" / "honeycomb-protocol" / "index.html",
    SITE_DIR / "produtos" / "agents-swarm" / "protocolo" / "index.html",
    SITE_DIR / "produtos" / "stigmergy-mesh" / "index.html",
    SITE_DIR / "produtos" / "swarm-self-healing" / "index.html",
    SITE_DIR / "mcp" / "index.html",
    SITE_DIR / "langchain" / "index.html",
    SITE_DIR / "snowflake" / "index.html",
    SITE_DIR / "databricks" / "index.html",
    SITE_DIR / "braintrust" / "index.html",
    SITE_DIR / "canvas" / "index.html",
    SITE_DIR / "vagas" / "index.html",
    SITE_DIR / "vagas/estagio-engenharia-ia" / "index.html",
    SITE_DIR / "vagas/forward-deployed-engineer" / "index.html",
    SITE_DIR / "vagas/ai-engineer-jr" / "index.html",
    SITE_DIR / "privacy-policy" / "index.html",
    SITE_DIR / "modern-slavery-statement" / "index.html",
    SITE_DIR / "agentic_pilot_canvas_v0.4.html",
]

CANONICAL_FOOTER_CSS = """    /* FOOTER */
    .site-footer {
      background: var(--canvas, #F3F4F1);
      border-top: 1.5px solid #14181F;
      padding: 64px 0 36px 0;
      position: relative;
      z-index: 2;
    }

    .footer-grid {
      display: grid;
      grid-template-columns: minmax(190px, 1.35fr) minmax(140px, 0.95fr) minmax(168px, 1.15fr) minmax(165px, 1.12fr) minmax(285px, 2.15fr);
      gap: 24px;
      margin-bottom: 48px;
      align-items: start;
    }

    .footer-subscribe-linkedin {
      margin-top: 16px;
      padding-top: 16px;
      border-top: 1px solid var(--hairline, #CBD5E1);
    }

    .footer-li-header {
      display: flex;
      gap: 10px;
      align-items: center;
      justify-content: space-between;
      flex-wrap: wrap;
    }

    .footer-li-btn:hover {
      background: #D6EEFD !important;
      color: #07090E !important;
    }

    .footer-col-title {
      font-family: var(--font-display, 'Plus Jakarta Sans', sans-serif);
      font-size: 0.74rem;
      font-weight: 700;
      text-transform: uppercase;
      letter-spacing: 0.07em;
      color: var(--ink, #14181F);
      margin-bottom: 16px;
      white-space: nowrap;
    }

    .footer-nav {
      list-style: none;
      display: flex;
      flex-direction: column;
      gap: 10px;
      padding: 0;
      margin: 0;
    }

    .footer-nav a {
      color: var(--muted);
      text-decoration: none;
      font-size: 0.86rem;
      line-height: 1.35;
      transition: color 0.15s ease;
      display: inline-block;
      white-space: nowrap;
    }

    .footer-nav a:hover {
      color: var(--ink);
    }

    .footer-bottom {
      border-top: 1px solid var(--hairline, #CBD5E1);
      padding-top: 24px;
      display: flex;
      justify-content: space-between;
      align-items: center;
      gap: 16px;
      font-size: 0.82rem;
      color: var(--muted);
      font-family: var(--font-sans);
    }

    .footer-bottom-left {
      display: flex;
      align-items: center;
      gap: 20px;
      flex-wrap: wrap;
    }

    .footer-bottom-sep {
      width: 1px;
      height: 14px;
      background: var(--hairline, #CBD5E1);
      flex-shrink: 0;
    }

    .footer-bottom-links {
      display: flex;
      align-items: center;
      gap: 20px;
    }

    .footer-bottom-links a {
      color: var(--muted);
      text-decoration: none;
      font-size: 0.82rem;
      font-family: var(--font-sans);
      transition: color 0.15s ease;
    }

    .footer-bottom-links a:hover {
      color: var(--ink);
    }

    .footer-social-row {
      display: flex;
      align-items: center;
      gap: 4px;
      flex-wrap: nowrap;
    }

    .footer-social-icon {
      color: var(--muted);
      display: inline-flex;
      align-items: center;
      justify-content: center;
      width: 34px;
      height: 34px;
      border-radius: 8px;
      border: 1.25px solid transparent;
      transition: color 0.15s ease, background 0.15s ease, border-color 0.15s ease;
      flex-shrink: 0;
    }

    .footer-social-icon:hover {
      color: #07090E;
      background: #D6EEFD;
      border-color: #14181F;
    }

    @media (max-width: 1140px) {
      .footer-grid {
        grid-template-columns: minmax(170px, 1.35fr) minmax(135px, 0.95fr) minmax(160px, 1.15fr) minmax(155px, 1.1fr);
        gap: 32px 24px;
      }
      .footer-col-subscribe {
        grid-column: 1 / -1;
        display: grid;
        grid-template-columns: 1fr 1fr;
        gap: 32px;
        align-items: start;
        padding-top: 24px;
        border-top: 1px solid var(--hairline);
      }
      .footer-subscribe-linkedin {
        margin-top: 0;
        padding-top: 0;
        border-top: none;
      }
      .footer-bottom-left {
        flex-direction: column;
        align-items: flex-start;
        gap: 8px;
      }
      .footer-bottom-sep {
        display: none;
      }
    }

    @media (max-width: 900px) {
      input:not([type="checkbox"]):not([type="radio"]),
      select,
      textarea,
      .footer-newsletter-form input[type="email"] {
        font-size: 16px !important;
      }
      .footer-grid {
        grid-template-columns: 1fr 1fr;
        gap: 32px;
      }
      .footer-col-brand,
      .footer-col-subscribe {
        grid-column: 1 / -1;
      }
      .footer-col-subscribe {
        grid-template-columns: 1fr;
        gap: 20px;
      }
      .footer-subscribe-linkedin {
        padding-top: 16px;
        border-top: 1px solid var(--hairline);
      }
      .footer-bottom {
        flex-direction: column;
        align-items: flex-start;
        gap: 18px;
      }
    }

    @media (max-width: 768px) {
      .nav-menu,
      .header-github-link {
        display: none !important;
      }
      .header-container,
      .header-nav .container {
        padding-left: 16px !important;
        padding-right: 16px !important;
      }
      .header-actions {
        gap: 8px !important;
      }
      .header-actions .btn,
      .header-container .btn {
        padding: 6px 10px !important;
        font-size: 0.72rem !important;
        white-space: nowrap !important;
        flex-shrink: 0 !important;
      }
      .brand-logo-img {
        height: 26px !important;
        width: auto !important;
      }
    }

    @media (max-width: 640px) {
      html, body {
        overflow-x: hidden !important;
        max-width: 100vw !important;
      }
      .header-github-link {
        display: none !important;
      }
      .site-footer {
        padding: 48px 0 32px 0;
      }
      .footer-grid {
        grid-template-columns: 1.08fr 0.92fr !important;
        gap: 26px 16px !important;
        margin-bottom: 32px;
      }
      .footer-col-brand,
      .footer-col-office,
      .footer-col-subscribe {
        grid-column: 1 / -1 !important;
      }
      .footer-nav a {
        white-space: normal;
        font-size: 0.82rem;
        line-height: 1.35;
      }
      .footer-newsletter-form input[type="email"] {
        font-size: 16px !important;
      }
      .footer-bottom-left {
        flex-direction: column;
        align-items: flex-start;
        gap: 12px;
      }
      .footer-bottom-sep {
        display: none;
      }
      .footer-bottom-links {
        flex-wrap: wrap;
        gap: 14px;
      }
      .footer-social-row {
        flex-wrap: nowrap;
        gap: 3px;
      }
      .footer-social-icon {
        width: 34px;
        height: 34px;
      }
    }
    @media (max-width: 355px) {
      .footer-social-row {
        flex-wrap: wrap;
      }
    }
    /* END FOOTER */"""


def sync_page_footer(file_path: Path, canonical_footer: str) -> bool:
    if not file_path.exists():
        print(f"WARN: Arquivo nao encontrado: {file_path}")
        return False

    content = file_path.read_text(encoding="utf-8")

    # 1. Replace <footer class="site-footer">...</footer>
    new_content, count = re.subn(
        r'<footer class="site-footer">.*?</footer>',
        canonical_footer,
        content,
        flags=re.DOTALL,
    )
    if count == 0:
        print(f'ERRO: Nenhuma tag <footer class="site-footer"> encontrada em {file_path}')
        return False

    # 2. Replace primary footer CSS block in <style> (including any previously injected media blocks)
    css_patterns = [
        r'[ \t]*/\*\s*FOOTER\s*\*/[\s\S]*?/\*\s*END FOOTER\s*\*/',
        r'[ \t]*/\*\s*(?:FOOTER|RODAPÉ|Site Footer Styles)\s*\*/[\s\S]*?(?:\s*@media\s*\(max-width:\s*980px\)[\s\S]*?\.footer-social-row\s*\{\s*flex-wrap:\s*wrap;\s*gap:\s*4px;\s*\}\s*\})+',
        r'[ \t]*/\*\s*(?:FOOTER|RODAPÉ|Site Footer Styles)\s*\*/[\s\S]*?\.footer-social-icon:hover\s*\{[^}]*\}',
        r'[ \t]*/\*\s*(?:FOOTER|RODAPÉ|Site Footer Styles)\s*\*/[\s\S]*?\.footer-bottom-links a:hover\s*\{[^}]*\}',
    ]
    replaced_css = False
    for pat in css_patterns:
        if re.search(pat, new_content):
            new_content = re.sub(pat, CANONICAL_FOOTER_CSS, new_content, count=1)
            replaced_css = True
            break

    if not replaced_css:
        print(f"WARN: Bloco CSS de footer nao localizado por padrao em {file_path}")

    if new_content != content:
        file_path.write_text(new_content, encoding="utf-8")
        print(f"OK: Atualizado {file_path.relative_to(SITE_DIR)}")
        return True
    else:
        print(f"SKIP (ja atualizado): {file_path.relative_to(SITE_DIR)}")
        return False


def main():
    print("=== SINCRONIZANDO RODAPES hsnlabs ===")
    print("\n--- Paginas em Ingles (EN) ---")
    en_updated = sum(sync_page_footer(p, FOOTER_EN) for p in EN_PAGES)

    print("\n--- Paginas em Portugues (PT) ---")
    pt_updated = sum(sync_page_footer(p, FOOTER_PT) for p in PT_PAGES)

    print(f"\nConcluido! {en_updated} paginas EN e {pt_updated} paginas PT modificadas.")


if __name__ == "__main__":
    main()
