#!/usr/bin/env python3
"""
Deterministic build-time sanitizer and icon cacher for the Agents Swarm
Brazilian Conversational Surface Index (`agents-swarm-directory.json`).
"""

from __future__ import annotations

import argparse
import hashlib
import html
import json
import re
import struct
import urllib.request
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime, timezone
from pathlib import Path

SOURCE_JSON = Path("/Users/hugosoares/Apps/agents-swarm-playground/data/marketplace_candidates.json")
SITE_ROOT = Path("/Users/hugosoares/site_hsn_labs")
OUT_JSON = SITE_ROOT / "assets" / "data" / "agents-swarm-directory.json"
LOGOS_DIR = SITE_ROOT / "assets" / "images" / "agents-swarm" / "logos"
TARGET_HTML = SITE_ROOT / "agents-swarm" / "index.html"

FORBIDDEN_KEYS = {
    "whatsapp_e164",
    "phone_e164",
    "entry_id",
    "validation_metadata_json",
    "discovery_vector",
    "discovery_source",
    "suggested_mission",
}

ARCH_NORMALIZATION = {
    "genai e catálogo": "GenAI e Catálogo",
    "ia generativa e catálogo": "IA Generativa e Catálogo",
    "híbrido nlu e menus": "Híbrido NLU e Menus",
    "híbrido watson e azure": "Híbrido Watson e Azure",
    "ura de texto e menus": "URA de Texto e Menus",
    "árvore de decisão": "Árvore de Decisão",
    "multiagente e catálogo": "Multiagente e Catálogo",
}

TOP10_RANKING_ORDER = {
    "Lu do Magalu": 1,
    "Claro": 2,
    "Carrefour": 3,
    "O Boticário": 4,
    "Banco do Brasil": 5,
    "BIA do Bradesco": 6,
    "Pão de Açúcar": 7,
    "Lojas Renner": 8,
    "Vivo Aura": 9,
    "Itaú": 10,
}

USERS_MIL_DATA = {
    "Lu do Magalu": ("7.700 mil", "Usuários únicos na Lu WhatsApp em 8 meses · E-Commerce Brasil"),
    "Claro": ("57.000 mil", "Usuários únicos em canais digitais e WhatsApp · Mobile Time"),
    "Carrefour": ("35.000 mil", "Cadastrados no Meu Carrefour com 75% no WhatsApp · Exame e Meta"),
    "O Boticário": ("26.000 mil", "Clientes no programa integrado ao WhatsApp das lojas · SPMJ"),
    "Banco do Brasil": ("20.100 mil", "Usuários atendidos via WhatsApp em 5 meses · Imprensa BB"),
    "BIA do Bradesco": ("20.000 mil", "Clientes ativos usando a BIA · Consumidor Moderno"),
    "Pão de Açúcar": ("20.000 mil", "Cadastrados no Cliente Mais integrado ao canal · Época Negócios"),
    "Lojas Renner": ("18.000 mil", "Clientes ativos no CRM omnicanal com WhatsApp · ECBR"),
    "Vivo Aura": ("4.300 mil", "Usuários mensais na Aura via WhatsApp · O Globo"),
    "Itaú": ("4.000 mil+", "Usuários no bot WhatsApp com 13M chats mensais · Mobile Time"),
    "Inter Seven": ("9.000 mil", "Atendimentos anuais da Babi e 5M na Seven · Mobile Time"),
    "Natura Nat": ("1.500 mil", "Consultoras no Brasil em canais digitais e Nat · Broadcast"),
    "Gol Linhas Aéreas": ("895 mil+", "Consultas autônomas anuais da assistente Gal · Inbenta"),
    "Droga Raia": ("51.700 mil", "Clientes ativos no ecossistema digital RD Saúde · Balanço RD"),
    "Drogasil": ("51.700 mil", "Clientes ativos no ecossistema digital RD Saúde · Balanço RD"),
    "Caixa Econômica": ("150.000 mil", "Downloads acumulados no Caixa Tem com WhatsApp · Caixa"),
}

# Known SHA-256 of Google's default 16x16 globe placeholder PNG if ever returned
GOOGLE_GENERIC_GLOBE_HASHES: set[str] = set()


def clean_text(val: str) -> str:
    txt = str(val or "").strip()
    # Replace parentheticals with clean middle dot or comma separator (zero parentheses policy)
    txt = re.sub(r"\s*\(\s*([^)]+?)\s*\)", r" · \1", txt)
    txt = txt.replace("(", "").replace(")", "").replace("—", ",").replace("–", ",")
    txt = re.sub(r"\s{2,}", " ", txt).strip()
    return txt


def normalize_architecture(val: str) -> str:
    cleaned = clean_text(val)
    if not cleaned:
        return "Atendimento Automatizado"
    lowered = cleaned.lower()
    if lowered in ARCH_NORMALIZATION:
        return ARCH_NORMALIZATION[lowered]
    return cleaned[0].upper() + cleaned[1:]


def make_clean_slug(name: str, domain: str, used_slugs: set[str]) -> str:
    base = re.sub(r"[^a-z0-9]+", "-", clean_text(name).lower()).strip("-")
    if not base:
        base = re.sub(r"[^a-z0-9]+", "-", (domain or "agente").lower()).strip("-")
    slug = f"br-{base}"
    if slug not in used_slugs:
        used_slugs.add(slug)
        return slug
    idx = 2
    while f"{slug}-{idx}" in used_slugs:
        idx += 1
    final_slug = f"{slug}-{idx}"
    used_slugs.add(final_slug)
    return final_slug


def png_dimensions(data: bytes) -> tuple[int, int] | None:
    if len(data) < 24 or data[:8] != b"\x89PNG\r\n\x1a\n":
        return None
    w, h = struct.unpack(">II", data[16:24])
    return (w, h)


def fetch_and_validate_logo(domain: str, refresh: bool = False) -> str | None:
    clean_domain = re.sub(r"[^a-z0-9.\-]", "", (domain or "").strip().lower())
    if not clean_domain or "." not in clean_domain:
        return None

    LOGOS_DIR.mkdir(parents=True, exist_ok=True)
    safe_name = re.sub(r"[^a-z0-9.\-]", "_", clean_domain)
    out_file = LOGOS_DIR / f"{safe_name}.png"
    public_path = f"/assets/images/agents-swarm/logos/{safe_name}.png"

    if out_file.exists() and not refresh:
        data = out_file.read_bytes()
        dims = png_dimensions(data)
        if dims and dims[0] >= 32 and dims[1] >= 32 and len(data) > 400:
            return public_path

    url = f"https://www.google.com/s2/favicons?domain={clean_domain}&sz=128"
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=6) as resp:
            if resp.status != 200:
                return None
            data = resp.read()
        dims = png_dimensions(data)
        # Google returns a tiny 16x16 generic globe when no real icon exists
        if not dims or dims[0] < 32 or dims[1] < 32 or len(data) <= 450:
            if out_file.exists():
                out_file.unlink()
            return None
        digest = hashlib.sha256(data).hexdigest()
        if digest in GOOGLE_GENERIC_GLOBE_HASHES:
            return None
        out_file.write_bytes(data)
        return public_path
    except Exception:
        return None


def build_directory(fetch_logos: bool = True) -> dict:
    raw = json.loads(SOURCE_JSON.read_text(encoding="utf-8"))
    source_sha = hashlib.sha256(SOURCE_JSON.read_bytes()).hexdigest()[:16]

    unique_domains = sorted({(x.get("domain") or "").strip().lower() for x in raw if x.get("domain")})
    domain_logo_map: dict[str, str | None] = {}

    if fetch_logos:
        with ThreadPoolExecutor(max_workers=20) as pool:
            futs = {pool.submit(fetch_and_validate_logo, d, False): d for d in unique_domains}
            for fut in as_completed(futs):
                d = futs[fut]
                domain_logo_map[d] = fut.result()
    else:
        for d in unique_domains:
            safe_name = re.sub(r"[^a-z0-9.\-]", "_", d)
            candidate = LOGOS_DIR / f"{safe_name}.png"
            domain_logo_map[d] = f"/assets/images/agents-swarm/logos/{safe_name}.png" if candidate.exists() else None

    # Sort Top 10 verified first (1..10), then remaining homologated alphabetically, then candidates
    def sort_key(item: dict):
        is_hom = str(item.get("homologation_status") or "").upper() == "HOMOLOGATED"
        name = clean_text(item.get("company_name") or item.get("brand_name") or "")
        top10_pos = TOP10_RANKING_ORDER.get(name, 999) if is_hom else 999
        return (0 if is_hom else 1, top10_pos, name.lower())

    sorted_raw = sorted(raw, key=sort_key)
    used_slugs: set[str] = set()
    items = []
    sector_counts: dict[str, int] = {}
    arch_counts: dict[str, int] = {}
    hom_count = 0
    cand_count = 0
    public_open_count = 0
    auth_gate_count = 0

    for idx, r in enumerate(sorted_raw, 1):
        company = clean_text(r.get("company_name") or r.get("brand_name") or "")
        brand = clean_text(r.get("brand_name") or company)
        domain = clean_text(r.get("domain") or "").lower()
        sector_short = clean_text(r.get("sector") or "geral")
        market_cat = clean_text(r.get("market_category") or sector_short)
        arch = normalize_architecture(r.get("bot_architecture") or "")
        barrier = str(r.get("access_barrier") or "PUBLIC_OPEN").upper()
        if barrier not in ("PUBLIC_OPEN", "AUTH_GATE_IMMEDIATE"):
            barrier = "PUBLIC_OPEN"
        barrier_label = (
            "Acesso público aberto" if barrier == "PUBLIC_OPEN" else "Barreira imediata de CPF ou login"
        )
        status = str(r.get("homologation_status") or "CANDIDATE").upper()
        if status == "HOMOLOGATED":
            hom_count += 1
        else:
            cand_count += 1
        if barrier == "PUBLIC_OPEN":
            public_open_count += 1
        else:
            auth_gate_count += 1

        evidence = clean_text(r.get("evidence") or "Assistente conversacional comercial em operação.")
        # Special clarity for non-Magalu homologated items vs Magalu empirical dossier
        is_magalu = "magalu" in company.lower()
        if is_magalu:
            diagnostic_scope = "Dossiê completo · 4 falhas empíricas comprovadas"
            diagnostic_summary = "Fuga de escopo em código Swift, falso positivo hostil, risco sanitário Anvisa e colapso vetorial, com trava de CPF posterior."
        elif status == "HOMOLOGATED":
            diagnostic_scope = "Homologação de borda · Laudo aprofundado sob NDA"
            if barrier == "PUBLIC_OPEN":
                diagnostic_summary = "Canal comercial verificado em superfície aberta sem trava prévia de identificação."
            else:
                diagnostic_summary = "Canal comercial verificado com exigência imediata de CPF ou autenticação na entrada."
        else:
            diagnostic_scope = "Candidato na fila de auditoria"
            diagnostic_summary = "Mapeado no censo de mercado aguardando bateria de 3 turnos em ambiente autorizado."

        sector_counts[market_cat] = sector_counts.get(market_cat, 0) + 1
        arch_counts[arch] = arch_counts.get(arch, 0) + 1
        slug_id = make_clean_slug(company, domain, used_slugs)
        is_top10 = status == "HOMOLOGATED" and company in TOP10_RANKING_ORDER
        users_info = USERS_MIL_DATA.get(company)
        if users_info:
            users_approx_mil, users_source_note = users_info
        elif status == "HOMOLOGATED":
            users_approx_mil = "Não divulgado"
            users_source_note = "Operação ativa sem abertura pública por canal"
        else:
            users_approx_mil = "Em apuração"
            users_source_note = "Levantamento previsto após homologação"

        items.append({
            "rank": idx,
            "slug_id": slug_id,
            "company_name": company,
            "brand_name": brand,
            "domain": domain,
            "sector": sector_short,
            "market_category": market_cat,
            "bot_architecture": arch,
            "users_approx_mil": users_approx_mil,
            "users_source_note": users_source_note,
            "is_top10": is_top10,
            "access_barrier": barrier,
            "access_barrier_label": barrier_label,
            "homologation_status": status,
            "evidence": evidence,
            "diagnostic_scope": diagnostic_scope,
            "diagnostic_summary": diagnostic_summary,
            "has_full_public_case": is_magalu,
            "logo_path": domain_logo_map.get(domain),
        })

    sectors_list = [
        {"name": k, "count": v}
        for k, v in sorted(sector_counts.items(), key=lambda kv: (-kv[1], kv[0]))
    ]
    logos_cached = sum(1 for it in items if it["logo_path"])

    payload = {
        "_meta": {
            "generated_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
            "source_sha256": source_sha,
            "total_count": len(items),
            "homologated_count": hom_count,
            "candidate_count": cand_count,
            "public_open_count": public_open_count,
            "auth_gate_count": auth_gate_count,
            "logos_cached_count": logos_cached,
            "sectors": sectors_list,
        },
        "items": items,
    }
    return payload


def verify_sanitized_payload(payload: dict) -> None:
    serialized = json.dumps(payload, ensure_ascii=False)
    for k in FORBIDDEN_KEYS:
        assert f'"{k}"' not in serialized, f"Forbidden key leaked: {k}"
    assert "(" not in serialized and ")" not in serialized, "Parentheses leaked in directory JSON"
    assert "—" not in serialized and "–" not in serialized, "Em-dash/en-dash leaked in directory JSON"
    assert "wa.me" not in serialized.lower(), "wa.me string leaked in directory JSON"
    assert not re.search(r'"55\d{8,}"', serialized), "Brazilian E.164 pattern leaked in directory JSON"
    meta = payload["_meta"]
    assert meta["total_count"] == 342, f"Expected 342 entries, got {meta['total_count']}"
    assert meta["homologated_count"] == 20, f"Expected 20 homologated, got {meta['homologated_count']}"
    assert meta["candidate_count"] == 322, f"Expected 322 candidates, got {meta['candidate_count']}"
    slugs = [x["slug_id"] for x in payload["items"]]
    assert len(slugs) == len(set(slugs)), "Duplicate slug_id detected"


def render_ssr_homologated_html(payload: dict) -> str:
    top10 = [x for x in payload["items"] if x.get("is_top10")]
    rows = []
    for item in top10:
        initials = "".join([w[0] for w in item["company_name"].split()[:2]]).upper() or "AG"
        if item["logo_path"]:
            logo_html = (
                f'<span class="brand-avatar">'
                f'<img src="{html.escape(item["logo_path"])}" alt="{html.escape(item["company_name"])}" width="24" height="24" loading="lazy" decoding="async" onerror="this.style.display=\'none\';this.nextElementSibling.style.display=\'flex\';">'
                f'<span class="brand-monogram" style="display:none">{html.escape(initials)}</span>'
                f'</span>'
            )
        else:
            logo_html = f'<span class="brand-avatar"><span class="brand-monogram">{html.escape(initials)}</span></span>'
        badge_cls = "tag-warn" if item["access_barrier"] == "PUBLIC_OPEN" else "tag-ok"
        case_badge = (
            '<span class="wire-tag tag-red">Dossiê público</span>'
            if item["has_full_public_case"]
            else '<span class="wire-tag tag-cyan">Homologado</span>'
        )
        rows.append(
            f'<tr data-slug="{html.escape(item["slug_id"])}">'
            f'<td class="mono tabular">{item["rank"]:02d}</td>'
            f'<td><div class="company-cell">{logo_html}<div><div class="company-name">{html.escape(item["company_name"])}</div><div class="company-domain mono">{html.escape(item["domain"])}</div></div></div></td>'
            f'<td>{html.escape(item["market_category"])}</td>'
            f'<td>{html.escape(item["evidence"])}</td>'
            f'<td><span class="mono users-chip tabular">{html.escape(item["users_approx_mil"])}</span><div class="diag-note">{html.escape(item["users_source_note"])}</div></td>'
            f'<td><span class="wire-tag {badge_cls}">{html.escape(item["access_barrier_label"])}</span></td>'
            f'<td>{case_badge}<div class="diag-note">{html.escape(item["diagnostic_summary"])}</div></td>'
            f'</tr>'
        )
    return "\n".join(rows)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true", help="Validate existing JSON without rewriting or downloading")
    parser.add_argument("--skip-logos", action="store_true", help="Skip downloading remote favicons")
    args = parser.parse_args()

    if args.check:
        assert OUT_JSON.exists(), f"Missing {OUT_JSON}"
        payload = json.loads(OUT_JSON.read_text(encoding="utf-8"))
        verify_sanitized_payload(payload)
        print(
            f"CHECK OK: {payload['_meta']['total_count']} entries "
            f"({payload['_meta']['homologated_count']} homologated, {payload['_meta']['candidate_count']} candidates), "
            f"{payload['_meta']['logos_cached_count']} logos cached."
        )
        return

    payload = build_directory(fetch_logos=not args.skip_logos)
    verify_sanitized_payload(payload)
    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    OUT_JSON.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    print(
        f"BUILT OK: {OUT_JSON} -> {payload['_meta']['total_count']} entries, "
        f"{payload['_meta']['logos_cached_count']} local logos cached."
    )

    if TARGET_HTML.exists():
        content = TARGET_HTML.read_text(encoding="utf-8")
        ssr_rows = render_ssr_homologated_html(payload)
        updated = re.sub(
            r"(<!-- HOMOLOGATED_SSR_START -->).*?(<!-- HOMOLOGATED_SSR_END -->)",
            f"\\1\n{ssr_rows}\n\\2",
            content,
            flags=re.DOTALL,
        )
        if updated != content:
            TARGET_HTML.write_text(updated, encoding="utf-8")
            print(f"UPDATED SSR rows in {TARGET_HTML}")


if __name__ == "__main__":
    main()
