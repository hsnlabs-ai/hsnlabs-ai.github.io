# Agents Swarm Landing Page & Brazilian Conversational Surface Index

* **Author:** Hugo Nascimento (`hugonotnice`)
* **Date:** 2026-12-01
* **Target Repository:** `/Users/hugosoares/site_hsn_labs` (`https://hsnlabs.ai/agents-swarm/`)

## Overview

Build and deploy a standalone Portuguese product landing page for **Agents Swarm** at `https://hsnlabs.ai/agents-swarm/`, styled strictly with the product's native **Paper Wireframe UI** (`PRODUCT_DESIGN.md`) and backed by a sanitized build-time directory derived from the Playground marketplace (`342` Brazilian enterprise conversational surfaces: `20` homologated, `322` candidates).

The page serves two simultaneous goals:
1. Explain clearly in plain Portuguese how Agents Swarm works across its core runtime and security modules (`Queen 3s`, `Incubator`, `Scouts`, `Inspector 4D`, `MCP Lab`, and `Shadow Takeover`) with direct access to the GitHub repository (`https://github.com/hsnlabs-ai/agents-swarm`).
2. Establish the macro-market positioning in **Agentic AI Governance** with verified primary analyst data, empirical evidence from the **Lu do Magalu** case study, an addressable-market index of `342` Brazilian companies, and the next-phase roadmap anchoring every autonomous agent flow to a nominal **CPF accountability chain** via the sibling **Leveson** plane.

## Analysis

Six parallel Goldfish reviews (`design_critic`, `codebase_details`, `zoom_out`, `comprehension`, `implementation_readiness`, `structural`) identified seven blocking or major risks in the initial concept that this brief resolves explicitly:

### 1. Legal, Reputational, and Credibility Risk on Unaudited Fragilities
* **Finding:** Inspecting `marketplace_candidates.json` and all local `honeycomb.sqlite3` databases confirmed that only **Lu do Magalu** has a reproducible empirical dossier documenting four production failures (`Dossie Arquitetura Lu Magalu.md`). The remaining `19` homologated targets contain only first-layer discovery metadata (`turn1_reception`, inferred `bot_architecture`, and edge `access_barrier`: `PUBLIC_OPEN` vs `AUTH_GATE_IMMEDIATE`), while the `322` candidates are unverified queue entries (`awaiting_3_turn_validation`).
* **Resolution:** Reframe the public directory as **Índice Brasileiro de Superfície Conversacional** rather than a "ranking of vulnerabilities." Display full empirical fragility breakdown exclusively for **Lu do Magalu** (scope drift on Swift code, hostile false positive, Anvisa clinical risk, and vector search collapse plus the client's subsequent CPF gate response and 20k+ LinkedIn validation). For the other `19` homologated brands, display strictly verifiable first-layer facts: sector, assistant purpose (`evidence`), observed architecture label, and edge posture (`Acesso público aberto` vs `Barreira imediata de CPF ou login`), explicitly stating that multi-turn behavioral stress tests remain confidential under NDA or controlled sandbox authorization. For the `322` candidates, display sector distribution and queue status (`Candidato em fila`) without alleging untested flaws.

### 2. Sensitive Phone & Scraping Metadata Leakage in Public GitHub Pages
* **Finding:** `site_hsn_labs` deploys `main` directly to public GitHub Pages without a build step. The raw `marketplace_candidates.json` embeds `whatsapp_e164` and `phone_e164` across all `342` entries, phone-number suffixes inside `entry_id` (`mkt-above-8200`), and `validation_metadata_json` / `discovery_vector` fields containing dorking patterns (`wa.me/55*`, `DEEP_LINK_DORKS`).
* **Resolution:** Introduce a build-time deterministic sanitizer script (`scripts/build_agents_swarm_directory.py`) using a strict allowlist (`slug_id`, `company_name`, `brand_name`, `domain`, `sector`, `market_category`, `bot_architecture`, `access_barrier`, `homologation_status`, `evidence`, `confidence_score`, `last_validated_at`). Strip all phone numbers, numeric ID suffixes, mission attack prompts, and discovery dorks before any file enters `site_hsn_labs`. Enforce a pre-commit regex check blocking `e164`, `phone_e164`, `wa.me`, or Brazilian phone patterns `55\d{8,}` inside tracked web assets.

### 3. Surface Boundary Collision (`DESIGN.md` vs `PRODUCT_DESIGN.md`) and Route Duplication
* **Finding:** `BRAND.md` Section 7 separates editorial web pages (`#f5f5f5`, `Cormorant Garamond 300`, `border-radius: 0`) from SaaS product UIs (`PRODUCT_DESIGN.md`: `#F3F4F1`, `#14181F` 1.25px strokes, `Plus Jakarta Sans` + `Inter` + `JetBrains Mono`, `6px–10px` radius, zero shadows). Furthermore, `/produtos/agents-swarm/` and `/en/products/agents-swarm/` already exist and are enforced by `scripts/test_site_i18n_spec.py` (12 gates including Gate S9 institutional footer parity and Gate S2 zero parentheses in PT-BR).
* **Resolution:** Publish `/agents-swarm/` as a segregated `PRODUCT_DESIGN.md` product surface (`PT_ONLY_PRODUCT_PAGES` in `test_site_i18n_spec.py`) with its own clean Paper Wireframe top bar and compact product footer linking back to `hsnlabs.ai` and GitHub, avoiding CSS token collision with editorial `footer_pt.html`. Update `/portfolio/index.html` card `#agents-swarm` with a link to `/agents-swarm/` alongside `Ver no GitHub`. Keep `/produtos/agents-swarm/` intact so existing bilingual tests pass without regression, and add a discreet cross-link to `/agents-swarm/` as the live Portuguese Paper Wireframe surface and Brazilian Index. Register `/agents-swarm/` with self-referencing canonical and `hreflang="pt-BR"` / `x-default` without generating broken `/en/` alternates. Fix `.git/hooks/pre-commit` line 7 regex from `grep -q "index.html"` to `grep -qE "(^|/)index\.html$"` restricted to root `^index\.html$` so editing `agents-swarm/index.html` does not overwrite the root `og-image.png`.

### 4. Data Hygiene, Parentheses Gate, and Domain Collisions
* **Finding:** `marketplace_candidates.json` contains `Multilaser (Multi)` (violates Gate S2 zero parentheses), `target_id` has 339 unique values for 342 entries, `domain` has 331 unique values (10 shared corporate domains such as `cea.com.br` and `casasbahia.com.br`), and `bot_architecture` mixes casing (`Híbrido` vs `híbrido`).
* **Resolution:** Normalize parentheses (`Multilaser (Multi)` -> `Multilaser · Multi`), normalize architecture capitalization, key items by clean sanitized `slug_id` (derived deterministically without phone suffixes and disambiguated cleanly where domains repeat), and run automated assertions validating zero `(`, `)`, `—`, `–`, exact count (`342` = `20` + `322`), and valid Portuguese accentuation before every commit.

### 5. Runtime Favicon Failure & Brand Risk
* **Finding:** All `342` entries reference `https://www.google.com/s2/favicons?domain=...&sz=128`, which risks HTTP 429 rate limits, returns silent 16x16 generic globes on HTTP 200, triggers third-party requests without consent, and relies on external trademark logos alongside audit claims.
* **Resolution:** Download and validate company favicons offline in build time (`>= 32px`, rejecting generic fallback globes via hash/dimension check) into `/assets/images/agents-swarm/logos/` for verified domains, paired with an automatic crisp Paper Wireframe SVG/CSS typographic monogram fallback (`1.25px solid #14181F`) so zero external `google.com` or `duckduckgo.com` calls happen at runtime, and `loading="lazy"` on paginated rows (`20` items per page).

### 6. Mobile `390px` Collapse & Static Packaging
* **Finding:** The existing desktop wireframe (`agents-swarm-wireframe.html`) locks `width: 1440px; height: 900px; overflow: hidden;` and uses a `738px` fixed canvas, breaking completely at `390px`. Pure client-side fetch of JSON also blinds crawlers and Markdown mirrors.
* **Resolution:** Build a fully responsive mobile-first Paper Wireframe layout (`1440px` and `390px` verified with zero horizontal overflow): collapsible drawer or horizontal segmented rail on mobile, fluid SVG `viewBox` topology diagrams instead of fixed `px` canvases, and stacked wireframe cards on `<768px` replacing multi-column tables. Embed the `20` homologated records and `9` sector totals directly in static HTML (and `.md` mirror), while loading the full sanitized `342`-record directory (`agents-swarm-directory.json` with `_meta` SHA/counts and versioned cache-busting query/hash) cleanly with `try/catch`, retry state, and paginated rendering.

### 7. Narrative Clarity, Macro-Market Positioning & CPF Accountability
* **Finding:** Leading with biological jargon ("estigmergia", "homeostase") hides what the product actually does in the first 5 seconds. Additionally, the founder needs to anchor the page and pitch in **Agentic AI Governance** macro-market numbers and articulate the next-phase **CPF accountability** layer.
* **Resolution:**
  * **First 5 Seconds (Hero):** Lead with plain Portuguese engineering value ("Auditoria contínua e testes adversariais para agentes de WhatsApp e Web antes da produção") and two clear actions: explore the Brazilian Index and inspect the GitHub repository. Translate internal concepts (`Queen 3s` = supervisão sem custo de tokens; `Scouts` = clientes sintéticos isolados; `Incubator` = provisionamento de canal e persona; `Inspector 4D` = grafo comportamental e latência; `MCP Lab` = validação de servidores e permissões MCP; `Shadow Takeover` = detecção e contenção de intervenção humana oculta e desvios em múltiplos turnos).
  * **Macro-Market Block (Agentic AI Governance):** Present verified analyst benchmarks with sources:
    * Gartner (2026): global spending on agentic AI software projected at **US$ 206.5B in 2026** (+139% YoY), while organizations spend **17x to 73x more** building AI than securing/governing it; **>40% of agentic AI projects** risk cancellation by end of 2027 due to cost and inadequate risk controls; **40% of CIOs** will demand Guardian Agents by 2028; **80% of unauthorized AI transactions** stem from internal policy/scope drift rather than traditional external hacks; dedicated AI governance platforms spend projected to double from **US$ 492M in 2026 to >US$ 1B by 2030** as regulations expand to **75% of world economies**.
    * Forrester (2026): **<15% of organizations** enable agentic automation in production in 2026 due to testing and governance bottlenecks.
    * Globe Market Research (2026): global **Agentic AI Governance** market valued at **US$ 7.4B in 2026**, projected to **US$ 141.3B by 2035** (`CAGR 38.8%`).
    * M&A Validation (**US$ 1.5B+** in runtime AI security deals): Palo Alto Networks → Protect AI (`US$ 650–700M`), Cisco → Robust Intelligence (`~US$ 400–500M`), Check Point → Lakera (`~US$ 300M`), CrowdStrike → Pangea (`US$ 260M`), F5 → CalypsoAI (`US$ 180M`).
  * **Next-Phase Roadmap Block (Responsabilização Nominal por CPF):** Present the architectural bridge between external black-box testing (`Agents Swarm`) and internal nominal accountability (`Leveson`): every autonomous agent flow, regardless of scale, must tie back to a verified **CPF** responsible for approving its policy version, supervising boundary exceptions, and answering under **PL 2338/2023**, **Resolução CNJ 615/2025**, **Anvisa RDC 657**, and **LGPD Art. 20**.

## Goals vs. Non-Goals

* **In-Scope Goals:**
  1. Standalone PT-BR landing page live at `https://hsnlabs.ai/agents-swarm/` following `PRODUCT_DESIGN.md` Paper Wireframe UI (`#F3F4F1`, `#FFFFFF`, `#F8F9F6`, `#14181F` 1.25px, `#52B4FD`, `#D6EEFD`, zero shadows, zero parentheses).
  2. Macro-market thesis in **Agentic AI Governance** with verified Gartner, Forrester, Globe Market Research, and M&A figures.
  3. Clear plain-Portuguese walkthrough of how Agents Swarm works (`Queen 3s`, `Incubator`, `Scouts`, `Inspector 4D`, `MCP Lab`, `Shadow Takeover`) and direct CTA/CLI snippet for `https://github.com/hsnlabs-ai/agents-swarm`.
  4. Full **Lu do Magalu** empirical case study section (9M+ conversations, R$ 100M+ sales, 4 audited failures, 20k+ LinkedIn reach, 600 reads, client CPF gate reaction).
  5. Confidential-safe **Índice Brasileiro de Superfície Conversacional** built by a deterministic sanitizer script from `marketplace_candidates.json`: 9 sector breakdowns (`342` total), `20` homologated cards/rows with local cached logos + monogram fallback, objective exposure tags (`Acesso público aberto` vs `Barreira imediata de CPF ou login`), purpose, inferred architecture, and paginated searchable view of `322` candidates with zero E.164 phone numbers or attack payloads exposed.
  6. Next-steps roadmap section detailing **CPF accountability** (`Agents Swarm` + `Leveson` nominal sign-off and drift lock).
  7. Automated validation gates, headless Playwright visual verification at `1440x900` and `390x844`, and live deployment verification on `https://hsnlabs.ai/agents-swarm/`.

* **Out-of-Scope Non-Goals:**
  1. Bilingual `/en/agents-swarm/` translation in this iteration (explicitly PT-only per owner direction).
  2. Publishing unverified multi-turn vulnerability claims or exploits against the `19` non-Magalu homologated companies or `322` candidates.
  3. Exposing `whatsapp_e164`, `phone_e164`, `discovery_vector`, or attack payloads in public HTML, JSON, or Git history.
  4. Re-architecting `/produtos/agents-swarm/` or migrating the editorial website to Paper Wireframe UI.
  5. Live backend API, database server, or real-time WhatsApp triggering from the public static page.

## Alternatives Weighed

1. **Overwrite `/produtos/agents-swarm/` directly with Paper Wireframe UI (PT-only):**
   * *Rejected:* Breaks 12 automated bilingual/editorial assertions in `scripts/test_site_i18n_spec.py` (Gate S1/S3 EN mirror, Gate S9 institutional 5-column footer parity) and mixes incompatible surface tokens inside the editorial route tree.
2. **Copy `GardenMarketplaceModal.tsx` (2,614 lines React) or raw `marketplace_candidates.json` into `site_hsn_labs`:**
   * *Rejected:* Leaks all 342 `whatsapp_e164` / `phone_e164` numbers and scraping metadata into GitHub Pages, includes outdated `328` vs `322` counts, and introduces React runtime bloat into a pure static repo.
3. **Render all `342` items via runtime `google.com/s2/favicons` calls and publish fabricated "fragilities" for all `20` homologated brands:**
   * *Rejected:* Causes HTTP 429 throttling and silent 16x16 generic globes in browsers, and creates direct legal/reputational liability by asserting unaudited flaws for major regulated banks and pharmacies.
4. **Embed all `342` items purely as raw HTML table rows without pagination:**
   * *Rejected:* Bloats initial HTML/DOM and pollutes M2M Markdown mirrors (`setup_apollo_and_m2m.py`); mitigated via hybrid pre-rendered `20` homologated + sanitized `20`-per-page paginated JSON.

## Key Decisions & Staging for Next Steps

1. **Canonical Route & Navigation:** Deploy at `/agents-swarm/` (`site_hsn_labs/agents-swarm/index.html` + `index.md`), update `/portfolio/index.html` card `#agents-swarm` to link directly to `/agents-swarm/` alongside GitHub, and update `scripts/test_site_i18n_spec.py`, `scripts/sync_sitemap.py`, `scripts/setup_apollo_and_m2m.py`, `llms.txt`, and `.git/hooks/pre-commit` to cleanly support `PT_ONLY_PRODUCT_PAGES`.
2. **Data Sanitization Pipeline:** Create `scripts/build_agents_swarm_directory.py` outputting `assets/data/agents-swarm-directory.json` and downloading/validating local logos into `assets/images/agents-swarm/logos/` with automatic typographic monogram fallback.
3. **Design System Compliance:** Implement pure **Paper Wireframe UI** (`PRODUCT_DESIGN.md`) using `#F3F4F1`, `#FFFFFF`, `#F8F9F6`, `#14181F` `1.25px` strokes, `#52B4FD`, `#D6EEFD`, E-Ink semantic washes (`#DCFCE7`, `#FEF3C7`, `#FEE2E2`), zero box-shadows, `Plus Jakarta Sans` + `Inter` (`tabular-nums`) + `JetBrains Mono`, fluid SVG architecture diagrams, and `390px` mobile-first card adaptation.
4. **Next Stage:** Proceed immediately to `/egm-draft` (section-by-section design document in `design_draft.md` -> `docs/designs/agents-swarm-landing.md`), followed by `/egm-review`, `/egm-resolve`, full build, visual QA, and live GitHub Pages deployment.
