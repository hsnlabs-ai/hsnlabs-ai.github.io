---
version: beta
name: hsnlabs-paper-wireframe-web
description: Unified Paper Wireframe UI editorial spec for the hsnlabs.ai website and /blog/, harmonizing institutional web surfaces with PRODUCT_DESIGN.md.
---

colors:
  primary: "#14181F"
  primary-active: "#07090E"
  primary-action: "#52B4FD"
  on-primary-action: "#07090E"
  selection-fill: "#D6EEFD"
  ink: "#14181F"
  body: "#475569"
  body-strong: "#14181F"
  muted: "#526071"
  muted-soft: "#94A3B8"
  hairline: "#CBD5E1"
  hairline-soft: "#E2E8F0"
  hairline-strong: "#14181F"
  canvas: "#F3F4F1"
  canvas-soft: "#F8F9F6"
  canvas-deep: "#07090E"
  surface-card: "#FFFFFF"
  surface-strong: "#F0EFEA"
  surface-dark: "#07090E"
  surface-dark-elevated: "#14181F"
  on-primary: "#07090E"
  on-dark: "#FFFFFF"
  on-dark-soft: "#94A3B8"
  cyan: "#52B4FD"
  cyan-text: "#0284C7"
  semantic-error: "#7F1D1D"
  semantic-error-bg: "#FEE2E2"
  semantic-warn: "#78350F"
  semantic-warn-bg: "#FEF3C7"
  semantic-success: "#14532D"
  semantic-success-bg: "#DCFCE7"

typography:
  display-mega:
    fontFamily: "'Plus Jakarta Sans', 'Inter', -apple-system, sans-serif"
    fontSize: 64px
    fontWeight: 700
    lineHeight: 1.08
    letterSpacing: -0.03em
  display-xl:
    fontFamily: "'Plus Jakarta Sans', 'Inter', -apple-system, sans-serif"
    fontSize: 48px
    fontWeight: 700
    lineHeight: 1.12
    letterSpacing: -0.025em
  display-lg:
    fontFamily: "'Plus Jakarta Sans', 'Inter', -apple-system, sans-serif"
    fontSize: 36px
    fontWeight: 700
    lineHeight: 1.16
    letterSpacing: -0.025em
  display-md:
    fontFamily: "'Plus Jakarta Sans', 'Inter', -apple-system, sans-serif"
    fontSize: 28px
    fontWeight: 700
    lineHeight: 1.2
    letterSpacing: -0.02em
  title-md:
    fontFamily: "'Plus Jakarta Sans', 'Inter', -apple-system, sans-serif"
    fontSize: 20px
    fontWeight: 700
    lineHeight: 1.3
    letterSpacing: -0.015em
  body-md:
    fontFamily: "'Inter', -apple-system, BlinkMacSystemFont, sans-serif"
    fontSize: 16px
    fontWeight: 400
    lineHeight: 1.6
    letterSpacing: 0.16px
  body-sm:
    fontFamily: "'Inter', -apple-system, BlinkMacSystemFont, sans-serif"
    fontSize: 15px
    fontWeight: 400
    lineHeight: 1.5
    letterSpacing: 0.15px
  code-telemetry:
    fontFamily: "'JetBrains Mono', ui-monospace, SFMono-Regular, Menlo, monospace"
    fontSize: 12.5px
    fontWeight: 600
    lineHeight: 1.35
  button:
    fontFamily: "'Inter', -apple-system, BlinkMacSystemFont, sans-serif"
    fontSize: 15px
    fontWeight: 600
    lineHeight: 1.1

rounded:
  brand-mark: 0px
  tag: 6px
  control: 8px
  panel: 10px

spacing:
  xxs: 4px
  xs: 8px
  sm: 12px
  base: 16px
  md: 20px
  lg: 24px
  xl: 32px
  xxl: 48px
  section: 96px

components:
  top-nav:
    backgroundColor: "{colors.canvas}"
    textColor: "{colors.ink}"
    borderBottom: "1.5px solid #14181F"
    height: 80px
  button-primary:
    backgroundColor: "{colors.primary-action}"
    textColor: "{colors.on-primary-action}"
    border: "1.25px solid #14181F"
    rounded: "{rounded.control}"
    padding: 10px 24px
  button-outline:
    backgroundColor: "{colors.surface-card}"
    textColor: "{colors.ink}"
    border: "1.25px solid #14181F"
    rounded: "{rounded.control}"
    padding: 10px 24px
  card-wireframe:
    backgroundColor: "{colors.surface-card}"
    textColor: "{colors.ink}"
    border: "1.25px solid #14181F"
    rounded: "{rounded.panel}"
    padding: 32px
  text-input:
    backgroundColor: "{colors.surface-card}"
    textColor: "{colors.ink}"
    border: "1.25px solid #14181F"
    rounded: "{rounded.control}"
    padding: 12px 16px
  footer:
    backgroundColor: "{colors.canvas}"
    textColor: "{colors.body}"
    borderTop: "1.5px solid #14181F"
    padding: 64px 0 36px 0

---

## Overview

`hsnlabs-paper-wireframe-web` brings the unified **Paper Wireframe UI** standard (`PRODUCT_DESIGN.md`) across `hsnlabs.ai` and `/blog/`. Inspired by high-contrast E-Paper technical sheets and architectural wireframes, every surface uses calm matte off-white paper (`#F3F4F1` and `#F8F9F6`), pure white framed sheets (`#FFFFFF`), crisp `1.25px` and `1.5px` structural ink strokes (`#14181F`), zero drop shadows, zero backdrop blur, and zero pastel atmospheric gradient orbs.

Typography pairs **Plus Jakarta Sans** (`700`) for display headlines and card titles, **Inter** (`400`/`500`/`600`) for body copy and navigation, and **JetBrains Mono** (`500`/`600` with `tabular-nums`) strictly for quantitative metrics, sequential indices, and technical identifiers.

## Elevation, Texture & Geometry

- **Zero Shadows & Zero Blur:** Never apply `box-shadow` halos, glow effects, or `backdrop-filter: blur` on headers, cards, buttons, badges, or modals.
- **Clean Matte Paper (No Crumpled Overlays):** Remove `paper_crumpled_clean.jpg` `::before` textures from cards, banners, buttons, and forms so surfaces stay sharp and ultra-legible like E-Ink sheets.
- **Squared Paper Drafting Canvas:** Technical viewports (`blueprint-viewport`, `architecture.html`) use a soft squared paper grid (`linear-gradient` lines in `rgba(20, 24, 31, 0.042)` at `28px` intervals) over `#FFFFFF` framed by `1.25px solid #14181F`.
- **Shape Scale:** Keep the `hsnlabs` square carp mark strictly at `border-radius: 0` (`1.5px solid #14181F` outline). Interactive buttons, form inputs, post-it anchors, and icon buttons use `8px` radius (`6px` on compact thumbnails/tags); cards, containers, callouts, banners, and viewports use `10px` radius.
- **Interactive States:** Primary actions fill `#52B4FD` with `#07090E` ink and `#14181F` stroke; secondary hovers and active selections tint softly to `#D6EEFD` or `#F4FAFF`.
- **Example 01 Arrows:** Keep the unified Accessible Cyan (`#0284c7`) cadenced dashed arrows (`stroke-dasharray="5 4"`) connecting hero notes, field cards, and bento stages.

## Prohibited Practices

- Zero wall-of-text Bento/card infographics (`box inside box` filled with prose, card subtitles, pill badges, colored left strips, or footer legends) across any static image: never use that format for blog diagrams, study/learning visuals, team chat shares, or slide decks.
- Zero uppercase micro-kickers above headlines, cards, or diagram columns, zero encapsulated label chips or pill clouds regardless of corner radius (`0px`, `6px`, `8px`, or `9999px`), zero fake CTA buttons inside images, zero parentheses in Portuguese prose, and zero em-dashes (`—`) across all pages.
- Never apply `border-radius: 0` or inline `box-shadow:` to buttons, filter tabs, header badges, icon buttons, product cards, or screenshot/GIF/video browser frames.

## Component Shape Contract & Regression Audit

Every new page, filter tab, product card, media frame, or blog component must follow this exact corner matrix before merge:

| Element Type | Radius | Border & Surface | Canonical Selectors |
|---|---|---|---|
| Square brand mark ONLY | `0px` | `1.5px solid #14181F`, `#52B4FD` | `.brand-symbol-box`, `.guarantee-sq` |
| Live interactive HTML nav badges, avatars & functional links ONLY | `6px` | `1.25px solid #14181F` or `1px solid #CBD5E1` | `.blog-badge-text`, `.stack-item`, `.gh-repo-badge`, `.eva-wordmark-badge`, `.founder-avatar-box`, `.blog-sidebar-tag`, `.footer-rss-chip`, `.footer-llms-chip` |
| Buttons, filters, icon actions, inputs, post-its, media frames inside cards & blockquotes | `8px` | `1.25px solid #14181F`; primary `#52B4FD`/`#07090E`, hover `#D6EEFD` | `.btn`, `.project-filter-btn`, `.blog-action-icon`, `.article-nav-return-btn`, `.search-query`, `.form-input`, `.post-it-badge`, `.product-catalog-card a img`, `.product-hero-frame img`, `.product-frame-card img`, `.product-hero-frame video`, `.product-frame-card video`, `.advisory-cred-badge`, `.license-badge`, `.version-badge`, `blockquote` |
| Outer cards, catalog containers, hero showcase frames, callouts, banners & viewports | `10px` | `1.25px solid #14181F`, `#FFFFFF` fill, zero `box-shadow` | `.card`, `.origami-note`, `.editorial-card`, `.hero-founder-callout`, `.scoping-card`, `.reality-banner`, `.newsletter-strip`, `.product-catalog-card`, `.product-hero-frame`, `.product-frame-card`, `.field-figure`, `.canvas-bootcamp-bridge`, `.criteria-card`, `.timeline-card`, `.blueprint-viewport`, `.blog-row`, `.container.post`, `.blog-sidebar-widget`, `.author-photo`, `.cookie-banner` |

**Static Media Rule (Covers, Diagrams, Learning, Shares & Slides):** Never render text-heavy HTML card grids (`6px` tags, pill clouds, card subtitles, or explanatory paragraphs inside boxes) as static images. Match visual resources to the presentation purpose per `BRAND.md` Section 7: pure topological vector diagrams (`1–3` words per node) for architectures, hand-inked editorial illustrations (`#FAF8F4` + `#52B4FD` watercolor) or visual metaphors for concepts/shares/learning, real data charts (`ECharts`/`Vega`) for metrics, and big-number/single-anchor layouts for slides.

Before committing any site or blog redesign:
1. Run `python3 scripts/sync_footer.py` whenever modifying shared footer components or adding new subpages so all routes share identical Paper Wireframe footer CSS and markup.
2. Run `python3 scripts/test_site_i18n_spec.py` (includes Gate S14 Paper Wireframe UI Invariant) and `.venv/bin/python scripts/test_spec.py` in `~/blog_hsn_labs` (includes Gate D11).
3. Run a Playwright DOM geometry check verifying zero unintended visible elements with `borderRadius: 0px` or `boxShadow !== 'none'`.

