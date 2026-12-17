#!/usr/bin/env python3
"""
scripts/sync_event_ribbon.py — Global Meetup #01 Top Announcement Ribbon (Option A).

Injects/updates the Paper Wireframe UI top announcement strip across all active
HTML pages in ~/site_hsn_labs (PT-BR and EN routes, including /vagas/ and /canvas/),
respecting Gate S1-S14 invariants (zero parentheses, zero box-shadow, zero blur).
"""

import argparse
import re
from pathlib import Path

SITE_DIR = Path("/Users/hugosoares/site_hsn_labs")

STYLE_BLOCK = """  <style id="hsn-event-ribbon-style">
    .hsn-event-ribbon {
      position: relative;
      z-index: 101;
      width: 100%;
      max-width: 100%;
      box-sizing: border-box;
      background: #14181F;
      color: #F3F4F1;
      border-bottom: 1.5px solid #14181F;
      padding: 9px 52px;
      display: flex;
      align-items: center;
      justify-content: center;
      flex-wrap: wrap;
      gap: 6px 12px;
      font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
      font-size: 0.84rem;
      line-height: 1.35;
    }
    .hsn-event-ribbon[hidden] {
      display: none !important;
    }
    .hsn-event-ribbon-badge {
      display: inline-flex;
      align-items: center;
      gap: 6px;
      font-family: 'JetBrains Mono', ui-monospace, monospace;
      font-size: 0.72rem;
      font-weight: 600;
      background: #07090E;
      color: #F3F4F1;
      border: 1px solid #52B4FD;
      border-radius: 6px;
      padding: 3px 8px;
      white-space: nowrap;
      flex-shrink: 0;
    }
    .hsn-event-ribbon-detail {
      color: #CBD5E1;
      font-weight: 400;
    }
    .hsn-event-ribbon-dot {
      width: 7px;
      height: 7px;
      border-radius: 50%;
      background: #10B981;
      display: inline-block;
      flex-shrink: 0;
      animation: hsnRibbonPulse 1.9s ease-in-out infinite;
    }
    @keyframes hsnRibbonPulse {
      0%, 100% { opacity: 1; transform: scale(1); }
      50% { opacity: 0.45; transform: scale(0.8); }
    }
    .hsn-event-ribbon-copy {
      color: #F3F4F1;
      font-weight: 500;
    }
    .hsn-event-ribbon-cta {
      color: #52B4FD;
      font-weight: 600;
      text-decoration: none;
      white-space: nowrap;
      display: inline-flex;
      align-items: center;
      gap: 4px;
      border-bottom: 1px solid rgba(82, 180, 253, 0.55);
      padding-bottom: 1px;
      flex-shrink: 0;
    }
    .hsn-event-ribbon-cta:hover {
      color: #FFFFFF;
      border-bottom-color: #FFFFFF;
    }
    .hsn-event-ribbon-close {
      position: absolute;
      right: 12px;
      top: 50%;
      transform: translateY(-50%);
      background: transparent;
      border: 1px solid rgba(243, 244, 241, 0.28);
      border-radius: 6px;
      color: #CBD5E1;
      width: 24px;
      height: 24px;
      display: inline-flex;
      align-items: center;
      justify-content: center;
      cursor: pointer;
      font-size: 0.92rem;
      line-height: 1;
      padding: 0;
    }
    .hsn-event-ribbon-close:hover {
      background: rgba(255, 255, 255, 0.14);
      color: #FFFFFF;
    }
    @media (max-width: 640px) {
      .hsn-event-ribbon {
        padding: 8px 42px 9px 12px;
        justify-content: flex-start;
        font-size: 0.76rem;
        gap: 6px 10px;
      }
      .hsn-event-ribbon-badge {
        order: 1;
      }
      .hsn-event-ribbon-cta {
        order: 2;
      }
      .hsn-event-ribbon-copy {
        order: 3;
        width: 100%;
      }
      .hsn-event-ribbon-close {
        top: 8px;
        right: 10px;
        transform: none;
      }
    }
    @media print {
      .hsn-event-ribbon {
        display: none !important;
      }
    }
  </style>"""

RIBBON_PT = """  <!-- HSN EVENT RIBBON -->
  <div id="hsnEventRibbon" class="hsn-event-ribbon" role="region" aria-label="Aviso de evento ao vivo">
    <span class="hsn-event-ribbon-badge"><span class="hsn-event-ribbon-dot" aria-hidden="true"></span>MEETUP #01 &middot; 19h</span>
    <span class="hsn-event-ribbon-copy">16 de dezembro, quarta-feira vamos promover o AI Agents Hub Brasil</span>
    <a class="hsn-event-ribbon-cta" href="https://luma.com/b027bwp8?utm_source=hsnlabs_site&utm_medium=top_ribbon&utm_campaign=meetup_01" target="_blank" rel="noopener" onclick="if(typeof gtag==='function'){gtag('event','meetup_ribbon_click',{event_category:'event_promo',page_path:window.location.pathname});}">Inscri&ccedil;&atilde;o gratuita &rarr;</a>
    <button type="button" class="hsn-event-ribbon-close" aria-label="Fechar aviso" onclick="(function(){var el=document.getElementById('hsnEventRibbon');if(el){el.hidden=true;}try{localStorage.setItem('hsn_meetup_01_ribbon_dismissed','1');}catch(_){}})()">&times;</button>
  </div>
  <script>
    (function(){try{var el=document.getElementById('hsnEventRibbon');if(!el)return;if(new Date()>new Date('2026-12-17T03:00:00Z')||localStorage.getItem('hsn_meetup_01_ribbon_dismissed')==='1'){el.hidden=true;}}catch(_){}})();
  </script>
  <!-- END HSN EVENT RIBBON -->"""

RIBBON_EN = """  <!-- HSN EVENT RIBBON -->
  <div id="hsnEventRibbon" class="hsn-event-ribbon" role="region" aria-label="Live event announcement">
    <span class="hsn-event-ribbon-badge"><span class="hsn-event-ribbon-dot" aria-hidden="true"></span>MEETUP #01 &middot; 19h BRT</span>
    <span class="hsn-event-ribbon-copy">On Wednesday, Dec 16 we are hosting AI Agents Hub Brasil</span>
    <a class="hsn-event-ribbon-cta" href="https://luma.com/b027bwp8?utm_source=hsnlabs_site&utm_medium=top_ribbon&utm_campaign=meetup_01" target="_blank" rel="noopener" onclick="if(typeof gtag==='function'){gtag('event','meetup_ribbon_click',{event_category:'event_promo',page_path:window.location.pathname});}">Free registration &rarr;</a>
    <button type="button" class="hsn-event-ribbon-close" aria-label="Dismiss announcement" onclick="(function(){var el=document.getElementById('hsnEventRibbon');if(el){el.hidden=true;}try{localStorage.setItem('hsn_meetup_01_ribbon_dismissed','1');}catch(_){}})()">&times;</button>
  </div>
  <script>
    (function(){try{var el=document.getElementById('hsnEventRibbon');if(!el)return;if(new Date()>new Date('2026-12-17T03:00:00Z')||localStorage.getItem('hsn_meetup_01_ribbon_dismissed')==='1'){el.hidden=true;}}catch(_){}})();
  </script>
  <!-- END HSN EVENT RIBBON -->"""

OLD_STYLE_RE = re.compile(r"\s*<style id=\"hsn-event-ribbon-style\">[\s\S]*?</style>", re.S)
OLD_RIBBON_RE = re.compile(r"\s*<!-- HSN EVENT RIBBON -->[\s\S]*?<!-- END HSN EVENT RIBBON -->", re.S)


def is_target_page(path: Path, text: str) -> bool:
    rel = str(path.relative_to(SITE_DIR))
    if rel.startswith(("components/", "assets/", "docs/", "scripts/", ".git/")):
        return False
    if any(x in rel for x in ("preview_", "langchain-", "high_ic", "carreira_", "chat_preview", "agentic_pilot")):
        return False
    low = text.lower()
    if 'http-equiv="refresh"' in low or "http-equiv='refresh'" in low:
        return False
    return 'class="header-nav"' in text or "<header" in text or rel in ("canvas/especialista.html", "canvas/processos.html")


def main() -> None:
    parser = argparse.ArgumentParser(description="Sync or remove the Meetup #01 top announcement ribbon.")
    parser.add_argument("--remove", action="store_true", help="Remove the event ribbon styles and markup from all HTML pages.")
    args = parser.parse_args()

    updated = 0
    for html_path in sorted(SITE_DIR.rglob("*.html")):
        txt = html_path.read_text(encoding="utf-8", errors="ignore")
        if args.remove:
            rel = str(html_path.relative_to(SITE_DIR))
            if rel.startswith(("components/", "assets/", "docs/", "scripts/", ".git/")):
                continue
            new_txt = OLD_STYLE_RE.sub("", txt)
            new_txt = OLD_RIBBON_RE.sub("", new_txt)
            if new_txt != txt:
                html_path.write_text(new_txt, encoding="utf-8")
                updated += 1
                print("Removed:", rel)
            continue

        if not is_target_page(html_path, txt):
            continue

        rel = str(html_path.relative_to(SITE_DIR))
        is_pt = '<html lang="pt-BR">' in txt or (not rel.startswith("en/") and rel != "404.html" and '<html lang="en">' not in txt)
        ribbon_html = RIBBON_PT if is_pt else RIBBON_EN

        new_txt = OLD_STYLE_RE.sub("", txt)
        new_txt = OLD_RIBBON_RE.sub("", new_txt)

        # Inject style right before </head>
        assert "</head>" in new_txt, f"Missing </head> in {rel}"
        new_txt = new_txt.replace("</head>", STYLE_BLOCK + "\n</head>", 1)

        # Inject ribbon right before <header class="header-nav" or right after <body>
        m_hdr = re.search(r"([ \t]*(?:<!--\s*HEADER\s*-->\s*)?<header\b[^>]*>)", new_txt, re.IGNORECASE)
        if m_hdr:
            idx = m_hdr.start(1)
            new_txt = new_txt[:idx] + ribbon_html + "\n" + new_txt[idx:]
        else:
            m_body = re.search(r"(<body[^>]*>)", new_txt, re.IGNORECASE)
            assert m_body, f"Missing <body> in {rel}"
            idx = m_body.end(1)
            new_txt = new_txt[:idx] + "\n" + ribbon_html + new_txt[idx:]

        if new_txt != txt:
            html_path.write_text(new_txt, encoding="utf-8")
            updated += 1
            print("Synced:", rel, "(PT)" if is_pt else "(EN)")

    action_word = "removed" if args.remove else "synced"
    print(f"Total {action_word}: {updated} files")


if __name__ == "__main__":
    main()
