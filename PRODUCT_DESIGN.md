---
version: alpha
name: hsnlabs-product-wireframe
description: Paper Wireframe UI specification for hsnlabs SaaS products, agentic consoles, and internal tools (Leveson, Agents Swarm, Price Buddy). Do NOT apply website editorial styles (Cormorant Garamond 300, crumpled paper textures, border-radius 0 on app controls) to product UIs; reserve those strictly for hsnlabs.ai and /blog/ per DESIGN.md.
colors:
  primary: "#14181F"
  primary-action: "#52B4FD"
  on-primary-action: "#07090E"
  selection-fill: "#D6EEFD"
  canvas: "#F3F4F1"
  surface: "#FFFFFF"
  surface-inset: "#F8F9F6"
  ink: "#14181F"
  ink-muted: "#475569"
  ink-subtle: "#526071"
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
    typography: "{typography.body-ui}"
    rounded: "{rounded.control}"
    padding: 8px
  button-secondary:
    backgroundColor: "{colors.surface}"
    textColor: "{colors.ink}"
    typography: "{typography.body-ui}"
    rounded: "{rounded.control}"
    padding: 8px
  nav-item-active:
    backgroundColor: "{colors.selection-fill}"
    textColor: "{colors.ink}"
    typography: "{typography.body-ui}"
    rounded: "{rounded.control}"
    padding: 8px
  card-wireframe:
    backgroundColor: "{colors.surface}"
    textColor: "{colors.ink}"
    typography: "{typography.body-ui}"
    rounded: "{rounded.panel}"
    padding: 14px
  surface-inset-box:
    backgroundColor: "{colors.surface-inset}"
    textColor: "{colors.ink-muted}"
    typography: "{typography.label-meta}"
    rounded: "{rounded.control}"
    padding: 10px
  canvas-shell:
    backgroundColor: "{colors.canvas}"
    textColor: "{colors.ink-muted}"
    typography: "{typography.label-meta}"
    padding: 16px
  divider-soft:
    backgroundColor: "{colors.canvas}"
    textColor: "{colors.ink-subtle}"
    typography: "{typography.label-meta}"
    padding: 4px
  status-ok:
    backgroundColor: "{colors.semantic-ok-bg}"
    textColor: "{colors.semantic-ok-ink}"
    typography: "{typography.code-telemetry}"
    rounded: "{rounded.tag}"
    padding: 4px
  status-warn:
    backgroundColor: "{colors.semantic-warn-bg}"
    textColor: "{colors.semantic-warn-ink}"
    typography: "{typography.code-telemetry}"
    rounded: "{rounded.tag}"
    padding: 4px
  status-critical:
    backgroundColor: "{colors.semantic-critical-bg}"
    textColor: "{colors.semantic-critical-ink}"
    typography: "{typography.code-telemetry}"
    rounded: "{rounded.tag}"
    padding: 4px
---

## Overview

`hsnlabs-product-wireframe` is the unified **Paper Wireframe UI** standard for `hsnlabs` SaaS products, telemetry consoles, and internal decision tools (`Leveson`, `Agents Swarm`, `Price Buddy`). Inspired by high-contrast E-Paper wireframe ergonomics, it replaces soft drop shadows, translucent blurs, and generic SaaS color gradients with crisp `1.25px` structural ink outlines over calm matte paper surfaces.

## Colors

- **Canvas (`#F3F4F1`):** Matte off-white paper shell minimizing glare during sustained operational review.
- **Surface (`#FFFFFF`) & Inset (`#F8F9F6`):** Flat high-contrast containers separated strictly by `1.25px` `#14181F` ink strokes and `#CBD5E1` soft inner row dividers.
- **Primary Ink & Border (`#14181F`):** Unified stroke and display ink ensuring immediate structural clarity without elevation shadows.
- **Primary Action (`#52B4FD` with `#07090E` text):** Official `hsnlabs` Sky Blue paired with deep ink text (`> 9:1` WCAG AAA contrast) and a closed `1.25px solid #14181F` outline.
- **Active Selection (`#D6EEFD`):** Soft cyan paper wash enclosed by `#14181F` border for active sidebar items, selected tabs, and focused workflow stages.
- **Semantic Washes (`#DCFCE7`, `#FEF3C7`, `#FEE2E2`):** Flat E-Ink pastel status indicators always bounded by a `1px solid #14181F` stroke and high-contrast ink (`#14532D`, `#78350F`, `#7F1D1D`).

## Typography

- **`Plus Jakarta Sans` (`700`):** Page titles and section headings with `tabular-nums` for summary metrics.
- **`Inter` (`400`, `500`, `600`):** UI navigation, rules, descriptions, and form controls.
- **`JetBrains Mono` (`500`):** Strictly reserved for timestamps, execution IDs, hashes, latency readings, and telemetry keys.

## Layout

Fixed left navigation rail (`220px–228px`) divided from the main stage by a full-height `1.5px solid #14181F` hairline. Top header holds the page title, precision `- / +` steppers, and the single primary action. Sub-navigation uses continuous bottom-underlined tabs over a `1.25px` horizontal divider.

## Elevation & Depth

Zero drop shadows (`box-shadow: none`), zero backdrop blur, and zero gradients. Hierarchy comes strictly from border weight (`1.25px` primary structure vs `1px` soft `#CBD5E1` inner rows) and flat surface fills (`#FFFFFF` over `#F3F4F1`).

## Shapes

The `hsnlabs` square brand mark (`border-radius: 0`) stays sharp at 90 degrees in the top-left of the sidebar. Outer containers use `10px` radius, interactive controls use `8px`, compact semantic indicators use `6px`, and `- / +` increment controls use `9999px` circular precision buttons.

## Components

- **`button-primary` / `button-secondary`:** Explicit `1.25px solid #14181F` borders with zero shadow lift; active states shift fill rather than depth.
- **`card-wireframe`:** Flat `#FFFFFF` frame (`1.25px solid #14181F`, `10px` radius) pairing crisp hairline row dividers or topological dotted canvases (`radial-gradient(#CBD5E1 1px, transparent 1px)`).
- **`status-ok` / `status-warn` / `status-critical`:** Compact bordered tags used sparingly for actionable thresholds (`Comprar`, `Na mediana`, `Desvio`, `Retido`) rather than decorative badge clouds.

## Do's and Don'ts

- **Do:** Keep all figures in `tabular-nums`, divide summary strips with vertical `1px solid #14181F` lines, and preserve each product's domain language (`Leveson` in `pt-BR`, `Price Buddy` in `pt-BR`, `Agents Swarm` in canonical `en`).
- **Don't:** Import `Cormorant Garamond` serif headings, crumpled paper textures, uppercase monospace micro-kickers, drop shadows, or `0px` corners on SaaS buttons and cards.
