# hsnlabs — Brand Identity Guidelines

Core brand identity and surface-specific design rules for `hsnlabs`. Unifies the **immutable brand core** and the **Paper Wireframe UI** design language across institutional web (`hsnlabs.ai`), `/blog/`, and SaaS products (`Leveson`, `Agents Swarm`, `Price Buddy`), while keeping native creative rules for social, ads, diagrams, and illustrated spreads.

---

## 1. Brand Core (Invariant Across All Surfaces)

* **Core Positioning:** Enterprise Agentic AI boutique driving `Adoção de Agentic AI` (`Agentic AI Adoption`), building resilient multi-agent architectures on executable business ontologies across both **Headless Agents** (backoffice, data, BPO replacement, and internal automation) and **Surface Agents** (frontoffice real-time voice and text customer interfaces).
* **Approved Descriptors:** `Adoção de Agentic AI`, `Enterprise Agentic Architecture`, `Sistemas em Produção`.
* **Symbol:** Pure geometric cyan square (`border-radius: 0` on the brand mark itself across every surface, framed with `1.5px solid #14181F` on Paper Wireframe shells) containing a white paper origami koi carp leaping toward the upper right corner.
* **Wordmark:** Pure lowercase geometric sans `hsnlabs` without spaces or hyphens.
* **Origami & Tactile Paper Metaphor:**
  * Crisp structural ink lines and matte E-Paper sheets represent architectural rigor over stochastic drift.
  * Ascending carp trajectory signals velocity and operational mastery.
  * Cyan square represents the dynamic liquid medium where intelligent agents operate.

---

## 2. Strict Geometric Invariants (Brand Mark & Paper Wireframe)

* **Logo Mark Corner Radius:**
  * The cyan square symbol itself ALWAYS maintains sharp 90-degree corners (`border-radius: 0`) on every surface.
* **Web, Blog & SaaS Paper Wireframe Geometry:**
  * Outer cards, banners, callouts, and viewports use `border-radius: 10px` with `1.25px solid #14181F` structural borders and zero `box-shadow`.
  * Buttons, form inputs, footer controls, and post-it badges use `border-radius: 8px` with `1.25px solid #14181F` outlines; compact live HTML badges and media thumbnails use `6px`.
  * In static images, blog covers, diagrams, and editorial graphics, never wrap categories, legends, section indices, or summary points in closed bordered boxes, capsules, or fake CTA button frames regardless of border radius.
  * Institutional storytelling connectors on `hsnlabs.ai` retain the `Example 01` blue dashed arrow system (`#0284c7`, `stroke-dasharray="5 4"`).
* **Angle and Orientation:**
  * Never rotate, mirror, or slant the origami carp outside its original ascending trajectory.
* **Exclusion Zone:**
  * Maintain minimum clear space equal to half the width of the cyan square around all sides of the mark.

---

## 3. Official Color Palette

* **Primary Ink & Border (`#14181F`):** Unified structural border (`1.25px` / `1.5px`) and display ink.
* **Deep Action Ink (`#07090E`):** High-contrast AAA ink (`> 9:1`) paired with Brand Sky Blue `#52B4FD` primary actions and post-it anchors.
* **Brand Sky Blue (`#52B4FD`):** Primary corporate identifier, `.btn-primary` fill, `.post-it-badge` fill, and water square basin.
* **Selection & Hover Wash (`#D6EEFD`):** Soft cyan paper wash for active tabs, hovered outline buttons, and interactive highlights.
* **Accessible Cyan (`#0284c7`):** High-contrast accent text (`Agentic AI.`, `Headless Agents`, `Surface Agents`) and `Example 01` dashed arrows on light surfaces.
* **Muted Slate (`#526071`):** Calibrated secondary and label text color guaranteeing `> 5.5:1` WCAG AA contrast on `#F3F4F1` and `#FFFFFF`.
* **Canvas Floor (`#F3F4F1` & `#F8F9F6`):** Matte E-Paper surface layers replacing glossy gray backgrounds and blurred orbs.
* **Card Surface (`#FFFFFF`):** Flat high-contrast white sheet surface bounded by `#14181F`.
* **Inner Soft Divider (`#CBD5E1`):** Secondary 1px rule inside panels and dotted technical canvas (`radial-gradient(#CBD5E1 1.15px, transparent 1.15px)`).
* **Semantic Washes (`#DCFCE7`/`#14532D`, `#FEF3C7`/`#78350F`, `#FEE2E2`/`#7F1D1D`):** Flat E-Ink status fills always bounded by `1px solid #14181F`.

---

## 4. Typography System

* **Display & Section Headings:** `Plus Jakarta Sans` (`600`, `700`) with tight negative tracking (`-0.02em` to `-0.03em`).
* **Running Body & Interface:** `Inter` (`400`, `500`, `600`) with `tabular-nums` on metrics and summary strips.
* **Indices, Metrics & Telemetry:** `JetBrains Mono` (`500`, `600`) for KPI numerals, step indices, IDs, and code identifiers.

---

## 5. Asset Library Directory

All canonical files reside in `assets/brand/`:
* `elements/`: Clean isolated transparent origami carp in 1x and 4x scales.
* `symbol/`: Cyan square mark with carp in standard and 4x resolution.
* `wordmark/`: Vector SVG wordmarks in black, white, and cyan.
* `lockups/`: Horizontal and vertical lockups for light and dark backgrounds.
* `motion/`: Physical liquid simulation renders in MP4, WebM, and GIF formats.
* `favicons/`: Complete multi-resolution browser favicon bundle.

---

## 6. Prohibited Practices (Universal Anti-AI Slop Rules)

* Do not apply generic AI visual tropes such as neon gradients, blurred atmospheric glow orbs, diffuse drop shadows, `backdrop-filter: blur`, thick colored left borders, or purple ribbons.
* **Zero Uppercase Micro-Kickers:** Never place small uppercase monospace eyebrows, column kickers, or category tags above headlines, stats, columns, ads, or diagram sections.
* **Zero Encapsulated Labels or Pill Traps (Geometry-Agnostic Rule):** Never enclose descriptive text, categories, legends, indices, status labels, or summaries inside bordered boxes, rounded pills, chips, or tinted capsule badges across web surfaces, SaaS headings, blog covers, diagrams, or creatives — regardless of border radius (`0px`, `6px`, `8px`, or `9999px`) or CSS class name. Closed `1.25px solid #14181F` outlines are strictly reserved for clickable HTML controls or functional system/state nodes in technical diagrams.
* **Zero Website Cloning or Fake UI Controls Outside Web:** Never copy header/footer bars, boxed category badges, numbered footer chip rows, fake clickable CTA buttons, or HTML form wrappers into social media images, paid ads, blog covers, standalone architecture diagrams, or editorial infographics.
* Do not alter the lowercase casing of the wordmark `hsnlabs`.
* Never use `Forward Deployed Engineering` or `FDE` as a public company category or executive bio descriptor.

---

## 7. Surface Profiles

1. **Institutional Web & Blog (`hsnlabs.ai` & `/blog/`):**
   * Governed by `DESIGN.md` and `PRODUCT_DESIGN.md` (**Paper Wireframe UI**): `#F3F4F1` / `#F8F9F6` matte canvas, `#FFFFFF` flat sheets, `1.25px` / `1.5px` `#14181F` ink strokes, zero shadows, zero blur, zero orbs, `Plus Jakarta Sans` + `Inter` + `JetBrains Mono`, `8px` controls / `10px` panels (`0px` on square brand mark), `#52B4FD` + `#07090E` primary CTA, `#D6EEFD` active wash, and `Example 01` dashed arrows.
2. **Blog Covers & Editorial Diagrams (`16:9` Paper Wireframe Media):**
   * **Covers (`1200x675` WebP):** `#F3F4F1` dotted grid canvas, sharp `0px` `#52B4FD` square + `hsnlabs` on top-left, plain unboxed text category label or blank space on top-right, `Plus Jakarta Sans` bold headline + `Inter` subtitle on the left, clean architectural schematic inside `#FFFFFF` `10px` card on the right, and an open typographic summary strip separated by thin `1px solid #CBD5E1` hairlines (or clean `hsnlabs.ai/blog` bar) at the bottom. Zero category boxes and zero footer chips.
   * **Comparison & Architecture Diagrams (`16:9` PNG/SVG):** Clean `#F3F4F1` dotted or `#FFFFFF` canvas with unboxed flat swatch legends, open typographic column indices (`01`, `02`, `03` in `JetBrains Mono` + sentence-case label, never colored capsule badges or uppercase kickers), balanced structural cards without fake clickable CTA buttons at column bottoms, and discreet `hsnlabs` lockup in the footer.
3. **Organic Social Images (LinkedIn / Instagram Feed `1:1`):**
   * Full-bleed studio sculptural photography or clean editorial visual focus with generous negative space, crisp `Plus Jakarta Sans` bold headline plus one-line `Inter` subcopy, and discreet `hsnlabs` symbol + wordmark lockup in a corner. Zero uppercase kickers, zero HTML cards, zero drawn CTA buttons.
4. **Paid B2B Ads (Meta / LinkedIn Ads `4:5` / `1:1`):**
   * Full-bleed authentic documentary photography with dark/clean negative space, one monumental numerical or thesis hook in `Plus Jakarta Sans` (`#52B4FD` + `#FFFFFF`), one concise action line in `Inter`, and discreet `hsnlabs` lockup. Zero drawn HTML buttons, zero bottom filler credibility strips, zero white card overlays.
5. **Technical Architecture Diagrams (`16:9` Pure Vector Topology):**
   * Clean `#FFFFFF` canvas with zero webpage header/footer bars, zero HTML Bento card grids, zero numbered dashed zones, zero boxed legends, and zero encapsulated label chips. Use real topological system shapes with 1–2 word `Inter` labels directly on shapes.
6. **Conceptual Editorial Infographics (`16:9` Illustrated Spreads):**
   * Fine black ink and `#52B4FD` watercolor illustration across warm cream archival notebook paper (`#FAF8F4`), contrasting failure vs. governed execution visually without web UI chrome.
7. **SaaS & Product UI (`Leveson`, `Agents Swarm`, `Price Buddy`, Consoles & Internal Apps):**
   * Governed by `PRODUCT_DESIGN.md` (**Paper Wireframe UI**): matte `#F3F4F1` canvas, `#FFFFFF` surfaces, `1.25px solid #14181F` borders, zero shadows/blur/gradients, `#D6EEFD` active selection, `#52B4FD` with `#07090E` ink primary action, E-Ink semantic washes (`#DCFCE7`, `#FEF3C7`, `#FEE2E2`) framed by `1px solid #14181F` strictly inside interactive live UIs (never exported into static diagrams), and `0px` square `hsnlabs` brand mark in the sidebar.
