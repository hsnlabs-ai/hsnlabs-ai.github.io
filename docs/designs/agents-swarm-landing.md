# Agents Swarm Landing Page & Brazilian Conversational Surface Index

*   **Author:** Hugo Nascimento (`hugonotnice`)
*   **Status:** Approved for Implementation
*   **Date:** 2026-12-01

--------------------------------------------------------------------------------

## Overview

This design defines a standalone Portuguese product landing page and Brazilian conversational surface directory for **Agents Swarm** at `https://hsnlabs.ai/agents-swarm/`, built inside `/Users/hugosoares/site_hsn_labs` for static GitHub Pages deployment. The page uses the **Paper Wireframe UI** standard (`PRODUCT_DESIGN.md`) to present how the platform audits WhatsApp and Web AI agents before and during production, links directly to `https://github.com/hsnlabs-ai/agents-swarm`, frames the product within the **Agentic AI Governance** macro-market with primary analyst and M&A benchmarks, details the empirical **Lu do Magalu** case study, introduces the next-phase **CPF nominal accountability** roadmap alongside **Leveson**, and renders a sanitized public directory of `342` Brazilian enterprise conversational channels (`20` homologated and `322` candidates across `9` sectors).

## The Problem

1. **Product Positioning & Pitch Readiness Gap:** `/produtos/agents-swarm/` reflects an outdated snapshot, opens with biological jargon (`estigmergia`, `homeostase`, `ontologia`), omits newer capabilities (`MCP Lab`, `Shadow Takeover`, `Incubator`), and lacks the `342`-company Brazilian addressable market cataloged inside the Playground.
2. **Design System & Regression Gate Collision:** `BRAND.md` Section 7 and `PRODUCT_DESIGN.md` separate the institutional editorial website (`#f5f5f5`, `Cormorant Garamond 300`, `0px` corners, 5-column institutional footer) from SaaS product interfaces (`Paper Wireframe UI`: `#F3F4F1`, `#14181F` `1.25px` structural strokes, `Plus Jakarta Sans` + `Inter` + `JetBrains Mono`, `6px–10px` radius, zero shadows). Mixing Paper Wireframe UI into `/produtos/agents-swarm/` breaks `scripts/test_site_i18n_spec.py` bilingual and footer parity gates.
3. **Legal & PII Leakage Risk in Raw Catalog Data:** `marketplace_candidates.json` (`342` rows) embeds `whatsapp_e164` and `phone_e164` in every record, phone suffixes inside `entry_id`, scraping/dorking fields (`validation_metadata_json`, `discovery_vector`), third-party `google.com/s2/favicons` URLs, and parentheses in `Multilaser (Multi)`. Moreover, only **Lu do Magalu** has a verified empirical failure dossier; attributing unverified flaws to the other `19` homologated brands or `322` candidates creates legal and credibility risk.

**Proposed Solution:** Deploy `/agents-swarm/` as a dedicated PT-BR product surface in pure Paper Wireframe UI backed by a build-time sanitizer script (`scripts/build_agents_swarm_directory.py`) emitting strictly allowlisted public fields (`assets/data/agents-swarm-directory.json`) and locally validated brand icons with SVG monogram fallbacks, separating objective first-layer surface posture (`PUBLIC_OPEN` vs `AUTH_GATE_IMMEDIATE`) from the full **Lu do Magalu** empirical case study.

## Goals

*   Deliver a 5-second plain-Portuguese value proposition naming and explaining all six modules (`Queen 3s`, `Incubator`, `Scouts`, `Inspector 4D`, `MCP Lab`, `Shadow Takeover`) with direct CTAs to GitHub and the Brazilian index.
*   Apply `PRODUCT_DESIGN.md` Paper Wireframe UI strictly (`#F3F4F1`, `#FFFFFF`, `#F8F9F6`, `#14181F` `1.25px` strokes, `#52B4FD` primary CTA, `#D6EEFD` active selection, E-Ink semantic tags, zero shadows) across desktop (`1440px`) and mobile (`390px`) with zero horizontal overflow.
*   Anchor macro-market positioning in **Agentic AI Governance** (Gartner, Forrester, Globe Market Research, runtime AI security M&As) and connect external audits to **CPF nominal accountability** (`Leveson` roadmap).
*   Feature the **Lu do Magalu** empirical case study (`9M+` conversations, `R$ 100M+` sales, 4 audited failures, `20k+` LinkedIn impressions, `600` reads, and client CPF gate response).
*   Render the **Índice Brasileiro de Superfície Conversacional** covering all `342` unique sanitized entries (`20` homologated + `322` candidates across `9` sectors) with zero leaked E.164 numbers, zero runtime external favicon calls, zero parentheses in PT-BR copy, and zero unverified vulnerability claims.
*   Pass all `18` bilingual site test pairs plus dedicated static checks (`PT_ONLY_PRODUCT_PAGES` and Gate S13 PII leak prevention) before live push.

## Non-Goals

*   English `/en/agents-swarm/` translation in this release.
*   Modifying `/produtos/agents-swarm/` or `/en/products/agents-swarm/` editorial templates.
*   Publishing unverified behavioral vulnerability claims against non-Magalu companies.
*   Live FastAPI/SQLite runtime or dynamic backend triggers on GitHub Pages.

## Critical User Journeys (CUJs)

### CUJ 1: Executive & Jury Comprehension
*   **Given**: A Pitch Day reviewer opens `https://hsnlabs.ai/agents-swarm/` on desktop or mobile.
*   **When**: They review the hero, market sizing, Lu do Magalu findings, and the 342-company Brazilian index.
*   **Then**: They verify real demand across 9 verticals, empirical proof of failure detection, GitHub transparency, and the CPF accountability roadmap without encountering leaked phone numbers or ungrounded claims.

### CUJ 2: Technical Discovery & GitHub Access
*   **Given**: A CTO evaluates architecture and runtime readiness.
*   **When**: They inspect the 6 module tabs (`Spatial Hive · Queen 3s`, `Incubator`, `Scouts`, `Inspector 4D`, `MCP Lab`, `Shadow Takeover`) and click the GitHub CTA or copy CLI commands.
*   **Then**: They read plain-Portuguese module boundaries, inspect the responsive SVG architecture diagram, and jump directly to `https://github.com/hsnlabs-ai/agents-swarm`.

### CUJ 3: Directory Search, Filtering & Confidential Request
*   **Given**: A user filters the Brazilian Conversational Surface Index.
*   **When**: They filter by status (`Homologados`, `Candidatos`, `Todos`), vertical (`9` sectors), or edge exposure (`Acesso público aberto`, `Barreira imediata de CPF ou login`), or search by company name.
*   **Then**: Paginated rows/cards update cleanly with locally cached icons or SVG monogram fallbacks, while deep diagnostic requests route to confidential contact (`hugo@hsnlabs.ai`).

### CUJ 4: Reproducible Build & Safe Deployment
*   **Given**: Source catalog changes or page copy updates occur.
*   **When**: Running `scripts/build_agents_swarm_directory.py`, `scripts/setup_apollo_and_m2m.py`, `scripts/test_site_i18n_spec.py`, and Playwright checks at `1440x900` and `390x844`.
*   **Then**: Static safety checks confirm zero PII leaks, zero parentheses, valid assets, clean layout, and HTTP 200 live rendering on `https://hsnlabs.ai/agents-swarm/`.

## Technical Plan (Architecture)

```text
Private Source Catalog (/Users/hugosoares/Apps/agents-swarm-playground/data/marketplace_candidates.json)
        │
        ▼ [Build-Time Only · scripts/build_agents_swarm_directory.py]
  ┌─────────────────────────────────────────────────────────────────────┐
  │ 1. Strict Allowlist Strip (drops E.164, dorks, numeric entry suffixes)│
  │ 2. Text Hygiene (removes parentheses, normalizes architecture labels) │
  │ 3. Offline Logo Validator (saves valid >=32px PNGs; detects 16px globe)│
  │ 4. Generates SHA-256 manifest + SSR HTML block for 20 homologated     │
  └─────────────────────────────────────────────────────────────────────┘
        │                                       │
        ▼                                       ▼
assets/data/agents-swarm-directory.json    agents-swarm/index.html (Paper Wireframe UI)
  (342 sanitized entries + _meta)            ├── SSR: 20 homologated + 9 sector totals
                                             ├── Responsive SVG topology + 6 module tabs
                                             ├── Client fetch + pagination (20/page)
                                             └── Mobile cards (<960px) / Table (>=960px)
```

### Key Architectural Mechanics
1. **Isolated Product Shell:** `/agents-swarm/index.html` uses an isolated Paper Wireframe CSS system (`PRODUCT_DESIGN.md`), keeping its own compact Paper Wireframe top bar and footer rather than pulling editorial `footer_pt.html` or `Cormorant Garamond`. Registered in `PT_ONLY_PRODUCT_PAGES` in `scripts/test_site_i18n_spec.py`.
2. **Pre-Commit Safety Fix:** `.git/hooks/pre-commit` changes line 7 `grep -q "index.html"` to `grep -qE "^index\.html$"` so subpage edits never trigger root `og-image.png` regeneration. Gate S13 scans tracked `.html`, `.js`, and `.json` files in `agents-swarm/` and `assets/data/` to block any `whatsapp_e164`, `phone_e164`, `wa.me`, or `55\d{8,}` string.
3. **Hybrid SSR + Sanitized JSON:** Embedding the `20` homologated entries and `9` sector counts directly in HTML ensures crawlers and `setup_apollo_and_m2m.py` (`.md` mirror) index real brands without JS, while `fetch('/assets/data/agents-swarm-directory.json?v=...')` with timeout/retry UI powers instant filtering and 20-item pagination across all `342` records.
4. **Offline Logo Cache + Monogram Fallback:** Build script fetches unique domain favicons (`128px`), discards Google's generic `16x16` default globe by inspecting PNG `IHDR` dimensions and known generic byte hash, saves verified logos in `/assets/images/agents-swarm/logos/`, and sets `logo_path: null` when absent so the UI renders a crisp `1.25px solid #14181F` monogram badge in `JetBrains Mono`.
5. **Apollo & LGPD Consent Guard:** `agents-swarm/index.html` keeps tracking scripts gated behind `localStorage.getItem('hsn_cookie_consent') === 'accepted'`.

## Alternatives Considered

*   **Alternative A (Overwrite `/produtos/agents-swarm/` with Paper Wireframe UI):** Rejected because it breaks 12 bilingual and editorial footer gates in `test_site_i18n_spec.py` and mixes incompatible design systems inside the institutional route tree.
*   **Alternative B (Load raw `marketplace_candidates.json` client-side and call `google.com/s2/favicons` in browser):** Rejected because it leaks 342 E.164 phone numbers and scraping metadata into GitHub Pages and triggers HTTP 429 rate-limits / generic broken globes.
*   **Alternative C (Render all 342 rows purely as static HTML):** Rejected because it bloats HTML DOM and pollutes the M2M `.md` mirror; hybrid SSR (20 homologated + 9 sector summaries) plus paginated JSON resolves both.

## Non-Functional Requirements

*   **Security & Privacy:** Zero E.164 numbers, zero dork vectors, zero attack payloads in git history or public JSON. Only Lu do Magalu publishes audited behavioral faults; non-Magalu entities display verifiable surface classification (`Acesso público aberto` vs `Barreira imediata de CPF ou login`) and direct deep audit inquiries to `hugo@hsnlabs.ai`.
*   **Performance & Responsiveness:** Fluid layout verified at `1440x900` desktop and `390x844` mobile with zero horizontal overflow, `loading="lazy"` on directory icons, zero inline large base64 images, and deterministic `< 250 KB` sanitized JSON payload.
*   **Rollout & Rollback:** Single clean commit pushed to `hsnlabs-ai/hsnlabs-ai.github.io` (`main`); instant rollback via `git revert <sha>` and push.

## Detailed Implementation Plan

### Target Files to Create/Modify
1. `scripts/build_agents_swarm_directory.py` (Create): Reads Playground JSON, runs strict allowlist & parenthesis sanitization, caches validated logos to `assets/images/agents-swarm/logos/`, writes `assets/data/agents-swarm-directory.json`, and updates SSR markers in `agents-swarm/index.html`. Supports `--check` for verification.
2. `agents-swarm/index.html` (Create): Standalone PT-BR Paper Wireframe UI landing page covering Hero, Agentic AI Governance macro-market, 6 interactive architecture tabs + SVG topology, Lu do Magalu empirical case study, 342-entry Brazilian Index with filter/search/pagination, CPF accountability roadmap (`Leveson`), and GitHub quickstart.
3. `agents-swarm/index.md` (Create via `setup_apollo_and_m2m.py`): Clean Markdown mirror for M2M crawlers.
4. `portfolio/index.html` and `en/portfolio/index.html` (Modify): Add secondary/primary CTA on card `#agents-swarm` linking to `/agents-swarm/` alongside GitHub.
5. `scripts/test_site_i18n_spec.py`, `scripts/sync_sitemap.py`, `scripts/setup_apollo_and_m2m.py`, `llms.txt`, `.git/hooks/pre-commit` (Modify): Register `PT_ONLY_PRODUCT_PAGES`, add Gate S13 PII scanner, support PT-only URLs in sitemap & M2M, and scope pre-commit root `index.html` check.

### Verification Plan
*   `python3 scripts/build_agents_swarm_directory.py --check` exits `0`, asserting `342` unique sanitized entries (`20` homologated, `322` candidates), zero parentheses, and zero E.164 strings.
*   `python3 scripts/test_site_i18n_spec.py` exits `0` covering all `18` existing EN/PT pairs plus `/agents-swarm/` gates (S1, S2, S5, S6, S7, S8, S13).
*   Local HTTP server + Playwright headless browser check across `1440x900` and `390x844` verifying zero console errors, zero horizontal scroll (`scrollWidth <= clientWidth`), zero parentheses in rendered `innerText`, working tab switches, working search/pagination, and visual inspection of screenshots.
*   Live deployment `git push origin main` and curl/browser verification against `https://hsnlabs.ai/agents-swarm/`.

--------------------------------------------------------------------------------
*Drafted with EGM*
