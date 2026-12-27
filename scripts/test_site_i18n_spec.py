#!/usr/bin/env python3
import sys
import re
from pathlib import Path

SITE_DIR = Path("/Users/hugosoares/site_hsn_labs")

PAGES = [
    {"id": "home", "pt": SITE_DIR / "index.html", "en": SITE_DIR / "en" / "index.html", "path_pt": "/", "path_en": "/en/"},
    {"id": "bootcamp", "pt": SITE_DIR / "bootcamp" / "index.html", "en": SITE_DIR / "en" / "bootcamp" / "index.html", "path_pt": "/bootcamp/", "path_en": "/en/bootcamp/"},
    {"id": "assessment", "pt": SITE_DIR / "assessment" / "index.html", "en": SITE_DIR / "en" / "assessment" / "index.html", "path_pt": "/assessment/", "path_en": "/en/assessment/"},
    {"id": "advisory", "pt": SITE_DIR / "advisory" / "index.html", "en": SITE_DIR / "en" / "advisory" / "index.html", "path_pt": "/advisory/", "path_en": "/en/advisory/"},
    {"id": "portfolio", "pt": SITE_DIR / "portfolio" / "index.html", "en": SITE_DIR / "en" / "portfolio" / "index.html", "path_pt": "/portfolio/", "path_en": "/en/portfolio/"},
    {"id": "leveson", "pt": SITE_DIR / "leveson" / "index.html", "en": SITE_DIR / "en" / "leveson" / "index.html", "path_pt": "/leveson/", "path_en": "/en/leveson/"},
    {"id": "agents_swarm", "pt": SITE_DIR / "produtos" / "agents-swarm" / "index.html", "en": SITE_DIR / "en" / "products" / "agents-swarm" / "index.html", "path_pt": "/produtos/agents-swarm/", "path_en": "/en/products/agents-swarm/"},
    {"id": "agent_analyzer", "pt": SITE_DIR / "produtos" / "agent-analyzer" / "index.html", "en": SITE_DIR / "en" / "products" / "agent-analyzer" / "index.html", "path_pt": "/produtos/agent-analyzer/", "path_en": "/en/products/agent-analyzer/"},
    {"id": "honeycomb_protocol", "pt": SITE_DIR / "produtos" / "honeycomb-protocol" / "index.html", "en": SITE_DIR / "en" / "products" / "honeycomb-protocol" / "index.html", "path_pt": "/produtos/honeycomb-protocol/", "path_en": "/en/products/honeycomb-protocol/"},
    {"id": "stigmergy_mesh", "pt": SITE_DIR / "produtos" / "stigmergy-mesh" / "index.html", "en": SITE_DIR / "en" / "products" / "stigmergy-mesh" / "index.html", "path_pt": "/produtos/stigmergy-mesh/", "path_en": "/en/products/stigmergy-mesh/"},
    {"id": "swarm_self_healing", "pt": SITE_DIR / "produtos" / "swarm-self-healing" / "index.html", "en": SITE_DIR / "en" / "products" / "swarm-self-healing" / "index.html", "path_pt": "/produtos/swarm-self-healing/", "path_en": "/en/products/swarm-self-healing/"},
    {"id": "mcp", "pt": SITE_DIR / "mcp" / "index.html", "en": SITE_DIR / "en" / "mcp" / "index.html", "path_pt": "/mcp/", "path_en": "/en/mcp/"},
    {"id": "langchain", "pt": SITE_DIR / "langchain" / "index.html", "en": SITE_DIR / "en" / "langchain" / "index.html", "path_pt": "/langchain/", "path_en": "/en/langchain/"},
    {"id": "snowflake", "pt": SITE_DIR / "snowflake" / "index.html", "en": SITE_DIR / "en" / "snowflake" / "index.html", "path_pt": "/snowflake/", "path_en": "/en/snowflake/"},
    {"id": "databricks", "pt": SITE_DIR / "databricks" / "index.html", "en": SITE_DIR / "en" / "databricks" / "index.html", "path_pt": "/databricks/", "path_en": "/en/databricks/"},
    {"id": "braintrust", "pt": SITE_DIR / "braintrust" / "index.html", "en": SITE_DIR / "en" / "braintrust" / "index.html", "path_pt": "/braintrust/", "path_en": "/en/braintrust/"},
    {"id": "canvas", "pt": SITE_DIR / "canvas" / "index.html", "en": SITE_DIR / "en" / "canvas" / "index.html", "path_pt": "/canvas/", "path_en": "/en/canvas/"},
    {"id": "careers", "pt": SITE_DIR / "vagas" / "index.html", "en": SITE_DIR / "en" / "careers" / "index.html", "path_pt": "/vagas/", "path_en": "/en/careers/"},
    {"id": "careers_estagio", "pt": SITE_DIR / "vagas" / "estagio-engenharia-ia" / "index.html", "en": SITE_DIR / "en" / "careers" / "ai-engineering-intern" / "index.html", "path_pt": "/vagas/estagio-engenharia-ia/", "path_en": "/en/careers/ai-engineering-intern/"},
    {"id": "careers_banco_talentos", "pt": SITE_DIR / "vagas" / "banco-de-talentos" / "index.html", "en": SITE_DIR / "en" / "careers" / "talent-pool" / "index.html", "path_pt": "/vagas/banco-de-talentos/", "path_en": "/en/careers/talent-pool/"},
    {"id": "weekly_lyncas_ai_builder_junior_remoto", "pt": SITE_DIR / "vagas" / "lyncas-ai-builder-junior-remoto" / "index.html", "en": SITE_DIR / "en" / "careers" / "lyncas-ai-builder-junior-remoto" / "index.html", "path_pt": "/vagas/lyncas-ai-builder-junior-remoto/", "path_en": "/en/careers/lyncas-ai-builder-junior-remoto/"},
    {"id": "weekly_highlightta_engenheiro_software_ai_native_brasil", "pt": SITE_DIR / "vagas" / "highlightta-engenheiro-software-ai-native-brasil" / "index.html", "en": SITE_DIR / "en" / "careers" / "highlightta-engenheiro-software-ai-native-brasil" / "index.html", "path_pt": "/vagas/highlightta-engenheiro-software-ai-native-brasil/", "path_en": "/en/careers/highlightta-engenheiro-software-ai-native-brasil/"},
    {"id": "weekly_360dialog_especialista_automacao_ia_claude_brasil", "pt": SITE_DIR / "vagas" / "360dialog-especialista-automacao-ia-claude-brasil" / "index.html", "en": SITE_DIR / "en" / "careers" / "360dialog-especialista-automacao-ia-claude-brasil" / "index.html", "path_pt": "/vagas/360dialog-especialista-automacao-ia-claude-brasil/", "path_en": "/en/careers/360dialog-especialista-automacao-ia-claude-brasil/"},
    {"id": "weekly_hand_talk_senior_ai_application_engineer_remoto", "pt": SITE_DIR / "vagas" / "hand-talk-senior-ai-application-engineer-remoto" / "index.html", "en": SITE_DIR / "en" / "careers" / "hand-talk-senior-ai-application-engineer-remoto" / "index.html", "path_pt": "/vagas/hand-talk-senior-ai-application-engineer-remoto/", "path_en": "/en/careers/hand-talk-senior-ai-application-engineer-remoto/"},
    {"id": "weekly_incentivar_tech_lead_ia_agentes_mcp_remoto", "pt": SITE_DIR / "vagas" / "incentivar-tech-lead-ia-agentes-mcp-remoto" / "index.html", "en": SITE_DIR / "en" / "careers" / "incentivar-tech-lead-ia-agentes-mcp-remoto" / "index.html", "path_pt": "/vagas/incentivar-tech-lead-ia-agentes-mcp-remoto/", "path_en": "/en/careers/incentivar-tech-lead-ia-agentes-mcp-remoto/"},
    {"id": "weekly_mimica_senior_lead_ai_engineer_latam_remoto", "pt": SITE_DIR / "vagas" / "mimica-senior-lead-ai-engineer-latam-remoto" / "index.html", "en": SITE_DIR / "en" / "careers" / "mimica-senior-lead-ai-engineer-latam-remoto" / "index.html", "path_pt": "/vagas/mimica-senior-lead-ai-engineer-latam-remoto/", "path_en": "/en/careers/mimica-senior-lead-ai-engineer-latam-remoto/"},
    {"id": "weekly_jotpsych_product_engineer_coding_agents_latam", "pt": SITE_DIR / "vagas" / "jotpsych-product-engineer-coding-agents-latam" / "index.html", "en": SITE_DIR / "en" / "careers" / "jotpsych-product-engineer-coding-agents-latam" / "index.html", "path_pt": "/vagas/jotpsych-product-engineer-coding-agents-latam/", "path_en": "/en/careers/jotpsych-product-engineer-coding-agents-latam/"},
    {"id": "weekly_vida_hermosa_ai_software_engineer_latam_remoto", "pt": SITE_DIR / "vagas" / "vida-hermosa-ai-software-engineer-latam-remoto" / "index.html", "en": SITE_DIR / "en" / "careers" / "vida-hermosa-ai-software-engineer-latam-remoto" / "index.html", "path_pt": "/vagas/vida-hermosa-ai-software-engineer-latam-remoto/", "path_en": "/en/careers/vida-hermosa-ai-software-engineer-latam-remoto/"},
    {"id": "weekly_deloitte_agentic_ai_junior_recife", "pt": SITE_DIR / "vagas" / "deloitte-agentic-ai-junior-recife" / "index.html", "en": SITE_DIR / "en" / "careers" / "deloitte-agentic-ai-junior-recife" / "index.html", "path_pt": "/vagas/deloitte-agentic-ai-junior-recife/", "path_en": "/en/careers/deloitte-agentic-ai-junior-recife/"},
    {"id": "weekly_binario_analista_ia_agentes_mcp_sp", "pt": SITE_DIR / "vagas" / "binario-analista-ia-agentes-mcp-sp" / "index.html", "en": SITE_DIR / "en" / "careers" / "binario-analista-ia-agentes-mcp-sp" / "index.html", "path_pt": "/vagas/binario-analista-ia-agentes-mcp-sp/", "path_en": "/en/careers/binario-analista-ia-agentes-mcp-sp/"},
    {"id": "weekly_nubank_staff_engineer_ai_agents", "pt": SITE_DIR / "vagas" / "nubank-staff-engineer-ai-agents" / "index.html", "en": SITE_DIR / "en" / "careers" / "nubank-staff-engineer-ai-agents" / "index.html", "path_pt": "/vagas/nubank-staff-engineer-ai-agents/", "path_en": "/en/careers/nubank-staff-engineer-ai-agents/"},
    {"id": "weekly_dreamshift_software_engineer_ai_agents_runtime", "pt": SITE_DIR / "vagas" / "dreamshift-software-engineer-ai-agents-runtime" / "index.html", "en": SITE_DIR / "en" / "careers" / "dreamshift-software-engineer-ai-agents-runtime" / "index.html", "path_pt": "/vagas/dreamshift-software-engineer-ai-agents-runtime/", "path_en": "/en/careers/dreamshift-software-engineer-ai-agents-runtime/"},
    {"id": "weekly_loadsmart_senior_full_stack_mcp_agentes", "pt": SITE_DIR / "vagas" / "loadsmart-senior-full-stack-mcp-agentes" / "index.html", "en": SITE_DIR / "en" / "careers" / "loadsmart-senior-full-stack-mcp-agentes" / "index.html", "path_pt": "/vagas/loadsmart-senior-full-stack-mcp-agentes/", "path_en": "/en/careers/loadsmart-senior-full-stack-mcp-agentes/"},
    {"id": "weekly_clera_founding_harness_engineer", "pt": SITE_DIR / "vagas" / "clera-founding-harness-engineer" / "index.html", "en": SITE_DIR / "en" / "careers" / "clera-founding-harness-engineer" / "index.html", "path_pt": "/vagas/clera-founding-harness-engineer/", "path_en": "/en/careers/clera-founding-harness-engineer/"},
    {"id": "weekly_felix_pago_senior_ai_engineer_agentic_systems", "pt": SITE_DIR / "vagas" / "felix-pago-senior-ai-engineer-agentic-systems" / "index.html", "en": SITE_DIR / "en" / "careers" / "felix-pago-senior-ai-engineer-agentic-systems" / "index.html", "path_pt": "/vagas/felix-pago-senior-ai-engineer-agentic-systems/", "path_en": "/en/careers/felix-pago-senior-ai-engineer-agentic-systems/"},
    {"id": "weekly_trust_wallet_senior_ai_engineer_agent_workflows", "pt": SITE_DIR / "vagas" / "trust-wallet-senior-ai-engineer-agent-workflows" / "index.html", "en": SITE_DIR / "en" / "careers" / "trust-wallet-senior-ai-engineer-agent-workflows" / "index.html", "path_pt": "/vagas/trust-wallet-senior-ai-engineer-agent-workflows/", "path_en": "/en/careers/trust-wallet-senior-ai-engineer-agent-workflows/"},
    {"id": "privacy", "pt": SITE_DIR / "privacy-policy" / "index.html", "en": SITE_DIR / "en" / "privacy-policy" / "index.html", "path_pt": "/privacy-policy/", "path_en": "/en/privacy-policy/"},
    {"id": "compliance", "pt": SITE_DIR / "modern-slavery-statement" / "index.html", "en": SITE_DIR / "en" / "modern-slavery-statement" / "index.html", "path_pt": "/modern-slavery-statement/", "path_en": "/en/modern-slavery-statement/"},
]

PT_ONLY_PRODUCT_PAGES = [
    {"id": "agents_swarm_landing", "pt": SITE_DIR / "agents-swarm" / "index.html", "path_pt": "/agents-swarm/"},
]

def _all_pt_entries():
    return list(PAGES) + list(PT_ONLY_PRODUCT_PAGES)

def test_gate_s1_structural_integrity():
    print("--- Gate S1: Integridade Estrutural ---")
    for item in PAGES:
        assert item["en"].exists(), f"ERRO: Pagina EN ausente: {item['en']}"
        assert item["pt"].exists(), f"ERRO: Pagina PT ausente: {item['pt']}"
        en_content = item["en"].read_text(encoding="utf-8")
        pt_content = item["pt"].read_text(encoding="utf-8")
        assert len(pt_content) > 500, f"ERRO: Pagina PT truncada: {item['pt']}"
        assert '<html lang="pt-BR">' in pt_content, f"ERRO: Atributo lang incorreto em {item['pt']}"
        assert 'href=\\"' not in pt_content and 'src=\\"' not in pt_content, f"ERRO: Atributos com aspas escapadas em {item['pt']}"
        assert 'href=\\"' not in en_content and 'src=\\"' not in en_content, f"ERRO: Atributos com aspas escapadas em {item['en']}"
    for item in PT_ONLY_PRODUCT_PAGES:
        assert item["pt"].exists(), f"ERRO: Pagina PT-only ausente: {item['pt']}"
        pt_content = item["pt"].read_text(encoding="utf-8")
        assert len(pt_content) > 500, f"ERRO: Pagina PT-only truncada: {item['pt']}"
        assert '<html lang="pt-BR">' in pt_content, f"ERRO: Atributo lang incorreto em {item['pt']}"
        assert 'href=\\"' not in pt_content and 'src=\\"' not in pt_content, f"ERRO: Atributos com aspas escapadas em {item['pt']}"
    print(f"PASS: Gate S1 Integridade Estrutural validada nas {len(PAGES) + len(PT_ONLY_PRODUCT_PAGES)} rotas PT")

def test_gate_s2_zero_parentheses():
    print("--- Gate S2: Politica Zero Parenteses ---")
    for item in _all_pt_entries():
        pt_file = item["pt"]
        content = pt_file.read_text(encoding="utf-8")
        body_no_script = re.sub(r'<script.*?</script>', '', content, flags=re.DOTALL | re.IGNORECASE)
        body_clean = re.sub(r'<style.*?</style>', '', body_no_script, flags=re.DOTALL | re.IGNORECASE)
        body_clean = re.sub(r'<svg.*?</svg>', '', body_clean, flags=re.DOTALL | re.IGNORECASE)
        body_clean = re.sub(r'style="[^"]*"', '', body_clean)
        
        text_nodes = re.findall(r'>([^<]+)<', body_clean)
        for t in text_nodes:
            stripped = t.strip()
            if not stripped:
                continue
            assert '(' not in stripped and ')' not in stripped, f"ERRO: Parentese encontrado em texto visivel de {pt_file}: {stripped}"
            
        titles = re.findall(r'<title>(.*?)</title>', body_clean)
        for title in titles:
            assert '(' not in title and ')' not in title, f"ERRO: Parentese encontrado em <title> de {pt_file}: {title}"
        descs = re.findall(r'<meta\s+name="description"\s+content="([^"]*)"', body_clean)
        for desc in descs:
            assert '(' not in desc and ')' not in desc, f"ERRO: Parentese encontrado em meta description de {pt_file}: {desc}"
    print("PASS: Gate S2 Invariante Zero Parenteses validado em todas as paginas PT")

def test_gate_s3_reciprocity():
    print("--- Gate S3: Reciprocidade de Hreflang e Canonicals ---")
    for item in PAGES:
        en_content = item["en"].read_text(encoding="utf-8")
        pt_content = item["pt"].read_text(encoding="utf-8")
        
        expected_can_en = f'https://hsnlabs.ai{item["path_en"]}'
        assert f'rel="canonical" href="{expected_can_en}"' in en_content or f'rel="canonical" href="{expected_can_en[:-1]}"' in en_content, f"Canonical EN invalido em {item['en']}"
        
        expected_can_pt = f'https://hsnlabs.ai{item["path_pt"]}'
        assert f'rel="canonical" href="{expected_can_pt}"' in pt_content or f'rel="canonical" href="{expected_can_pt[:-1]}"' in pt_content, f"Canonical PT invalido em {item['pt']}"
        
        assert f'hreflang="en" href="{expected_can_en}"' in pt_content, f"Hreflang en ausente em {item['pt']}"
        assert f'hreflang="pt-BR" href="{expected_can_pt}"' in pt_content, f"Hreflang pt-BR ausente em {item['pt']}"
        assert f'hreflang="x-default" href="{expected_can_pt}"' in pt_content, f"Hreflang x-default ausente em {item['pt']}"
    print(f"PASS: Gate S3 Reciprocidade Hreflang e Canonical validada nos {len(PAGES)} pares")

def test_gate_s4_language_isolation():
    print("--- Gate S4: Isolamento de Idioma ---")
    for item in PAGES:
        pt_content = item["pt"].read_text(encoding="utf-8")
        nav_match = re.search(r'<div class="nav-menu"[^>]*>(.*?)</div>', pt_content, re.DOTALL)
        if nav_match:
            nav_html = nav_match.group(1)
            if 'Portfólio' in nav_html:
                assert '/portfolio/' in nav_html and '/en/portfolio' not in nav_html, f"Link de Portfolio em {item['pt']} nao usa rota PT"
            if 'Advisory' in nav_html:
                assert '/advisory' in nav_html and '/en/advisory' not in nav_html, f"Link de Advisory em {item['pt']} nao usa rota PT"
            if 'Playbooks' in nav_html:
                assert '/playbooks' in nav_html and '/en/playbooks' not in nav_html, f"Link de Playbooks em {item['pt']} nao usa rota PT"
            if 'Blog' in nav_html:
                assert '/blog/pt/' in nav_html, f"Link de Blog em {item['pt']} nao usa rota PT"
        header_match = re.search(r'<header[^>]*>(.*?)</header>', pt_content, re.DOTALL)
        header_html = header_match.group(1) if header_match else pt_content
        assert f'href="{item["path_en"]}"' in header_html or f'href="{item["path_en"][:-1]}"' in header_html or 'href="/"' in header_html, f"Seletor EN ausente em {item['pt']}"
    print("PASS: Gate S4 Isolamento de Idioma validado")

def test_gate_s5_asset_resolution():
    print("--- Gate S5: Resolucao de Assets ---")
    for item in _all_pt_entries():
        pt_content = item["pt"].read_text(encoding="utf-8")
        assets = re.findall(r'(?:src|href)="/(assets/[^"\'\s>]+)"', pt_content)
        for asset_rel in assets:
            disk_path = SITE_DIR / asset_rel
            assert disk_path.exists(), f"ERRO: Asset inexistente referenciado em {item['pt']}: {disk_path}"
    print("PASS: Gate S5 Resolucao de Assets confirmada")

def test_gate_s6_forms_and_buttons():
    print("--- Gate S6: Localizacao de Formularios e Botoes PT ---")
    forbidden_en_strings = [
        'Select your role', 'Select annual revenue', 'Select primary system',
        '>Request Call<', '>Request Consultation<', '>Send Message<', '>Request Technical Scoping<',
        'placeholder="Your Name"', 'placeholder="Company Inc"'
    ]
    for item in _all_pt_entries():
        pt_content = item["pt"].read_text(encoding="utf-8")
        for bad in forbidden_en_strings:
            assert bad not in pt_content, f"ERRO: String em ingles remanescente em {item['pt']}: {bad}"
    print("PASS: Gate S6 Localizacao de Formularios e Botoes validada")

def test_gate_s7_metadata_localization():
    print("--- Gate S7: Localizacao e Sincronia de Metadados Open Graph e Twitter ---")
    forbidden_en_meta = [
        "AI Agents That Don't Fail",
        "Boutique building resilient",
        "We build private, secure Model Context Protocol",
        "Discover how leading enterprises build",
        "Privacy Policy for hsnlabs",
        "Modern Slavery Statement for hsnlabs",
    ]
    for item in PAGES:
        for lang_key, path_key in [("en", "path_en"), ("pt", "path_pt")]:
            file_path = item[lang_key]
            content = file_path.read_text(encoding="utf-8")
            desc = re.search(r'<meta\s+name="description"\s+content="([^"]*)"', content)
            og_desc = re.search(r'<meta\s+property="og:description"\s+content="([^"]*)"', content)
            tw_desc = re.search(r'<meta\s+name="twitter:description"\s+content="([^"]*)"', content)
            og_url = re.search(r'<meta\s+property="og:url"\s+content="([^"]*)"', content)
            tw_url = re.search(r'<meta\s+name="twitter:url"\s+content="([^"]*)"', content)
            og_img = re.search(r'<meta\s+property="og:image"\s+content="([^"]*)"', content)
            tw_img = re.search(r'<meta\s+name="twitter:image"\s+content="([^"]*)"', content)

            assert desc and og_desc and tw_desc, f"ERRO: Meta description/OG/Twitter ausente em {file_path}"
            assert og_desc.group(1) == tw_desc.group(1), (
                f"ERRO: Divergencia entre og:description e twitter:description em {file_path}:\n"
                f"  og:desc: {og_desc.group(1)}\n  tw:desc: {tw_desc.group(1)}"
            )
            og_text = og_desc.group(1)
            if og_text != desc.group(1):
                assert og_text.startswith("TL;DR: "), (
                    f"ERRO: og:description divergente de meta description sem prefixo 'TL;DR: ' em {file_path}:\n"
                    f"  desc: {desc.group(1)}\n  og:desc: {og_text}"
                )
                assert 60 <= len(og_text) <= 165, f"ERRO: og:description TL;DR fora de 60..165 chars ({len(og_text)}) em {file_path}"
                assert "—" not in og_text and "–" not in og_text, f"ERRO: travessao em og:description de {file_path}"
                if lang_key == "pt":
                    assert "(" not in og_text and ")" not in og_text, f"ERRO: parenteses em og:description PT de {file_path}"
            expected_url = f"https://hsnlabs.ai{item[path_key]}"
            assert og_url and og_url.group(1) == expected_url, f"ERRO: og:url incorreto em {file_path}: {og_url.group(1) if og_url else None} != {expected_url}"
            assert tw_url and tw_url.group(1) == expected_url, f"ERRO: twitter:url incorreto em {file_path}: {tw_url.group(1) if tw_url else None} != {expected_url}"
            assert og_img and tw_img and og_img.group(1) == tw_img.group(1), f"ERRO: og:image != twitter:image em {file_path}"

            expected_og_pt = {
                "leveson": "og-leveson-pt.png",
                "agents_swarm": "og-agents-swarm-pt.png",
                "agents_swarm_landing": "og-agents-swarm-pt.png",
                "agent_analyzer": "og-agent-analyzer-pt.png",
                "honeycomb_protocol": "og-honeycomb-protocol-pt.png",
                "stigmergy_mesh": "og-stigmergy-mesh-pt.png",
                "swarm_self_healing": "og-swarm-self-healing-pt.png",
                "careers": "og-vagas-pt.png",
                "careers_banco_talentos": "og-banco-talentos-pt.png",
                "careers_estagio": "og-estagio-ia-pt.png",
            }.get(item["id"])
            if not expected_og_pt and item["id"].startswith("weekly_"):
                expected_og_pt = f"{item['path_pt'].strip('/').split('/')[-1]}-pt.png"
            if not expected_og_pt:
                expected_og_pt = "og-image-pt.png"

            expected_og_en = {
                "leveson": "og-leveson.png",
                "agents_swarm": "og-agents-swarm.png",
                "agent_analyzer": "og-agent-analyzer.png",
                "honeycomb_protocol": "og-honeycomb-protocol.png",
                "stigmergy_mesh": "og-stigmergy-mesh.png",
                "swarm_self_healing": "og-swarm-self-healing.png",
                "careers": "og-careers-en.png",
                "careers_banco_talentos": "og-talent-pool-en.png",
                "careers_estagio": "og-intern-pool-en.png",
            }.get(item["id"])
            if not expected_og_en and item["id"].startswith("weekly_"):
                expected_og_en = f"{item['path_en'].strip('/').split('/')[-1]}-en.png"
            if not expected_og_en:
                expected_og_en = "og-image.png"

            og_img_rel = og_img.group(1).replace("https://hsnlabs.ai/", "")
            assert (SITE_DIR / og_img_rel).exists(), f"ERRO: Imagem OG ausente em disco: {SITE_DIR / og_img_rel}"

            if lang_key == "pt":
                assert og_img.group(1).endswith(expected_og_pt), f"ERRO: Pagina PT {file_path} nao aponta para {expected_og_pt} (atual: {og_img.group(1)})"
                for bad in forbidden_en_meta:
                    assert bad not in desc.group(1), f"ERRO: Meta description em ingles em {file_path}: {desc.group(1)}"
            else:
                assert og_img.group(1).endswith(expected_og_en), f"ERRO: Pagina EN {file_path} nao aponta para {expected_og_en} (atual: {og_img.group(1)})"
    for item in PT_ONLY_PRODUCT_PAGES:
        file_path = item["pt"]
        content = file_path.read_text(encoding="utf-8")
        desc = re.search(r'<meta\s+name="description"\s+content="([^"]*)"', content)
        og_desc = re.search(r'<meta\s+property="og:description"\s+content="([^"]*)"', content)
        tw_desc = re.search(r'<meta\s+name="twitter:description"\s+content="([^"]*)"', content)
        og_url = re.search(r'<meta\s+property="og:url"\s+content="([^"]*)"', content)
        tw_url = re.search(r'<meta\s+name="twitter:url"\s+content="([^"]*)"', content)
        og_img = re.search(r'<meta\s+property="og:image"\s+content="([^"]*)"', content)
        tw_img = re.search(r'<meta\s+name="twitter:image"\s+content="([^"]*)"', content)
        assert desc and og_desc and tw_desc, f"ERRO: Meta description/OG/Twitter ausente em {file_path}"
        assert og_desc.group(1) == tw_desc.group(1), f"ERRO: Divergencia og/twitter description em {file_path}"
        og_text = og_desc.group(1)
        if og_text != desc.group(1):
            assert og_text.startswith("TL;DR: ") and 60 <= len(og_text) <= 165, f"ERRO: TL;DR invalido em {file_path}"
            assert "(" not in og_text and ")" not in og_text, f"ERRO: parenteses em og:description de {file_path}"
        expected_url = f"https://hsnlabs.ai{item['path_pt']}"
        assert og_url and og_url.group(1) == expected_url and tw_url and tw_url.group(1) == expected_url, f"ERRO: og:url/twitter:url invalido em {file_path}"
        assert og_img and tw_img and og_img.group(1) == tw_img.group(1) and og_img.group(1).endswith("og-agents-swarm-pt.png"), f"ERRO: og:image invalida em {file_path}"
    print("PASS: Gate S7 Metadados Open Graph, Twitter e Meta Description 100% sincronizados e localizados")

def test_gate_s8_portuguese_accentuation():
    print("--- Gate S8: Acentuacao Grafica Obrigatoria em Portugues ---")
    unaccented_forbidden = [
        r'\badocao\b', r'\bestrategia\b', r'\boperacao\b', r'\boperacoes\b',
        r'\breducao\b', r'\bresponsavel\b', r'\banalisara\b', r'\brespondera\b',
        r'\bpolitica\b', r'\bdeclaracao\b', r'\blaboratorio\b', r'\bnavegacao\b',
        r'\bproducao\b', r'\bimplantacao\b',
        r'\bintegracao\b', r'\bvalidacao\b', r'\bgovernanca\b', r'\bperimetro\b',
        r'\bcriticos\b', r'\bautonomos\b', r'\bnegocio\b', r'\betica\b',
        r'\bsenior\b', r'\bqualificacao\b', r'\bcriterios\b',
        r'\bmetodo\b', r'\bprototipo\b', r'\bhomologacao\b', r'\breplicas\b',
        r'\bcodigo\b', r'\bconexoes\b', r'\bseguranca\b', r'\bextracao\b',
        r'\bmetricas\b', r'\btecnica\b', r'\btecnico\b', r'\bminima\b',
        r'\bmilhoes\b', r'\borcamento\b', r'\bcirurgicas\b', r'\binformacao\b',
        r'\binscricao\b', r'\bvoce\b', r'\bate\b', r'\bvisao\b', r'\batualizacao\b',
        r'\bsolicitacao\b', r'\brevisara\b', r'\balucinacao\b', r'\balucinacoes\b',
        r'\bexposicao\b', r'\bexecucao\b', r'\bfuncao\b', r'\bpermissao\b',
        r'\balcadas\b', r'\baprovacao\b', r'\bsupervisao\b', r'\bgenericos\b',
        r'\bacao\b', r'\bacoes\b', r'\bconstruimos\b', r'\bdeterministicos\b',
        r'\bdeterministicas\b', r'\bmaquinas\b', r'\bavaliacao\b', r'\bcontinuas\b',
        r'\bmultiplos\b', r'\bhibridos\b', r'\bproprietarias\b', r'\bnivel\b'
    ]
    pattern = re.compile('|'.join(unaccented_forbidden), re.IGNORECASE)
    
    for item in _all_pt_entries():
        pt_content = item["pt"].read_text(encoding="utf-8")
        clean = re.sub(r'<script.*?</script>', '', pt_content, flags=re.DOTALL | re.IGNORECASE)
        clean = re.sub(r'<style.*?</style>', '', clean, flags=re.DOTALL | re.IGNORECASE)
        clean = re.sub(r'<svg.*?</svg>', '', clean, flags=re.DOTALL | re.IGNORECASE)
        
        text_nodes = re.findall(r'>([^<]+)<', clean)
        titles = re.findall(r'<title>(.*?)</title>', clean)
        meta_descs = re.findall(r'<meta\s+name="description"\s+content="([^"]*)"', clean)
        og_titles = re.findall(r'property="og:title"\s+content="([^"]*)"', clean)
        og_descs = re.findall(r'property="og:description"\s+content="([^"]*)"', clean)
        
        all_strings = text_nodes + titles + meta_descs + og_titles + og_descs
        for s in all_strings:
            s_clean = s.strip()
            if not s_clean or 'clamp(' in s_clean:
                continue
            m = pattern.search(s_clean)
            assert not m, f"ERRO: Palavra sem acentuacao encontrada em {item['pt']}: '{m.group(0)}' no trecho '{s_clean}'"
    print(f"PASS: Gate S8 Acentuacao Grafica Obrigatoria validada em todas as {len(_all_pt_entries())} rotas PT")

def test_gate_s9_footer_consistency():
    print("--- Gate S9: Paridade Estrita de Rodape (Footer Invariant) ---")
    footer_en_file = SITE_DIR / "components" / "footer_en.html"
    footer_pt_file = SITE_DIR / "components" / "footer_pt.html"
    assert footer_en_file.exists(), f"ERRO: Componente de rodape EN ausente: {footer_en_file}"
    assert footer_pt_file.exists(), f"ERRO: Componente de rodape PT ausente: {footer_pt_file}"
    
    canonical_en = re.sub(r'\s+', ' ', footer_en_file.read_text(encoding="utf-8").strip())
    canonical_pt = re.sub(r'\s+', ' ', footer_pt_file.read_text(encoding="utf-8").strip())
    
    en_pages = [
        SITE_DIR / "en" / "index.html",
        SITE_DIR / "en" / "bootcamp" / "index.html",
        SITE_DIR / "en" / "assessment" / "index.html",
        SITE_DIR / "en" / "advisory" / "index.html",
        SITE_DIR / "en" / "portfolio" / "index.html",
        SITE_DIR / "en" / "leveson" / "index.html",
        SITE_DIR / "en" / "products" / "agents-swarm" / "index.html",
        SITE_DIR / "en" / "products" / "agent-analyzer" / "index.html",
        SITE_DIR / "en" / "products" / "honeycomb-protocol" / "index.html",
        SITE_DIR / "en" / "products" / "stigmergy-mesh" / "index.html",
        SITE_DIR / "en" / "products" / "swarm-self-healing" / "index.html",
        SITE_DIR / "en" / "mcp" / "index.html",
        SITE_DIR / "en" / "langchain" / "index.html",
        SITE_DIR / "en" / "snowflake" / "index.html",
        SITE_DIR / "en" / "databricks" / "index.html",
        SITE_DIR / "en" / "braintrust" / "index.html",
        SITE_DIR / "en" / "canvas" / "index.html",
        SITE_DIR / "en" / "careers" / "index.html",
        SITE_DIR / "en" / "careers" / "ai-engineering-intern" / "index.html",
        SITE_DIR / "en" / "careers" / "talent-pool" / "index.html",
        SITE_DIR / "en" / "careers" / "lyncas-ai-builder-junior-remoto" / "index.html",
        SITE_DIR / "en" / "careers" / "highlightta-engenheiro-software-ai-native-brasil" / "index.html",
        SITE_DIR / "en" / "careers" / "360dialog-especialista-automacao-ia-claude-brasil" / "index.html",
        SITE_DIR / "en" / "careers" / "hand-talk-senior-ai-application-engineer-remoto" / "index.html",
        SITE_DIR / "en" / "careers" / "incentivar-tech-lead-ia-agentes-mcp-remoto" / "index.html",
        SITE_DIR / "en" / "careers" / "mimica-senior-lead-ai-engineer-latam-remoto" / "index.html",
        SITE_DIR / "en" / "careers" / "jotpsych-product-engineer-coding-agents-latam" / "index.html",
        SITE_DIR / "en" / "careers" / "vida-hermosa-ai-software-engineer-latam-remoto" / "index.html",
        SITE_DIR / "en" / "careers" / "deloitte-agentic-ai-junior-recife" / "index.html",
        SITE_DIR / "en" / "careers" / "binario-analista-ia-agentes-mcp-sp" / "index.html",
        SITE_DIR / "en" / "careers" / "nubank-staff-engineer-ai-agents" / "index.html",
        SITE_DIR / "en" / "careers" / "dreamshift-software-engineer-ai-agents-runtime" / "index.html",
        SITE_DIR / "en" / "careers" / "loadsmart-senior-full-stack-mcp-agentes" / "index.html",
        SITE_DIR / "en" / "careers" / "clera-founding-harness-engineer" / "index.html",
        SITE_DIR / "en" / "careers" / "felix-pago-senior-ai-engineer-agentic-systems" / "index.html",
        SITE_DIR / "en" / "careers" / "trust-wallet-senior-ai-engineer-agent-workflows" / "index.html",
        SITE_DIR / "en" / "privacy-policy" / "index.html",
        SITE_DIR / "en" / "modern-slavery-statement" / "index.html",
        SITE_DIR / "404.html",
    ]
    
    pt_pages = [
        SITE_DIR / "index.html",
        SITE_DIR / "bootcamp" / "index.html",
        SITE_DIR / "assessment" / "index.html",
        SITE_DIR / "advisory" / "index.html",
        SITE_DIR / "portfolio" / "index.html",
        SITE_DIR / "leveson" / "index.html",
        SITE_DIR / "produtos" / "agents-swarm" / "index.html",
        SITE_DIR / "produtos" / "agent-analyzer" / "index.html",
        SITE_DIR / "produtos" / "honeycomb-protocol" / "index.html",
        SITE_DIR / "produtos" / "stigmergy-mesh" / "index.html",
        SITE_DIR / "produtos" / "swarm-self-healing" / "index.html",
        SITE_DIR / "mcp" / "index.html",
        SITE_DIR / "langchain" / "index.html",
        SITE_DIR / "snowflake" / "index.html",
        SITE_DIR / "databricks" / "index.html",
        SITE_DIR / "braintrust" / "index.html",
        SITE_DIR / "canvas" / "index.html",
        SITE_DIR / "vagas" / "index.html",
        SITE_DIR / "vagas" / "estagio-engenharia-ia" / "index.html",
        SITE_DIR / "vagas" / "banco-de-talentos" / "index.html",
        SITE_DIR / "vagas" / "lyncas-ai-builder-junior-remoto" / "index.html",
        SITE_DIR / "vagas" / "highlightta-engenheiro-software-ai-native-brasil" / "index.html",
        SITE_DIR / "vagas" / "360dialog-especialista-automacao-ia-claude-brasil" / "index.html",
        SITE_DIR / "vagas" / "hand-talk-senior-ai-application-engineer-remoto" / "index.html",
        SITE_DIR / "vagas" / "incentivar-tech-lead-ia-agentes-mcp-remoto" / "index.html",
        SITE_DIR / "vagas" / "mimica-senior-lead-ai-engineer-latam-remoto" / "index.html",
        SITE_DIR / "vagas" / "jotpsych-product-engineer-coding-agents-latam" / "index.html",
        SITE_DIR / "vagas" / "vida-hermosa-ai-software-engineer-latam-remoto" / "index.html",
        SITE_DIR / "vagas" / "deloitte-agentic-ai-junior-recife" / "index.html",
        SITE_DIR / "vagas" / "binario-analista-ia-agentes-mcp-sp" / "index.html",
        SITE_DIR / "vagas" / "nubank-staff-engineer-ai-agents" / "index.html",
        SITE_DIR / "vagas" / "dreamshift-software-engineer-ai-agents-runtime" / "index.html",
        SITE_DIR / "vagas" / "loadsmart-senior-full-stack-mcp-agentes" / "index.html",
        SITE_DIR / "vagas" / "clera-founding-harness-engineer" / "index.html",
        SITE_DIR / "vagas" / "felix-pago-senior-ai-engineer-agentic-systems" / "index.html",
        SITE_DIR / "vagas" / "trust-wallet-senior-ai-engineer-agent-workflows" / "index.html",
        SITE_DIR / "privacy-policy" / "index.html",
        SITE_DIR / "modern-slavery-statement" / "index.html",
    ]
    
    for page in en_pages:
        assert page.exists(), f"ERRO: Pagina EN inexistente: {page}"
        content = page.read_text(encoding="utf-8")
        m = re.search(r'<footer class="site-footer">.*?</footer>', content, re.DOTALL)
        assert m, f"ERRO: Tag de rodape ausente em {page}"
        page_footer = re.sub(r'\s+', ' ', m.group(0).strip())
        assert page_footer == canonical_en, f"ERRO: Inconsistencia de rodape EN em {page.name}"
        assert "AI Agents Hub" in m.group(0), f"ERRO: Newsletter ausente em {page}"
        assert "1,700+" in m.group(0) and "subscribers" in m.group(0), f"ERRO: Contagem de inscritos ausente em {page}"
        assert len(re.findall(r'footer-social-icon', m.group(0))) == 8, f"ERRO: Icones sociais incompletos em {page}"
        
    for page in pt_pages:
        assert page.exists(), f"ERRO: Pagina PT inexistente: {page}"
        content = page.read_text(encoding="utf-8")
        m = re.search(r'<footer class="site-footer">.*?</footer>', content, re.DOTALL)
        assert m, f"ERRO: Tag de rodape ausente em {page}"
        page_footer = re.sub(r'\s+', ' ', m.group(0).strip())
        assert page_footer == canonical_pt, f"ERRO: Inconsistencia de rodape PT em {page.name}"
        assert "AI Agents Hub" in m.group(0), f"ERRO: Newsletter ausente em {page}"
        assert "1.700+" in m.group(0) and "assinantes" in m.group(0), f"ERRO: Contagem de inscritos ausente em {page}"
        assert len(re.findall(r'footer-social-icon', m.group(0))) == 8, f"ERRO: Icones sociais incompletos em {page}"
        assert "Escritório" in m.group(0) and "Navegação" in m.group(0), f"ERRO: Titulos Escritorio/Navegacao sem acentuacao em {page}"
        assert "Parceiros" in m.group(0) and "Siga em Contato" in m.group(0), f"ERRO: Colunas Parceiros/Siga em Contato ausentes em {page}"
        assert "Laboratório" in m.group(0), f"ERRO: Laboratorio sem acentuacao em {page}"
        assert "Política de Privacidade" in m.group(0), f"ERRO: Politica sem acentuacao em {page}"
        assert "Declaração de Conformidade" in m.group(0), f"ERRO: Declaracao sem acentuacao em {page}"
        
    print(f"PASS: Gate S9 Paridade Estrita de Rodape validada nas {len(en_pages)} rotas EN e {len(pt_pages)} rotas PT")

def test_gate_s10_language_leak_detection():
    print("--- Gate S10: Detector de Vazamento de Idioma (Language Leak) ---")
    en_leaks_forbidden = [
        "Agentic AI Adoption",
        "Agentic AI Adoption & Governance",
        "Agentic AI Adoption &amp; Governance",
        "Operational transition to enterprise agents without disrupting legacy systems",
        "Why Agents Fail",
        "Why Do Agents Fail?",
        "Almost every agent looks reliable in an isolated demo",
        "Regulated Enterprise Verticals",
        "Talk to our architecture team to see if your systems are ready",
    ]
    for item in PAGES:
        pt_content = item["pt"].read_text(encoding="utf-8")
        for leak in en_leaks_forbidden:
            assert leak not in pt_content, f"ERRO: Vazamento de ingles detectado em {item['pt']}: '{leak}'"
    print("PASS: Gate S10 Nenhum vazamento de idioma detectado em rotas PT")

def test_gate_s11_section_parity():
    print("--- Gate S11: Paridade Estrutural de Secoes (Section Parity) ---")
    pt_content = (SITE_DIR / "index.html").read_text(encoding="utf-8")
    en_content = (SITE_DIR / "en" / "index.html").read_text(encoding="utf-8")
    
    en_sections = re.findall(r'<section[^>]*\sid="([^"]+)"', en_content)
    pt_sections = re.findall(r'<section[^>]*\sid="([^"]+)"', pt_content)
    
    assert en_sections == pt_sections, f"ERRO: Descompasso de secoes entre EN e PT!\nEN: {en_sections}\nPT: {pt_sections}"
    print(f"PASS: Gate S11 Paridade de secoes validada com sucesso: {en_sections}")

def test_gate_s12_origami_hero_notes():
    print("--- Gate S12: Invariante de Notas Origami Minimalistas na Hero ---")
    pt_content = (SITE_DIR / "index.html").read_text(encoding="utf-8")
    en_content = (SITE_DIR / "en" / "index.html").read_text(encoding="utf-8")

    for label, content, exp_left, exp_right in [
        ("PT", pt_content, "Agentes de backoffice, dados e automação sob trilhos.", "Agentes de frontoffice em voz e texto em conformidade."),
        ("EN", en_content, "Back-office agents for data and guarded automation.", "Compliant front-office voice and text agents."),
    ]:
        assert "hero-stage-flank" in content, f"ERRO [{label}]: hero-stage-flank ausente"
        assert "hero-headline-stage" in content, f"ERRO [{label}]: hero-headline-stage ausente"
        assert "hero-origami-pair" in content, f"ERRO [{label}]: hero-origami-pair ausente"
        assert "curved-arrow-left" in content and "curved-arrow-right" in content, f"ERRO [{label}]: setas curvas ausentes"
        assert "flank-note-left" in content and "flank-note-right" in content, f"ERRO [{label}]: notas laterais ausentes"
        assert "mobile-arrows-bar" in content, f"ERRO [{label}]: setas mobile ausentes"
        assert "note-pin-line" not in content, f"ERRO [{label}]: traco azul proibido presente"
        assert "note-eyebrow" not in content, f"ERRO [{label}]: terceira variacao de fonte proibida presente"
        assert content.count('<div class="note-heading">Headless Agents</div>') == 1, f"ERRO [{label}]: esperado 1 titulo Headless Agents unificado no DOM"
        assert content.count('<div class="note-heading">Surface Agents</div>') == 1, f"ERRO [{label}]: esperado 1 titulo Surface Agents unificado no DOM"
        assert exp_left in content, f"ERRO [{label}]: descricao esquerda incorreta"
        assert exp_right in content, f"ERRO [{label}]: descricao direita incorreta"
        assert ".note-heading" in content and "var(--cyan-text)" in content, f"ERRO [{label}]: .note-heading nao esta em var(--cyan-text)"
        assert "#14181F" in content and "#F3F4F1" in content, f"ERRO [{label}]: Tokens Paper Wireframe ausentes"
        assert 'stroke-dasharray="5 4"' in content, f"ERRO [{label}]: Padrao Exemplo 01 (dasharray 5 4) ausente"
        assert "bp-bridge-12" in content and "bp-bento-12" in content and "bp-bento-34" in content and "bp-arrow-cta" in content, f"ERRO [{label}]: Setas de ponte/CTA ausentes"
        assert content.count('class="bp-arrow-header"') == 2, f"ERRO [{label}]: esperado 2 bp-arrow-header (header + founder callout)"
        assert content.count('class="bp-arrow-cta"') == 1, f"ERRO [{label}]: esperado 1 bp-arrow-cta (contact submit)"
        assert 'stroke="#526071"' not in content, f"ERRO [{label}]: Seta cinza remanescente encontrada (todas devem ser #0284c7)"
    print("PASS: Gate S12 Notas Origami e Setas Exemplo 01 validadas em PT e EN")

def test_gate_s13_pii_sanitization():
    print("--- Gate S13: Sanitizacao de Dados Publicos Agents Swarm ---")
    targets = [
        SITE_DIR / "agents-swarm" / "index.html",
        SITE_DIR / "assets" / "data" / "agents-swarm-directory.json",
    ]
    for fp in targets:
        assert fp.exists(), f"ERRO: Arquivo obrigatorio ausente: {fp}"
        raw = fp.read_text(encoding="utf-8")
        for bad_key in ["whatsapp_e164", "phone_e164", "validation_metadata_json", "discovery_vector", "wa.me/"]:
            assert bad_key not in raw, f"ERRO: Chave ou vetor sensivel vazado em {fp}: {bad_key}"
        assert not re.search(r'"55\d{8,}"', raw), f"ERRO: Numero E.164 brasileiro encontrado em {fp}"
    print("PASS: Gate S13 Sanitizacao de Dados Publicos validada")

def test_gate_s14_paper_wireframe_invariant():
    print("--- Gate S14: Contrato Visual Paper Wireframe UI (Zero 0px/Shadow/Cormorant Drift) ---")
    target_files = [
        SITE_DIR / "index.html",
        SITE_DIR / "architecture.html",
        SITE_DIR / "en" / "index.html",
        SITE_DIR / "portfolio" / "index.html",
        SITE_DIR / "en" / "portfolio" / "index.html",
        SITE_DIR / "leveson" / "index.html",
        SITE_DIR / "en" / "leveson" / "index.html",
        SITE_DIR / "bootcamp" / "index.html",
        SITE_DIR / "advisory" / "index.html",
        SITE_DIR / "canvas" / "index.html",
        SITE_DIR / "vagas" / "index.html",
        SITE_DIR / "vagas" / "estagio-engenharia-ia" / "index.html",
        SITE_DIR / "vagas" / "banco-de-talentos" / "index.html",
        SITE_DIR / "vagas" / "lyncas-ai-builder-junior-remoto" / "index.html",
        SITE_DIR / "vagas" / "highlightta-engenheiro-software-ai-native-brasil" / "index.html",
        SITE_DIR / "vagas" / "360dialog-especialista-automacao-ia-claude-brasil" / "index.html",
        SITE_DIR / "vagas" / "hand-talk-senior-ai-application-engineer-remoto" / "index.html",
        SITE_DIR / "vagas" / "incentivar-tech-lead-ia-agentes-mcp-remoto" / "index.html",
        SITE_DIR / "vagas" / "mimica-senior-lead-ai-engineer-latam-remoto" / "index.html",
        SITE_DIR / "vagas" / "jotpsych-product-engineer-coding-agents-latam" / "index.html",
        SITE_DIR / "vagas" / "vida-hermosa-ai-software-engineer-latam-remoto" / "index.html",
        SITE_DIR / "vagas" / "deloitte-agentic-ai-junior-recife" / "index.html",
        SITE_DIR / "vagas" / "binario-analista-ia-agentes-mcp-sp" / "index.html",
        SITE_DIR / "vagas" / "nubank-staff-engineer-ai-agents" / "index.html",
        SITE_DIR / "vagas" / "dreamshift-software-engineer-ai-agents-runtime" / "index.html",
        SITE_DIR / "vagas" / "loadsmart-senior-full-stack-mcp-agentes" / "index.html",
        SITE_DIR / "vagas" / "clera-founding-harness-engineer" / "index.html",
        SITE_DIR / "vagas" / "felix-pago-senior-ai-engineer-agentic-systems" / "index.html",
        SITE_DIR / "vagas" / "trust-wallet-senior-ai-engineer-agent-workflows" / "index.html",
        SITE_DIR / "agents-swarm" / "index.html",
        SITE_DIR / "produtos" / "agents-swarm" / "index.html",
        SITE_DIR / "produtos" / "agent-analyzer" / "index.html",
        SITE_DIR / "produtos" / "honeycomb-protocol" / "index.html",
        SITE_DIR / "produtos" / "stigmergy-mesh" / "index.html",
        SITE_DIR / "produtos" / "swarm-self-healing" / "index.html",
        SITE_DIR / "en" / "products" / "agents-swarm" / "index.html",
        SITE_DIR / "en" / "products" / "agent-analyzer" / "index.html",
    ]
    for fp in target_files:
        raw = fp.read_text(encoding="utf-8")
        assert "Cormorant+Garamond" not in raw, f"ERRO: Fonte legada Cormorant+Garamond encontrada em {fp}"
        assert "paper_crumpled_clean.jpg" not in raw, f"ERRO: Textura legada paper_crumpled_clean encontrada em {fp}"
        assert "Plus Jakarta Sans" in raw, f"ERRO: Tipografia Plus Jakarta Sans ausente em {fp}"
        assert "#14181F" in raw and "#F3F4F1" in raw, f"ERRO: Tokens Paper Wireframe UI ausentes em {fp}"
        assert not re.search(r'backdrop-filter:\s*blur\(', raw), f"ERRO: backdrop-filter blur proibido encontrado em {fp}"
        assert not re.search(r'box-shadow:\s*(?!none\b)[^;\n}]+', raw), f"ERRO: box-shadow diferente de none encontrado em {fp}"
        for m in re.finditer(r'<[^>]+style="([^"]*)"[^>]*>', raw):
            st = m.group(1)
            tag_snippet = m.group(0)
            if "box-shadow:" in st:
                raise AssertionError(f"ERRO: inline box-shadow proibido encontrado em {fp}: {tag_snippet[:120]}")
            if re.search(r'border-radius:\s*0(?:\s*;|\s*"|$)', st):
                if "symbol-square-clean" not in tag_snippet and "brand-symbol-box" not in tag_snippet:
                    raise AssertionError(f"ERRO: inline border-radius: 0 fora da marca em {fp}: {tag_snippet[:120]}")
    for pf in [SITE_DIR / "portfolio" / "index.html", SITE_DIR / "en" / "portfolio" / "index.html"]:
        praw = pf.read_text(encoding="utf-8")
        assert ".product-catalog-card" in praw and "border-radius: 10px !important" in praw, f"ERRO: Cartoes de portfolio sem 10px em {pf}"
    print("PASS: Gate S14 Contrato Paper Wireframe UI validado sem regressoes")

if __name__ == "__main__":
    print("=== INICIANDO EXECUCAO DA SUITE SITE I18N ===")
    test_gate_s1_structural_integrity()
    test_gate_s2_zero_parentheses()
    test_gate_s3_reciprocity()
    test_gate_s4_language_isolation()
    test_gate_s5_asset_resolution()
    test_gate_s6_forms_and_buttons()
    test_gate_s7_metadata_localization()
    test_gate_s8_portuguese_accentuation()
    test_gate_s9_footer_consistency()
    test_gate_s10_language_leak_detection()
    test_gate_s11_section_parity()
    test_gate_s12_origami_hero_notes()
    test_gate_s13_pii_sanitization()
    test_gate_s14_paper_wireframe_invariant()
    print("=== TODAS AS 14 ASSERCOES DO SITE PASSARAM COM SUCESSO ===")
