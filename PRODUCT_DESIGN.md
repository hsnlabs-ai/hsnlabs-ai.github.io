---
version: alpha
name: hsnlabs-product-wireframe
description: Unified Paper Wireframe UI specification for hsnlabs SaaS products, agentic consoles, and internal tools (Leveson, Agents Swarm, Price Buddy, Roadmap, CRM), harmonized with DESIGN.md.
---

colors:
  primary: "#14181F"
  primary-active: "#07090E"
  primary-action: "#52B4FD"
  primary-hover: "#38A3F5"
  on-primary-action: "#07090E"
  selection-fill: "#D6EEFD"
  surface-hover: "#EBF5FD"
  canvas: "#F3F4F1"
  surface: "#FFFFFF"
  surface-inset: "#F8F9F6"
  ink: "#14181F"
  ink-muted: "#475569"
  ink-subtle: "#526071"
  hairline-soft: "#CBD5E1"
  cyan-text: "#0284C7"
  semantic-ok-bg: "#DCFCE7"
  semantic-ok-ink: "#14532D"
  semantic-warn-bg: "#FEF3C7"
  semantic-warn-ink: "#78350F"
  semantic-critical-bg: "#FEE2E2"
  semantic-critical-ink: "#7F1D1D"
typography:
  display-page:
    fontFamily: "'Plus Jakarta Sans', 'Inter', -apple-system, sans-serif"
    fontSize: 21px
    fontWeight: 700
    lineHeight: 1.2
    letterSpacing: "-0.02em"
  heading-section:
    fontFamily: "'Plus Jakarta Sans', 'Inter', -apple-system, sans-serif"
    fontSize: 16px
    fontWeight: 700
    lineHeight: 1.25
    letterSpacing: "-0.015em"
  body-ui:
    fontFamily: "'Inter', -apple-system, BlinkMacSystemFont, sans-serif"
    fontSize: 13px
    fontWeight: 500
    lineHeight: 1.4
  label-meta:
    fontFamily: "'Inter', -apple-system, BlinkMacSystemFont, sans-serif"
    fontSize: 12px
    fontWeight: 500
    lineHeight: 1.35
  code-telemetry:
    fontFamily: "'JetBrains Mono', ui-monospace, SFMono-Regular, Menlo, monospace"
    fontSize: 11.5px
    fontWeight: 500
    lineHeight: 1.35
rounded:
  brand-mark: 0px
  tag: 6px
  control: 8px
  panel: 10px
  stepper-circle: 9999px
spacing:
  xs: 4px
  sm: 8px
  md: 12px
  lg: 16px
  xl: 24px
components:
  button-primary:
    backgroundColor: "{colors.primary-action}"
    textColor: "{colors.on-primary-action}"
    border: "1.25px solid #14181F"
    typography: "{typography.body-ui}"
    rounded: "{rounded.control}"
    padding: 8px
  button-secondary:
    backgroundColor: "{colors.surface}"
    textColor: "{colors.ink}"
    border: "1.25px solid #14181F"
    typography: "{typography.body-ui}"
    rounded: "{rounded.control}"
    padding: 8px
  nav-item-active:
    backgroundColor: "{colors.selection-fill}"
    textColor: "{colors.ink}"
    border: "1.25px solid #14181F"
    typography: "{typography.body-ui}"
    rounded: "{rounded.control}"
    padding: 8px
  card-wireframe:
    backgroundColor: "{colors.surface}"
    textColor: "{colors.ink}"
    border: "1.25px solid #14181F"
    typography: "{typography.body-ui}"
    rounded: "{rounded.panel}"
    padding: 14px
  surface-inset-box:
    backgroundColor: "{colors.surface-inset}"
    textColor: "{colors.ink-muted}"
    border: "1px solid #CBD5E1"
    typography: "{typography.label-meta}"
    rounded: "{rounded.control}"
    padding: 10px
  canvas-shell:
    backgroundColor: "{colors.canvas}"
    textColor: "{colors.ink-muted}"
    typography: "{typography.label-meta}"
    padding: 16px
  divider-soft:
    backgroundColor: "{colors.hairline-soft}"
    textColor: "{colors.ink-subtle}"
    typography: "{typography.label-meta}"
    padding: 4px
  status-ok:
    backgroundColor: "{colors.semantic-ok-bg}"
    textColor: "{colors.semantic-ok-ink}"
    border: "1px solid #14181F"
    typography: "{typography.code-telemetry}"
    rounded: "{rounded.tag}"
    padding: 4px
  status-warn:
    backgroundColor: "{colors.semantic-warn-bg}"
    textColor: "{colors.semantic-warn-ink}"
    border: "1px solid #14181F"
    typography: "{typography.code-telemetry}"
    rounded: "{rounded.tag}"
    padding: 4px
  status-critical:
    backgroundColor: "{colors.semantic-critical-bg}"
    textColor: "{colors.semantic-critical-ink}"
    border: "1px solid #14181F"
    typography: "{typography.code-telemetry}"
    rounded: "{rounded.tag}"
    padding: 4px

## Overview

`hsnlabs-product-wireframe` is the unified **Paper Wireframe UI** standard for `hsnlabs` SaaS products, telemetry consoles, and internal decision tools (`Leveson`, `Agents Swarm`, `Price Buddy`, `Roadmap`, `hsnlabs CRM`), harmonized with `DESIGN.md` across `hsnlabs.ai` and `/blog/`. Inspired by high-contrast E-Paper wireframe ergonomics, it replaces soft drop shadows, translucent blurs, and generic SaaS color gradients with crisp `1.25px` and `1.5px` structural ink outlines over calm matte paper surfaces.

## Colors

- **Canvas (`#F3F4F1`):** Matte off-white paper shell minimizing glare during sustained operational review.
- **Surface (`#FFFFFF`) & Inset (`#F8F9F6`):** Flat high-contrast containers separated strictly by `1.25px` `#14181F` ink strokes and `#CBD5E1` soft inner row dividers.
- **Primary Ink & Border (`#14181F`):** Unified stroke and display ink ensuring immediate structural clarity without elevation shadows.
- **Primary Action (`#52B4FD` with `#07090E` text, hover `#38A3F5`):** Official `hsnlabs` Sky Blue paired with deep ink text (`> 9:1` WCAG AAA contrast) and a closed `1.25px solid #14181F` outline.
- **Active Selection (`#D6EEFD`) & Soft Hover (`#EBF5FD`):** Soft cyan paper wash enclosed by `#14181F` border for active sidebar items, selected tabs, and focused workflow stages.
- **Accessible Cyan (`#0284C7`):** High-contrast accent ink for analytical highlights and Example 01 dashed connectors (`stroke-dasharray="5 4"`).
- **Muted Ink (`#475569`, `#526071`):** Calibrated secondary and metadata ink on `#F3F4F1` and `#FFFFFF`.
- **Semantic Washes (`#DCFCE7`, `#FEF3C7`, `#FEE2E2`):** Flat E-Ink pastel status indicators always bounded by a `1px solid #14181F` stroke and high-contrast ink (`#14532D`, `#78350F`, `#7F1D1D`).

## Typography

- **`Plus Jakarta Sans` (`700`):** Page titles and section headings with `tabular-nums` for summary metrics.
- **`Inter` (`400`, `500`, `600`):** UI navigation, rules, descriptions, and form controls.
- **`JetBrains Mono` (`500`, `600`):** Strictly reserved for timestamps, execution IDs, hashes, latency readings, and telemetry keys.

## Layout & Elevation

- Fixed left navigation rail (`216px–240px`) or sticky top header divided from the main stage by a continuous `1.5px solid #14181F` hairline.
- **Zero Shadows, Zero Blur, Zero Gradients:** Never apply `box-shadow`, `backdrop-filter: blur`, or ambient gradients anywhere in products. Dialog backdrops use solid matte scrims (`rgba(20, 24, 31, 0.35)`). Hierarchy comes strictly from border weight (`1.5px` rails vs `1.25px` structural frames vs `1px` `#CBD5E1` inner rows) and flat surface fills (`#FFFFFF` / `#F8F9F6` over `#F3F4F1`).

## Shape Scale Contract

Every live interactive product screen must enforce the exact unified corner hierarchy shared with `DESIGN.md`:

- **`0px` exclusive:** Square `hsnlabs` brand anchor mark ONLY (`1px` or `1.5px solid #14181F`, `#52B4FD` fill).
- **`6px` live UI status indicators:** Strictly for live interactive runtime status rows, version indicators, and compact avatars inside running product interfaces (`status-ok`, `status-warn`, `status-critical`). Never export `6px` boxed labels into static diagrams, comparison charts, legends, or editorial covers.
- **`8px` controls:** Buttons, inputs, selects, filters, sidebar nav items, dropdown menus, and icon buttons (`1.25px solid #14181F`).
- **`10px` panels:** Outer cards, modal dialogs, drawers, tables, banners, and `18px` `#CBD5E1` dotted drafting canvases (`1.25px solid #14181F`).
- **`9999px` circular precision:** Strictly `- / +` stepper controls, toggle knobs, and `8px` status dots inside interactive app widgets — never text badges or pill labels.

## Do's and Don'ts

- **Do:** Keep all numbers in `tabular-nums`, divide summary strips with vertical `1px solid #14181F` hairlines, and preserve each product's domain language (`Leveson`, `Price Buddy`, `Roadmap` in `pt-BR`; `Agents Swarm`, `hsnlabs CRM` in canonical `en`).
- **Don't:** Import `Cormorant Garamond` serif headings, crumpled paper textures, uppercase monospace micro-kickers, drop shadows, `backdrop-filter: blur`, `12px`/`16px`/`20px` oversized panel corners, `0px` corners on SaaS buttons and cards, or ever export text-heavy HTML card grids, card subtitles, encapsulated pill labels, boxed chart legends, and fake clickable buttons into static diagrams, blog visuals, study figures, chat shares, or slides (`BRAND.md` Sections 6 and 7).
