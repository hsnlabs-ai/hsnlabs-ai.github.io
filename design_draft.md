# Agents Swarm Landing Page & Brazilian Conversational Surface Index

*   **Author:** Hugo Nascimento (`hugonotnice`)
*   **Status:** Draft
*   **Date:** 2026-12-01

--------------------------------------------------------------------------------

## Overview

This design defines a standalone Portuguese product landing page and Brazilian conversational surface directory for **Agents Swarm** at `https://hsnlabs.ai/agents-swarm/`, built inside `/Users/hugosoares/site_hsn_labs` for static GitHub Pages deployment. The page uses the **Paper Wireframe UI** standard (`PRODUCT_DESIGN.md`) to present how the platform audits WhatsApp and Web AI agents before and during production, links directly to the open-source repository `https://github.com/hsnlabs-ai/agents-swarm`, frames the product within the **Agentic AI Governance** macro-market with primary analyst and M&A benchmarks, details the empirical **Lu do Magalu** case study, introduces the next-phase **CPF nominal accountability** roadmap alongside **Leveson**, and renders a sanitized public directory of `342` Brazilian enterprise conversational channels (`20` homologated and `322` candidates across `9` sectors).

## The Problem

1. **Product Positioning & Pitch Readiness Gap:** The current editorial page at `/produtos/agents-swarm/` reflects an outdated snapshot (`v1.6.3`), opens with biological and academic jargon (`estigmergia`, `homeostase`, `ontologia`) rather than plain engineering and business outcomes, omits newer capabilities (`MCP Lab`, `Shadow Takeover`, `Incubator`), and shows zero evidence of the `342`-company Brazilian addressable market cataloged inside the Playground.
2. **Design System & Regression Gate Collision:** `BRAND.md` Section 7 and `PRODUCT_DESIGN.md` separate the institutional editorial website (`#f5f5f5`, `Cormorant Garamond 300`, `0px` corners, 5-column institutional footer) from SaaS product interfaces (`Paper Wireframe UI`: `#F3F4F1`, `#14181F` `1.25px` structural strokes, `Plus Jakarta Sans` + `Inter` + `JetBrains Mono`, `6px–10px` radius, zero shadows). Mixing Paper Wireframe UI into `/produtos/agents-swarm/` breaks `scripts/test_site_i18n_spec.py` bilingual and footer parity gates.
3. **Legal & PII Leakage Risk in Raw Catalog Data:** The Playground source file `marketplace_candidates.json` (`342` rows) contains `whatsapp_e164` and `phone_e164` numbers in every record, numeric phone suffixes in `entry_id`, internal discovery dorking metadata (`validation_metadata_json`, `discovery_vector`), third-party `google.com/s2/favicons` URLs, and parentheses in `Multilaser (Multi)` that violate the site's zero-parentheses policy. Moreover, only **Lu do Magalu** has a complete empirical failure dossier; attributing unverified vulnerabilities to the other `19` homologated brands or `322` candidates creates legal and credibility risk.

**Proposed Solution:** Deploy a dedicated PT-BR product surface at `/agents-swarm/` in pure Paper Wireframe UI backed by a deterministic build-time sanitizer script that extracts strictly allowlisted public fields, caches and validates local brand icons with deterministic SVG monogram fallbacks, distinguishes objective first-layer surface posture (`PUBLIC_OPEN` vs `AUTH_GATE_IMMEDIATE`) from the full **Lu do Magalu** failure dossier, and passes dedicated static integrity and browser layout checks at `1440px` and `390px`.

## Goals

*   Deliver an understandable value proposition in under 5 seconds in plain Portuguese, naming and explaining all six product pillars (`Queen 3s`, `Incubator`, `Scouts`, `Inspector 4D`, `MCP Lab`, `Shadow Takeover`) with direct CTAs to the GitHub repository and the Brazilian index.
*   Apply `PRODUCT_DESIGN.md` Paper Wireframe UI strictly (`#F3F4F1` canvas, `#FFFFFF` cards, `#F8F9F6` inset panels, `#14181F` `1.25px` strokes, `#52B4FD` primary CTA, `#D6EEFD` active selection, E-Ink semantic status tags, zero box-shadows) with zero horizontal overflow at `1440px` and `390px` viewports.
*   Anchor the macro-market positioning in **Agentic AI Governance** using verified Gartner, Forrester, Globe Market Research, and runtime AI security M&A data, paired with a dedicated section on **CPF nominal accountability** connecting external audits (`Agents Swarm`) to internal policy sign-off (`Leveson`).
*   Present the **Lu do Magalu** empirical case study (`9M+` conversations, `R$ 100M+` sales, 4 audited production failures, `20k+` LinkedIn reach, `600` article reads, and client CPF gate response) alongside a summary visual of the audit report.
*   Render the **Índice Brasileiro de Superfície Conversacional** covering all `342` unique entries (`20` homologated + `322` candidates across `9` sectors) with `0` exposed E.164 phone numbers, `0` scraping/dorking vectors, `0` runtime calls to `google.com/s2/favicons`, `0` parentheses in visible PT-BR copy, and `0` unverified vulnerability claims against the `19` non-Magalu homologated companies.
*   Keep all existing `18` bilingual route pairs in `scripts/test_site_i18n_spec.py` passing (`100%` pass) while registering `/agents-swarm/` in sitemap, portfolio navigation, M2M `.md` mirror, `llms.txt`, and `pre-commit` safety checks.

## Non-Goals

*   Building an English `/en/agents-swarm/` mirror in this release (explicitly scoped to Portuguese only per owner decision).
*   Overwriting or breaking `/produtos/agents-swarm/` and `/en/products/agents-swarm/` editorial pages.
*   Publishing unverified behavioral vulnerability accusations against the `19` non-Magalu homologated brands or the `322` queue candidates.
*   Executing live WhatsApp probes, backend FastAPI calls, or storing SQLite state inside the public GitHub Pages repository.
*   Using runtime React bundles, external icon CDNs, or desktop-locked fixed pixel widths (`1440px`).

## Open Questions

*   None blocking Overview & Goals. Technical pipeline boundaries and static packaging structure will be finalized in the Technical Plan section.

## Critical User Journeys (CUJs)

### CUJ 1: Executive & Jury Value Comprehension (Aurora Beyond Pitch Day)
*   **Given**: A jury member or enterprise executive opens `https://hsnlabs.ai/agents-swarm/` on desktop (`1440px`) or mobile (`390px`).
*   **When**: They scan the hero, market benchmarks, Lu do Magalu empirical case study, and the Brazilian Conversational Surface Index.
*   **Then**: Within 5 seconds they identify Agents Swarm as an automated pre-production and continuous governance/testing platform for WhatsApp and Web AI agents, see verified Agentic AI Governance market demand, inspect `342` mapped Brazilian brands (`20` homologated, `322` queued across `9` sectors) without exposed phone numbers or fabricated claims, and see how external auditing connects to future CPF accountability.

### CUJ 2: Technical Discovery & Repository Access (CTO / Engineering Lead)
*   **Given**: A technical evaluator wants to inspect how the runtime works and verify the open-source codebase.
*   **When**: They switch through the interactive Paper Wireframe module tabs (`Spatial Hive`, `Inspector 4D`, `Incubator`, `MCP Lab`, `Shadow Takeover`) and click the repository CTA or copy the quickstart command.
*   **Then**: Each tab displays a fluid architectural topology, concrete capabilities without biological jargon bloat, and working links to `https://github.com/hsnlabs-ai/agents-swarm` and `/produtos/agents-swarm/protocolo/`.

### CUJ 3: Market Index Filtering & Confidential Audit Request
*   **Given**: A visitor explores the Brazilian Conversational Surface Index section.
*   **When**: They filter by status (`Homologados` vs `Candidatos`), sector (`9` verticals), edge posture (`Acesso público aberto` vs `Barreira imediata de CPF ou login`), or search by company name.
*   **Then**: Matching paginated cards/rows render deterministically with local cached icons or SVG monogram fallbacks, showing agent purpose, observed architecture, and objective surface classification, while deep multi-turn diagnostic reports for non-Magalu entities direct to a confidential request flow.

### CUJ 4: Deterministic Build, Sanitization & Safe GitHub Pages Deploy
*   **Given**: Source catalog `marketplace_candidates.json` updates or static page assets change locally.
*   **When**: The author runs the sanitizer generator, site test suite, and `git commit` / `git push` to `hsnlabs-ai/hsnlabs-ai.github.io`.
*   **Then**: Pre-commit gates validate zero leaked phone/dork patterns, zero parentheses in PT-BR text, valid accentuation, verified local assets, clean `390px` and `1440px` rendering, and live HTTP 200 availability on `https://hsnlabs.ai/agents-swarm/`.
