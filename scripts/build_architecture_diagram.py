#!/usr/bin/env python3
"""
Build canonical Paper Wireframe UI Agentic Architecture SVG & /architecture.html.
Single source of truth for:
  - assets/diagrams/hsn_labs_agentic_architecture.svg (viewBox 0 0 2160 1280)
  - architecture.html (fullscreen interactive viewer with pan, zoom, touch, FIT)
"""
from __future__ import annotations
from pathlib import Path
import re

SITE_DIR = Path(__file__).resolve().parent.parent
STACK_DIR = SITE_DIR / "assets" / "stack"
CLEAN_DIR = STACK_DIR / "clean"
OUT_SVG = SITE_DIR / "assets" / "diagrams" / "hsn_labs_agentic_architecture.svg"
OUT_HTML = SITE_DIR / "architecture.html"

W, H = 2160, 1280

# Colors (Paper Wireframe UI tokens)
C_INK = "#14181F"
C_DEEP = "#07090E"
C_BODY = "#475569"
C_MUTED = "#526071"
C_HAIR = "#CBD5E1"
C_WHITE = "#FFFFFF"
C_PANEL = "#F8F9F6"
C_CANVAS = "#F3F4F1"
C_CYAN = "#52B4FD"
C_CYAN_TEXT = "#0284C7"
C_HOVER = "#F4FAFF"

FONT_DISPLAY = "'Plus Jakarta Sans', 'Inter', -apple-system, BlinkMacSystemFont, sans-serif"
FONT_SANS = "'Inter', -apple-system, BlinkMacSystemFont, sans-serif"
FONT_MONO = "'JetBrains Mono', ui-monospace, SFMono-Regular, Menlo, monospace"


def load_icon(rel_path: str, prefix: str = "") -> tuple[str, str]:
    """Return (viewBox, inner_svg_markup) cleaned of outer <svg> and <title>."""
    p = SITE_DIR / rel_path
    raw = p.read_text(encoding="utf-8").strip()
    vb_m = re.search(r'viewBox="([^"]+)"', raw)
    vb = vb_m.group(1) if vb_m else "0 0 24 24"
    inner = re.sub(r'^<svg[^>]*>', '', raw, count=1, flags=re.DOTALL)
    inner = re.sub(r'</svg>\s*$', '', inner, flags=re.DOTALL)
    inner = re.sub(r'<title>.*?</title>', '', inner, flags=re.DOTALL)
    if prefix:
        ids = re.findall(r'\bid="([^"]+)"', inner)
        for oid in ids:
            nid = f"{prefix}-{oid}"
            inner = inner.replace(f'id="{oid}"', f'id="{nid}"')
            inner = inner.replace(f'url(#{oid})', f'url(#{nid})')
            inner = inner.replace(f'href="#{oid}"', f'href="#{nid}"')
    return vb, inner.strip()


def embed_icon(rel_path: str, x: float, y: float, size: float, prefix: str = "", w_override: float | None = None, h_override: float | None = None) -> str:
    vb, inner = load_icon(rel_path, prefix=prefix)
    w = w_override if w_override is not None else size
    h = h_override if h_override is not None else size
    return f'<svg x="{x}" y="{y}" width="{w}" height="{h}" viewBox="{vb}" overflow="visible">\n{inner}\n</svg>'


def phase_banner(x: float, y: float, w: float, roman: str, title: str) -> str:
    return f"""<g transform="translate({x}, {y})">
  <rect x="0" y="0" width="{w}" height="68" rx="10" fill="{C_WHITE}" stroke="{C_INK}" stroke-width="1.5"/>
  <rect x="14" y="12" width="44" height="44" rx="8" fill="{C_CYAN}" stroke="{C_INK}" stroke-width="1.5"/>
  <text x="36" y="40.5" font-family="{FONT_MONO}" font-size="18" font-weight="700" fill="{C_DEEP}" text-anchor="middle">{roman}</text>
  <text x="74" y="43.5" font-family="{FONT_DISPLAY}" font-size="25" font-weight="700" fill="{C_INK}" letter-spacing="-0.02em">{title}</text>
</g>"""


def module_header(num: str, title: str) -> str:
    return f"""<g>
  <rect x="0" y="0" width="28" height="28" rx="8" fill="{C_CYAN}" stroke="{C_INK}" stroke-width="1.25"/>
  <text x="14" y="19" font-family="{FONT_MONO}" font-size="13" font-weight="600" fill="{C_DEEP}" text-anchor="middle">{num}</text>
  <text x="40" y="20" font-family="{FONT_DISPLAY}" font-size="16.5" font-weight="700" fill="{C_INK}" letter-spacing="-0.015em">{title}</text>
</g>"""


def icon_box_card(x: float, y: float, w: float, h: float, icon_markup: str, title: str, subtitle: str, href: str | None = None, icon_box: bool = True) -> str:
    iy = (h - 46) / 2
    box = f'<rect x="16" y="{iy:.1f}" width="46" height="46" rx="6" fill="{C_PANEL}" stroke="{C_HAIR}" stroke-width="1"/>' if icon_box else ""
    tx = 76
    ty1 = h / 2 - 6
    ty2 = h / 2 + 16
    card_inner = f"""<rect class="arch-card-bg" x="0" y="0" width="{w}" height="{h}" rx="8" fill="{C_WHITE}" stroke="{C_INK}" stroke-width="1.25"/>
  {box}
  {icon_markup}
  <text x="{tx}" y="{ty1:.1f}" font-family="{FONT_DISPLAY}" font-size="15.5" font-weight="700" fill="{C_INK}" letter-spacing="-0.01em">{title}</text>
  <text x="{tx}" y="{ty2:.1f}" font-family="{FONT_SANS}" font-size="12.5" font-weight="400" fill="{C_BODY}">{subtitle}</text>"""
    if href:
        badge = f'<g transform="translate({w - 30}, 12)"><rect width="18" height="18" rx="4" fill="{C_PANEL}" stroke="{C_HAIR}" stroke-width="1"/><path d="M6 12L12 6M12 6H7.5M12 6V10.5" fill="none" stroke="{C_CYAN_TEXT}" stroke-width="1.4" stroke-linecap="round" stroke-linejoin="round"/></g>'
        return f'<g transform="translate({x}, {y})"><a class="arch-node-link" href="{href}" target="_top" data-arch-href="{href}">{card_inner}{badge}</a></g>'
    return f'<g transform="translate({x}, {y})">{card_inner}</g>'


def arrow_path(d: str, bidirectional: bool = False, start_dot: tuple[float, float] | None = None) -> str:
    ms = ' marker-start="url(#arr-sky)"' if bidirectional else ""
    dot = f'<circle cx="{start_dot[0]}" cy="{start_dot[1]}" r="3" fill="{C_WHITE}" stroke="{C_CYAN_TEXT}" stroke-width="1.5"/>' if start_dot else ""
    return f'{dot}<path d="{d}" fill="none" stroke="{C_CYAN_TEXT}" stroke-width="1.75" stroke-dasharray="5 4" stroke-linecap="round" stroke-linejoin="round"{ms} marker-end="url(#arr-sky)"/>'


def build_svg() -> str:
    webhook_icon = f"""<svg x="25" y="42" width="28" height="28" viewBox="0 0 24 24" fill="none" stroke="{C_INK}" stroke-width="1.85" stroke-linecap="round" stroke-linejoin="round">
  <path d="M18 16.98h-5.99c-1.1 0-1.95.94-2.48 1.9A4 4 0 0 1 2 17c.01-.7.2-1.4.57-2"/>
  <path d="m6 17 3.13-5.78c.53-.97.1-2.18-.5-3.1a4 4 0 1 1 6.89-4.06"/>
  <path d="m12 6 3.13 5.73C15.66 12.7 16.9 13 18 13a4 4 0 0 1 0 8"/>
  <circle cx="12" cy="13" r="1.6" fill="{C_CYAN_TEXT}" stroke="none"/>
</svg>"""

    gauge_icon = f"""<svg x="25" y="33" width="28" height="28" viewBox="0 0 24 24" fill="none" stroke="{C_INK}" stroke-width="1.85" stroke-linecap="round" stroke-linejoin="round">
  <path d="M3.34 19a10 10 0 1 1 17.32 0"/>
  <path d="m12 14 4.2-4.2" stroke="{C_CYAN_TEXT}" stroke-width="2.1"/>
  <circle cx="12" cy="14" r="1.5" fill="{C_INK}" stroke="none"/>
</svg>"""

    approval_badge = f"""<svg x="184" y="12" width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="{C_CYAN_TEXT}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
  <path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/>
  <path d="m9 12 2 2 4-4"/>
</svg>"""

    lock_badge = f"""<svg x="186" y="12" width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="{C_INK}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
  <rect x="4" y="11" width="16" height="10" rx="2"/>
  <path d="M8 11V7a4 4 0 0 1 8 0v4"/>
</svg>"""

    parts = []
    parts.append(f"""<svg class="blueprint-svg" id="hsnArchitectureSvg" xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" style="background:transparent; font-family:{FONT_SANS};">
  <defs>
    <style>
      .arch-node-link {{ cursor: pointer; }}
      .arch-node-link .arch-card-bg {{ transition: fill 0.14s ease; }}
      .arch-node-link:hover .arch-card-bg {{ fill: {C_HOVER}; }}
      .arch-logo-link {{ cursor: pointer; }}
      .arch-logo-link rect {{ transition: fill 0.14s ease, stroke 0.14s ease; }}
      .arch-logo-link:hover rect {{ fill: {C_HOVER}; stroke: {C_INK}; }}
    </style>
    <marker id="arr-sky" viewBox="0 0 12 12" refX="8.5" refY="6" markerWidth="6.5" markerHeight="6.5" orient="auto-start-reverse">
      <path d="M 1.5 2 L 9 6 L 1.5 10" fill="none" stroke="{C_CYAN_TEXT}" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"/>
    </marker>
  </defs>""")

    # PHASE BANNERS (I, II, III)
    parts.append(phase_banner(40, 28, 500, "I", "Agent-Ready Data"))
    parts.append(phase_banner(600, 28, 960, "II", "Governed Agent Runtime"))
    parts.append(phase_banner(1620, 28, 500, "III", "Autonomous Operations"))

    # COLUMN I: [1] Context Engineering & [2] Agent-Ready Data
    parts.append(f"""
<!-- [1] Context Engineering -->
<g transform="translate(40, 124)">
  {module_header("1", "Context Engineering")}
  <rect x="0" y="36" width="500" height="404" rx="10" fill="{C_PANEL}" stroke="{C_INK}" stroke-width="1.25"/>
  {icon_box_card(16, 52, 468, 112, embed_icon("assets/stack/clean/langchain.svg", 25, 42, 28, prefix="c1a"), "Contextual Data", "Document Loaders, Semantic Chunking, Embeddings", href="/langchain/")}
  {icon_box_card(16, 180, 468, 112, embed_icon("assets/stack/pydantic.svg", 25, 42, 28, prefix="c1b"), "Contextual Logic", "Pydantic Validators, Business Rules, Schema Parsers")}
  {icon_box_card(16, 308, 468, 112, webhook_icon, "Systems of Action", "ERP Webhooks, Transactional APIs, Connectors")}
</g>""")

    # Connector [1] -> [2]
    parts.append(arrow_path("M 290 564 L 290 598", start_dot=(290, 564)))

    parts.append(f"""
<!-- [2] Agent-Ready Data -->
<g transform="translate(40, 604)">
  {module_header("2", "Agent-Ready Data")}
  <rect x="0" y="36" width="500" height="612" rx="10" fill="{C_PANEL}" stroke="{C_INK}" stroke-width="1.25"/>

  <!-- Card 2.1: Lakehouse & Vector Stores -->
  <g transform="translate(16, 52)">
    <rect x="0" y="0" width="468" height="282" rx="8" fill="{C_WHITE}" stroke="{C_INK}" stroke-width="1.25"/>
    <text x="24" y="42" font-family="{FONT_DISPLAY}" font-size="18" font-weight="700" fill="{C_INK}">Lakehouse &amp; Vector Stores</text>
    <text x="24" y="68" font-family="{FONT_SANS}" font-size="13" font-weight="400" fill="{C_BODY}">Databricks Unity Catalog, Snowflake Cortex, pgvector</text>
    <line x1="24" y1="88" x2="444" y2="88" stroke="{C_HAIR}" stroke-width="1"/>
    <g transform="translate(24, 110)">
      <a class="arch-logo-link" href="/databricks/" target="_top" data-arch-href="/databricks/">
        <g transform="translate(0, 0)">
          <rect x="0" y="0" width="128" height="142" rx="8" fill="{C_PANEL}" stroke="{C_HAIR}" stroke-width="1"/>
          {embed_icon("assets/stack/clean/databricks.svg", 41, 24, 46, prefix="c2db")}
          <text x="64" y="106" font-family="{FONT_SANS}" font-size="13" font-weight="600" fill="{C_INK}" text-anchor="middle">Databricks</text>
          <text x="64" y="125" font-family="{FONT_MONO}" font-size="10.5" font-weight="600" fill="{C_CYAN_TEXT}" text-anchor="middle">Unity Catalog</text>
        </g>
      </a>
      <a class="arch-logo-link" href="/snowflake/" target="_top" data-arch-href="/snowflake/">
        <g transform="translate(146, 0)">
          <rect x="0" y="0" width="128" height="142" rx="8" fill="{C_PANEL}" stroke="{C_HAIR}" stroke-width="1"/>
          {embed_icon("assets/stack/clean/snowflake.svg", 41, 24, 46, prefix="c2sf")}
          <text x="64" y="106" font-family="{FONT_SANS}" font-size="13" font-weight="600" fill="{C_INK}" text-anchor="middle">Snowflake</text>
          <text x="64" y="125" font-family="{FONT_MONO}" font-size="10.5" font-weight="600" fill="{C_CYAN_TEXT}" text-anchor="middle">Cortex AI</text>
        </g>
      </a>
      <g transform="translate(292, 0)">
        <rect x="0" y="0" width="128" height="142" rx="8" fill="{C_PANEL}" stroke="{C_HAIR}" stroke-width="1"/>
        {embed_icon("assets/stack/postgresql.svg", 41, 24, 46, prefix="c2pg")}
        <text x="64" y="106" font-family="{FONT_SANS}" font-size="13" font-weight="600" fill="{C_INK}" text-anchor="middle">PostgreSQL</text>
        <text x="64" y="125" font-family="{FONT_MONO}" font-size="10.5" font-weight="600" fill="{C_MUTED}" text-anchor="middle">pgvector</text>
      </g>
    </g>
  </g>

  <!-- Card 2.2: Distributed Compute -->
  <g transform="translate(16, 350)">
    <rect x="0" y="0" width="468" height="282" rx="8" fill="{C_WHITE}" stroke="{C_INK}" stroke-width="1.25"/>
    <text x="24" y="42" font-family="{FONT_DISPLAY}" font-size="18" font-weight="700" fill="{C_INK}">Distributed Compute</text>
    <text x="24" y="68" font-family="{FONT_SANS}" font-size="13" font-weight="400" fill="{C_BODY}">Python Runtime, Celery Workers, Kubernetes Pods</text>
    <line x1="24" y1="88" x2="444" y2="88" stroke="{C_HAIR}" stroke-width="1"/>
    <g transform="translate(24, 110)">
      <g transform="translate(0, 0)">
        <rect x="0" y="0" width="128" height="142" rx="8" fill="{C_PANEL}" stroke="{C_HAIR}" stroke-width="1"/>
        {embed_icon("assets/stack/python.svg", 41, 24, 46, prefix="c2py")}
        <text x="64" y="106" font-family="{FONT_SANS}" font-size="13" font-weight="600" fill="{C_INK}" text-anchor="middle">Python</text>
        <text x="64" y="125" font-family="{FONT_MONO}" font-size="10.5" font-weight="600" fill="{C_MUTED}" text-anchor="middle">Async Runtime</text>
      </g>
      <g transform="translate(146, 0)">
        <rect x="0" y="0" width="128" height="142" rx="8" fill="{C_PANEL}" stroke="{C_HAIR}" stroke-width="1"/>
        {embed_icon("assets/stack/celery.svg", 41, 24, 46, prefix="c2cel")}
        <text x="64" y="106" font-family="{FONT_SANS}" font-size="13" font-weight="600" fill="{C_INK}" text-anchor="middle">Celery</text>
        <text x="64" y="125" font-family="{FONT_MONO}" font-size="10.5" font-weight="600" fill="{C_MUTED}" text-anchor="middle">Worker Queues</text>
      </g>
      <g transform="translate(292, 0)">
        <rect x="0" y="0" width="128" height="142" rx="8" fill="{C_PANEL}" stroke="{C_HAIR}" stroke-width="1"/>
        {embed_icon("assets/stack/kubernetes.svg", 41, 24, 46, prefix="c2k8s")}
        <text x="64" y="106" font-family="{FONT_SANS}" font-size="13" font-weight="600" fill="{C_INK}" text-anchor="middle">Kubernetes</text>
        <text x="64" y="125" font-family="{FONT_MONO}" font-size="10.5" font-weight="600" fill="{C_MUTED}" text-anchor="middle">Pod Scaling</text>
      </g>
    </g>
  </g>
</g>""")

    # COLUMN II: [3]..[8]
    parts.append(f"""
<!-- [3] State and Ontology -->
<g transform="translate(600, 124)">
  {module_header("3", "State and Ontology")}
  <rect x="0" y="36" width="960" height="212" rx="10" fill="{C_PANEL}" stroke="{C_INK}" stroke-width="1.25"/>

  <!-- Left Sub-Container: LangGraph State Core -->
  <g transform="translate(16, 52)">
    <a class="arch-node-link" href="/langchain/" target="_top" data-arch-href="/langchain/">
      <rect class="arch-card-bg" x="0" y="0" width="444" height="180" rx="8" fill="{C_WHITE}" stroke="{C_INK}" stroke-width="1.25"/>
      {embed_icon("assets/stack/clean/langgraph.svg", 16, 14, 24, prefix="c3lg")}
      <text x="48" y="31.5" font-family="{FONT_DISPLAY}" font-size="15.5" font-weight="700" fill="{C_INK}">LangGraph State Core</text>
      <g transform="translate(414, 14)"><rect width="18" height="18" rx="4" fill="{C_PANEL}" stroke="{C_HAIR}" stroke-width="1"/><path d="M6 12L12 6M12 6H7.5M12 6V10.5" fill="none" stroke="{C_CYAN_TEXT}" stroke-width="1.4" stroke-linecap="round" stroke-linejoin="round"/></g>
    </a>
    <g transform="translate(14, 52)">
      <rect x="0" y="0" width="132" height="112" rx="6" fill="{C_PANEL}" stroke="{C_HAIR}" stroke-width="1"/>
      <text x="12" y="28" font-family="{FONT_DISPLAY}" font-size="13" font-weight="700" fill="{C_INK}">Semantic State</text>
      <text x="12" y="54" font-family="{FONT_SANS}" font-size="11.5" fill="{C_BODY}">Business Objects</text>
      <text x="12" y="72" font-family="{FONT_SANS}" font-size="11.5" fill="{C_BODY}">Pydantic Schemas</text>
      {embed_icon("assets/stack/pydantic.svg", 12, 84, 16, prefix="c3py")}
      <text x="34" y="96" font-family="{FONT_MONO}" font-size="10" font-weight="600" fill="{C_MUTED}">Ontology</text>
    </g>
    <g transform="translate(156, 52)">
      <rect x="0" y="0" width="132" height="112" rx="6" fill="{C_PANEL}" stroke="{C_HAIR}" stroke-width="1"/>
      <text x="12" y="28" font-family="{FONT_DISPLAY}" font-size="13" font-weight="700" fill="{C_INK}">Kinetic State</text>
      <text x="12" y="54" font-family="{FONT_SANS}" font-size="11.5" fill="{C_BODY}">Step Memory</text>
      <text x="12" y="72" font-family="{FONT_SANS}" font-size="11.5" fill="{C_BODY}">State Reducers</text>
      <text x="12" y="96" font-family="{FONT_MONO}" font-size="10" font-weight="600" fill="{C_MUTED}">Checkpoints</text>
    </g>
    <g transform="translate(298, 52)">
      <rect x="0" y="0" width="132" height="112" rx="6" fill="{C_PANEL}" stroke="{C_HAIR}" stroke-width="1"/>
      <text x="12" y="28" font-family="{FONT_DISPLAY}" font-size="13" font-weight="700" fill="{C_INK}">Dynamic State</text>
      <text x="12" y="54" font-family="{FONT_SANS}" font-size="11.5" fill="{C_BODY}">Decision Paths</text>
      <text x="12" y="72" font-family="{FONT_SANS}" font-size="11.5" fill="{C_BODY}">Conditional Edges</text>
      <text x="12" y="96" font-family="{FONT_MONO}" font-size="10" font-weight="600" fill="{C_MUTED}">StateGraph</text>
    </g>
  </g>

  <!-- Bidirectional connector State Core <-> Tool Action Protocol -->
  {arrow_path("M 464 142 L 492 142", bidirectional=True)}

  <!-- Right Sub-Container: Tool Action Protocol -->
  <g transform="translate(496, 52)">
    <a class="arch-node-link" href="/mcp/" target="_top" data-arch-href="/mcp/">
      <rect class="arch-card-bg" x="0" y="0" width="448" height="180" rx="8" fill="{C_WHITE}" stroke="{C_INK}" stroke-width="1.25"/>
      {embed_icon("assets/stack/mcp.svg", 16, 14, 24, prefix="c3mcp")}
      <text x="48" y="31.5" font-family="{FONT_DISPLAY}" font-size="15.5" font-weight="700" fill="{C_INK}">Tool Action Protocol</text>
      <g transform="translate(418, 14)"><rect width="18" height="18" rx="4" fill="{C_PANEL}" stroke="{C_HAIR}" stroke-width="1"/><path d="M6 12L12 6M12 6H7.5M12 6V10.5" fill="none" stroke="{C_CYAN_TEXT}" stroke-width="1.4" stroke-linecap="round" stroke-linejoin="round"/></g>
    </a>
    <g transform="translate(14, 52)">
      <rect x="0" y="0" width="98" height="112" rx="6" fill="{C_PANEL}" stroke="{C_HAIR}" stroke-width="1"/>
      <text x="10" y="28" font-family="{FONT_DISPLAY}" font-size="12.5" font-weight="700" fill="{C_INK}">Read Data</text>
      <text x="10" y="54" font-family="{FONT_SANS}" font-size="11" fill="{C_BODY}">SQL &amp; Vector</text>
      <text x="10" y="72" font-family="{FONT_SANS}" font-size="11" fill="{C_BODY}">Queries</text>
      <text x="10" y="96" font-family="{FONT_MONO}" font-size="9.5" font-weight="600" fill="{C_MUTED}">READONLY</text>
    </g>
    <g transform="translate(121, 52)">
      <rect x="0" y="0" width="98" height="112" rx="6" fill="{C_PANEL}" stroke="{C_HAIR}" stroke-width="1"/>
      <text x="10" y="28" font-family="{FONT_DISPLAY}" font-size="12.5" font-weight="700" fill="{C_INK}">Run Logic</text>
      <text x="10" y="54" font-family="{FONT_SANS}" font-size="11" fill="{C_BODY}">Deterministic</text>
      <text x="10" y="72" font-family="{FONT_SANS}" font-size="11" fill="{C_BODY}">Calculators</text>
      <text x="10" y="96" font-family="{FONT_MONO}" font-size="9.5" font-weight="600" fill="{C_MUTED}">SANDBOX</text>
    </g>
    <g transform="translate(228, 52)">
      <rect x="0" y="0" width="98" height="112" rx="6" fill="{C_PANEL}" stroke="{C_HAIR}" stroke-width="1"/>
      <text x="10" y="28" font-family="{FONT_DISPLAY}" font-size="12.5" font-weight="700" fill="{C_INK}">Write State</text>
      <text x="10" y="54" font-family="{FONT_SANS}" font-size="11" fill="{C_BODY}">Structured</text>
      <text x="10" y="72" font-family="{FONT_SANS}" font-size="11" fill="{C_BODY}">ERP Updates</text>
      <text x="10" y="96" font-family="{FONT_MONO}" font-size="9.5" font-weight="600" fill="{C_MUTED}">GUARDED</text>
    </g>
    <g transform="translate(335, 52)">
      <rect x="0" y="0" width="98" height="112" rx="6" fill="{C_PANEL}" stroke="{C_HAIR}" stroke-width="1"/>
      <text x="10" y="28" font-family="{FONT_DISPLAY}" font-size="12.5" font-weight="700" fill="{C_INK}">MCP Bridge</text>
      <text x="10" y="54" font-family="{FONT_SANS}" font-size="11" fill="{C_BODY}">Model Context</text>
      <text x="10" y="72" font-family="{FONT_SANS}" font-size="11" fill="{C_BODY}">Protocol</text>
      <text x="10" y="96" font-family="{FONT_MONO}" font-size="9.5" font-weight="600" fill="{C_CYAN_TEXT}">MCP v1</text>
    </g>
  </g>
</g>""")

    # Connector [3] -> [4]
    parts.append(arrow_path("M 1080 372 L 1080 404", start_dot=(1080, 372)))

    parts.append(f"""
<!-- [4] Security and Governance -->
<g transform="translate(600, 408)">
  {module_header("4", "Security and Governance")}
  <rect x="0" y="36" width="960" height="114" rx="10" fill="{C_PANEL}" stroke="{C_INK}" stroke-width="1.25"/>

  <g transform="translate(16, 52)">
    <g transform="translate(0, 0)">
      <rect x="0" y="0" width="218" height="82" rx="8" fill="{C_WHITE}" stroke="{C_INK}" stroke-width="1.25"/>
      {embed_icon("assets/stack/pydantic.svg", 190, 12, 16, prefix="c4py")}
      <text x="14" y="32" font-family="{FONT_DISPLAY}" font-size="12.5" font-weight="700" fill="{C_INK}">Deterministic Guardrails</text>
      <text x="16" y="58" font-family="{FONT_SANS}" font-size="11.5" fill="{C_BODY}">Pydantic Schema &amp; Policy Locks</text>
    </g>
    <g transform="translate(236, 0)">
      <rect x="0" y="0" width="218" height="82" rx="8" fill="{C_WHITE}" stroke="{C_INK}" stroke-width="1.25"/>
      {approval_badge}
      <text x="16" y="32" font-family="{FONT_DISPLAY}" font-size="13.5" font-weight="700" fill="{C_INK}">Human Approval</text>
      <text x="16" y="58" font-family="{FONT_SANS}" font-size="11.5" fill="{C_BODY}">Sign-Off for Critical Actions</text>
    </g>
    <g transform="translate(472, 0)">
      <rect x="0" y="0" width="218" height="82" rx="8" fill="{C_WHITE}" stroke="{C_INK}" stroke-width="1.25"/>
      {embed_icon("assets/stack/clean/langgraph.svg", 184, 12, 18, prefix="c4lg")}
      <text x="16" y="32" font-family="{FONT_DISPLAY}" font-size="13.5" font-weight="700" fill="{C_INK}">State Checkpoints</text>
      <text x="16" y="58" font-family="{FONT_SANS}" font-size="11.5" fill="{C_BODY}">Instant Undo &amp; Time-Travel</text>
    </g>
    <g transform="translate(708, 0)">
      <rect x="0" y="0" width="220" height="82" rx="8" fill="{C_WHITE}" stroke="{C_INK}" stroke-width="1.25"/>
      {lock_badge}
      <text x="16" y="32" font-family="{FONT_DISPLAY}" font-size="13.5" font-weight="700" fill="{C_INK}">Access Control</text>
      <text x="16" y="58" font-family="{FONT_SANS}" font-size="11.5" fill="{C_BODY}">Scoped Identity &amp; Audit</text>
    </g>
  </g>
</g>""")

    # Connector [4] -> [5]
    parts.append(arrow_path("M 831 558 L 831 592", start_dot=(831, 558)))

    parts.append(f"""
<!-- [5] Agent Lifecycle & [6] Operational Automation -->
<g transform="translate(600, 596)">
  {module_header("5", "Agent Lifecycle")}
  <rect x="0" y="36" width="462" height="294" rx="10" fill="{C_PANEL}" stroke="{C_INK}" stroke-width="1.25"/>
  {icon_box_card(16, 52, 430, 78, embed_icon("assets/stack/clean/langchain.svg", 25, 25, 28, prefix="c5lc"), "Agent Specification", "System Prompts, Tool Binding, Role Rules", href="/langchain/")}
  {icon_box_card(16, 144, 430, 78, embed_icon("assets/stack/clean/langgraph.svg", 25, 25, 28, prefix="c5lg"), "Agent Orchestration", "LangGraph StateGraph, Supervisor Loops", href="/langchain/")}
  {icon_box_card(16, 236, 430, 78, embed_icon("assets/stack/clean/braintrust.svg", 25, 25, 28, prefix="c5bt"), "Evaluation Suites", "Braintrust &amp; LangSmith Accuracy Gates", href="/braintrust/")}
</g>""")

    # Connector [5] -> [6]
    parts.append(arrow_path("M 1062 779 L 1094 779", start_dot=(1062, 779)))

    parts.append(f"""
<g transform="translate(1098, 596)">
  {module_header("6", "Operational Automation")}
  <rect x="0" y="36" width="462" height="294" rx="10" fill="{C_PANEL}" stroke="{C_INK}" stroke-width="1.25"/>
  {icon_box_card(16, 52, 430, 78, embed_icon("assets/stack/airflow.svg", 25, 25, 28, prefix="c6af"), "Scheduled Jobs", "Apache Airflow, Celery Beat, Cron Triggers")}
  {icon_box_card(16, 144, 430, 78, embed_icon("assets/stack/kafka.svg", 25, 25, 28, prefix="c6kf"), "Event Streams", "Apache Kafka, SQS Queues, Webhooks")}
  {icon_box_card(16, 236, 430, 78, embed_icon("assets/stack/fastapi.svg", 25, 25, 28, prefix="c6fa"), "Service APIs", "FastAPI, LangGraph API, WebSockets")}
</g>""")

    # Connector [5] -> [7]
    parts.append(arrow_path("M 831 926 L 831 960", start_dot=(831, 926)))

    parts.append(f"""
<!-- [7] System Observability -->
<g transform="translate(600, 964)">
  {module_header("7", "System Observability")}
  <rect x="0" y="36" width="462" height="252" rx="10" fill="{C_PANEL}" stroke="{C_INK}" stroke-width="1.25"/>

  <!-- Card 7.1: Live Flight Recorder (LangSmith + OpenTelemetry dual left tray) -->
  <g transform="translate(16, 52)">
    <rect x="0" y="0" width="430" height="100" rx="8" fill="{C_WHITE}" stroke="{C_INK}" stroke-width="1.25"/>
    <rect x="16" y="27" width="76" height="46" rx="6" fill="{C_PANEL}" stroke="{C_HAIR}" stroke-width="1"/>
    {embed_icon("assets/stack/clean/langsmith.svg", 25, 38, 24, prefix="c7ls")}
    {embed_icon("assets/stack/opentelemetry.svg", 59, 38, 24, prefix="c7ot")}
    <text x="106" y="44" font-family="{FONT_DISPLAY}" font-size="16" font-weight="700" fill="{C_INK}">Live Flight Recorder</text>
    <text x="106" y="68" font-family="{FONT_SANS}" font-size="12" fill="{C_BODY}"><tspan font-weight="600" fill="{C_INK}">LangSmith</tspan> · OpenTelemetry Traces</text>
  </g>

  {arrow_path("M 231 152 L 231 174", start_dot=(231, 152))}

  <!-- Card 7.2: Token & Cost Telemetry -->
  <g transform="translate(16, 178)">
    <rect x="0" y="0" width="430" height="94" rx="8" fill="{C_WHITE}" stroke="{C_INK}" stroke-width="1.25"/>
    <rect x="16" y="24" width="46" height="46" rx="6" fill="{C_PANEL}" stroke="{C_HAIR}" stroke-width="1"/>
    {gauge_icon}
    <text x="76" y="42" font-family="{FONT_DISPLAY}" font-size="16" font-weight="700" fill="{C_INK}">Token &amp; Cost Telemetry</text>
    <text x="76" y="65" font-family="{FONT_SANS}" font-size="12.5" fill="{C_BODY}">Step-Level Token Ledger, Latency SLAs &amp; Audit</text>
  </g>
</g>

<!-- [8] Secure Model Access -->
<g transform="translate(1098, 964)">
  {module_header("8", "Secure Model Access")}
  <rect x="0" y="36" width="462" height="252" rx="10" fill="{C_PANEL}" stroke="{C_INK}" stroke-width="1.25"/>

  <!-- Card 8.1: Semantic Cache with authentic Redis SVG -->
  <g transform="translate(16, 52)">
    <rect x="0" y="0" width="430" height="72" rx="8" fill="{C_WHITE}" stroke="{C_INK}" stroke-width="1.25"/>
    <rect x="16" y="13" width="46" height="46" rx="6" fill="{C_PANEL}" stroke="{C_HAIR}" stroke-width="1"/>
    {embed_icon("assets/stack/redis.svg", 25, 22, 28, prefix="c8rd")}
    <text x="76" y="32" font-family="{FONT_DISPLAY}" font-size="15.5" font-weight="700" fill="{C_INK}">Semantic Cache</text>
    <text x="76" y="53" font-family="{FONT_SANS}" font-size="12" fill="{C_BODY}">Redis Enterprise Cache · Vector Similarity &amp; Failover</text>
  </g>

  <!-- 3 Model Gardens (100% English!) -->
  <g transform="translate(16, 136)">
    <g transform="translate(0, 0)">
      <rect x="0" y="0" width="134" height="136" rx="8" fill="{C_WHITE}" stroke="{C_INK}" stroke-width="1.25"/>
      {embed_icon("assets/stack/clean/bedrock.svg", 14, 12, 26, prefix="c8br")}
      <text x="14" y="56" font-family="{FONT_DISPLAY}" font-size="13" font-weight="700" fill="{C_INK}">AWS Bedrock</text>
      <text x="14" y="76" font-family="{FONT_SANS}" font-size="10.5" fill="{C_BODY}">Foundation Models</text>
      <text x="14" y="92" font-family="{FONT_SANS}" font-size="10.5" fill="{C_BODY}">Claude, Nova API</text>
      <text x="14" y="108" font-family="{FONT_SANS}" font-size="10.5" fill="{C_BODY}">Private VPC Access</text>
      <text x="14" y="124" font-family="{FONT_MONO}" font-size="9.5" font-weight="600" fill="{C_MUTED}">Native Guardrails</text>
    </g>
    <g transform="translate(148, 0)">
      <rect x="0" y="0" width="134" height="136" rx="8" fill="{C_WHITE}" stroke="{C_INK}" stroke-width="1.25"/>
      {embed_icon("assets/stack/vertexai.svg", 14, 12, 26, prefix="c8vx")}
      <text x="14" y="56" font-family="{FONT_DISPLAY}" font-size="13" font-weight="700" fill="{C_INK}">Vertex AI Garden</text>
      <text x="14" y="76" font-family="{FONT_SANS}" font-size="10.5" fill="{C_BODY}">Gemini Catalog</text>
      <text x="14" y="92" font-family="{FONT_SANS}" font-size="10.5" fill="{C_BODY}">Open Weight Models</text>
      <text x="14" y="108" font-family="{FONT_SANS}" font-size="10.5" fill="{C_BODY}">Enterprise Tuning</text>
      <text x="14" y="124" font-family="{FONT_MONO}" font-size="9.5" font-weight="600" fill="{C_MUTED}">Google Cloud VPC</text>
    </g>
    <g transform="translate(296, 0)">
      <rect x="0" y="0" width="134" height="136" rx="8" fill="{C_WHITE}" stroke="{C_INK}" stroke-width="1.25"/>
      {embed_icon("assets/stack/clean/azure.svg", 14, 12, 26, prefix="c8az")}
      <text x="14" y="56" font-family="{FONT_DISPLAY}" font-size="12.5" font-weight="700" fill="{C_INK}">Azure AI Foundry</text>
      <text x="14" y="76" font-family="{FONT_SANS}" font-size="10.5" fill="{C_BODY}">Azure OpenAI</text>
      <text x="14" y="92" font-family="{FONT_SANS}" font-size="10.5" fill="{C_BODY}">Unified Model Hub</text>
      <text x="14" y="108" font-family="{FONT_SANS}" font-size="10.5" fill="{C_BODY}">Enterprise Isolation</text>
      <text x="14" y="124" font-family="{FONT_MONO}" font-size="9.5" font-weight="600" fill="{C_MUTED}">Microsoft Cloud</text>
    </g>
  </g>
</g>""")

    # COLUMN III: [9]..[12]
    parts.append(f"""
<!-- [9] Development Environments -->
<g transform="translate(1620, 124)">
  {module_header("9", "Development Environments")}
  <rect x="0" y="36" width="500" height="152" rx="10" fill="{C_PANEL}" stroke="{C_INK}" stroke-width="1.25"/>
  <g transform="translate(16, 52)">
    <a class="arch-node-link" href="/langchain/" target="_top" data-arch-href="/langchain/">
      <rect class="arch-card-bg" x="0" y="0" width="468" height="120" rx="8" fill="{C_WHITE}" stroke="{C_INK}" stroke-width="1.25"/>
      <rect x="16" y="37" width="76" height="46" rx="6" fill="{C_PANEL}" stroke="{C_HAIR}" stroke-width="1"/>
      {embed_icon("assets/stack/clean/langgraph.svg", 25, 48, 24, prefix="c9lg")}
      {embed_icon("assets/stack/mcp.svg", 59, 48, 24, prefix="c9mcp")}
      <g transform="translate(438, 12)"><rect width="18" height="18" rx="4" fill="{C_PANEL}" stroke="{C_HAIR}" stroke-width="1"/><path d="M6 12L12 6M12 6H7.5M12 6V10.5" fill="none" stroke="{C_CYAN_TEXT}" stroke-width="1.4" stroke-linecap="round" stroke-linejoin="round"/></g>
      <text x="106" y="54" font-family="{FONT_DISPLAY}" font-size="17" font-weight="700" fill="{C_INK}">Visual Graph Studio</text>
      <text x="106" y="78" font-family="{FONT_SANS}" font-size="12.5" fill="{C_BODY}"><tspan font-weight="600" fill="{C_INK}">LangGraph Studio</tspan> · Sandboxes, MCP Inspector</text>
    </a>
  </g>
</g>""")

    # Connector [9] -> [10]
    parts.append(arrow_path("M 1870 312 L 1870 376", start_dot=(1870, 312)))

    parts.append(f"""
<!-- [10] Package and Deploy -->
<g transform="translate(1620, 380)">
  {module_header("10", "Package and Deploy")}
  <rect x="0" y="36" width="500" height="196" rx="10" fill="{C_PANEL}" stroke="{C_INK}" stroke-width="1.25"/>
  <g transform="translate(16, 52)">
    <rect x="0" y="0" width="468" height="164" rx="8" fill="{C_WHITE}" stroke="{C_INK}" stroke-width="1.25"/>
    <text x="20" y="34" font-family="{FONT_DISPLAY}" font-size="16.5" font-weight="700" fill="{C_INK}">Container Runtime &amp; Cloud</text>
    <text x="20" y="56" font-family="{FONT_SANS}" font-size="12.5" fill="{C_BODY}">Docker Compose, Kubernetes, AWS, Google Cloud, Azure</text>
    <line x1="20" y1="70" x2="448" y2="70" stroke="{C_HAIR}" stroke-width="1"/>
    <g transform="translate(20, 86)">
      <g transform="translate(0, 0)">
        {embed_icon("assets/stack/docker.svg", 19, 4, 34, prefix="c10dk")}
        <text x="36" y="58" font-family="{FONT_SANS}" font-size="11.5" font-weight="600" fill="{C_INK}" text-anchor="middle">Docker</text>
      </g>
      <g transform="translate(88, 0)">
        {embed_icon("assets/stack/kubernetes.svg", 19, 4, 34, prefix="c10k8")}
        <text x="36" y="58" font-family="{FONT_SANS}" font-size="11.5" font-weight="600" fill="{C_INK}" text-anchor="middle">Kubernetes</text>
      </g>
      <g transform="translate(178, 0)">
        {embed_icon("assets/stack/aws.svg", 12, 8, 48, w_override=48, h_override=29, prefix="c10aws")}
        <text x="36" y="58" font-family="{FONT_SANS}" font-size="11.5" font-weight="600" fill="{C_INK}" text-anchor="middle">AWS</text>
      </g>
      <g transform="translate(268, 0)">
        {embed_icon("assets/stack/gcp.svg", 19, 4, 34, prefix="c10gcp")}
        <text x="36" y="58" font-family="{FONT_SANS}" font-size="11.5" font-weight="600" fill="{C_INK}" text-anchor="middle">Google Cloud</text>
      </g>
      <g transform="translate(358, 0)">
        {embed_icon("assets/stack/azure-cloud.svg", 19, 4, 34, prefix="c10az")}
        <text x="36" y="58" font-family="{FONT_SANS}" font-size="11.5" font-weight="600" fill="{C_INK}" text-anchor="middle">Azure</text>
      </g>
    </g>
  </g>
</g>""")

    # Connector [10] -> [11]
    parts.append(arrow_path("M 1870 612 L 1870 676", start_dot=(1870, 612)))

    parts.append(f"""
<!-- [11] AI Applications -->
<g transform="translate(1620, 680)">
  {module_header("11", "AI Applications")}
  <rect x="0" y="36" width="500" height="152" rx="10" fill="{C_PANEL}" stroke="{C_INK}" stroke-width="1.25"/>
  <g transform="translate(16, 52)">
    <rect x="0" y="0" width="468" height="120" rx="8" fill="{C_WHITE}" stroke="{C_INK}" stroke-width="1.25"/>
    <rect x="16" y="37" width="76" height="46" rx="6" fill="{C_PANEL}" stroke="{C_HAIR}" stroke-width="1"/>
    {embed_icon("assets/stack/slack.svg", 25, 48, 24, prefix="c11sl")}
    {embed_icon("assets/stack/teams.svg", 59, 48, 24, prefix="c11tm")}
    <text x="106" y="54" font-family="{FONT_DISPLAY}" font-size="17" font-weight="700" fill="{C_INK}">Copilots &amp; Workspaces</text>
    <text x="106" y="78" font-family="{FONT_SANS}" font-size="12.5" fill="{C_BODY}">Custom Web UI, Slack &amp; Teams, Canvas</text>
  </g>
</g>""")

    # Connector [11] -> [12]
    parts.append(arrow_path("M 1870 868 L 1870 960", start_dot=(1870, 868)))

    parts.append(f"""
<!-- [12] Enterprise Automation -->
<g transform="translate(1620, 964)">
  {module_header("12", "Enterprise Automation")}
  <rect x="0" y="36" width="500" height="252" rx="10" fill="{C_PANEL}" stroke="{C_INK}" stroke-width="1.25"/>
  <g transform="translate(16, 52)">
    <a class="arch-node-link" href="/langchain/" target="_top" data-arch-href="/langchain/">
      <rect class="arch-card-bg" x="0" y="0" width="468" height="220" rx="8" fill="{C_WHITE}" stroke="{C_INK}" stroke-width="1.25"/>
      <rect x="16" y="20" width="46" height="46" rx="6" fill="{C_PANEL}" stroke="{C_HAIR}" stroke-width="1"/>
      {embed_icon("assets/stack/clean/deepagents.svg", 25, 29, 28, prefix="c12da")}
      <text x="76" y="38" font-family="{FONT_DISPLAY}" font-size="17" font-weight="700" fill="{C_INK}">Multi-Agent Swarms</text>
      <text x="76" y="61" font-family="{FONT_SANS}" font-size="13" fill="{C_BODY}">LangChain Deep Agents, Shared Memory, MCP</text>
      <g transform="translate(438, 12)"><rect width="18" height="18" rx="4" fill="{C_PANEL}" stroke="{C_HAIR}" stroke-width="1"/><path d="M6 12L12 6M12 6H7.5M12 6V10.5" fill="none" stroke="{C_CYAN_TEXT}" stroke-width="1.4" stroke-linecap="round" stroke-linejoin="round"/></g>
    </a>
    <line x1="16" y1="88" x2="452" y2="88" stroke="{C_HAIR}" stroke-width="1"/>
    <g transform="translate(16, 104)">
      <g transform="translate(0, 0)">
        <rect x="0" y="0" width="136" height="96" rx="6" fill="{C_PANEL}" stroke="{C_HAIR}" stroke-width="1"/>
        {embed_icon("assets/stack/clean/langgraph.svg", 12, 12, 20, prefix="c12lg")}
        <text x="12" y="54" font-family="{FONT_DISPLAY}" font-size="12.5" font-weight="700" fill="{C_INK}">Supervisor Graph</text>
        <text x="12" y="76" font-family="{FONT_MONO}" font-size="10" font-weight="600" fill="{C_MUTED}">Role Delegation</text>
      </g>
      <g transform="translate(150, 0)">
        <rect x="0" y="0" width="136" height="96" rx="6" fill="{C_PANEL}" stroke="{C_HAIR}" stroke-width="1"/>
        {embed_icon("assets/stack/clean/deepagents.svg", 12, 12, 20, prefix="c12mem")}
        <text x="12" y="54" font-family="{FONT_DISPLAY}" font-size="12.5" font-weight="700" fill="{C_INK}">Shared Memory</text>
        <text x="12" y="76" font-family="{FONT_MONO}" font-size="10" font-weight="600" fill="{C_MUTED}">Cross-Agent State</text>
      </g>
      <g transform="translate(300, 0)">
        <rect x="0" y="0" width="136" height="96" rx="6" fill="{C_PANEL}" stroke="{C_HAIR}" stroke-width="1"/>
        {embed_icon("assets/stack/mcp.svg", 12, 12, 20, prefix="c12mcp")}
        <text x="12" y="54" font-family="{FONT_DISPLAY}" font-size="12.5" font-weight="700" fill="{C_INK}">MCP Mesh</text>
        <text x="12" y="76" font-family="{FONT_MONO}" font-size="10" font-weight="600" fill="{C_CYAN_TEXT}">Federated Tools</text>
      </g>
    </g>
  </g>
</g>""")

    # INTER-COLUMN FLOW ARROWS
    parts.append("\n<!-- INTER-COLUMN ARROWS -->")
    parts.append(arrow_path("M 540 286 L 596 286", start_dot=(540, 286)))
    parts.append(arrow_path("M 540 779 L 596 779", start_dot=(540, 779)))
    parts.append(arrow_path("M 1560 250 L 1616 250", start_dot=(1560, 250)))
    parts.append(arrow_path("M 1620 516 L 1600 516 Q 1590 516 1590 526 L 1590 704 Q 1590 714 1580 714 L 1564 714", start_dot=(1620, 516)))
    parts.append(arrow_path("M 1560 792 L 1616 792", start_dot=(1560, 792)))
    parts.append(arrow_path("M 1560 1126 L 1616 1126", start_dot=(1560, 1126)))

    parts.append("</svg>")
    return "\n".join(parts)


def build_html(svg_markup: str) -> str:
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>Enterprise Agentic Architecture Blueprint &middot; hsnlabs</title>
  <meta name="description" content="Interactive 12-component blueprint of the hsnlabs Enterprise Agentic Development Life Cycle (ADLC): LangGraph state machines, Pydantic guardrails, Databricks, Snowflake, MCP, and LangSmith observability.">
  <meta property="og:type" content="website">
  <meta property="og:url" content="https://hsnlabs.ai/architecture.html">
  <meta property="og:title" content="Enterprise Agentic Architecture Blueprint &middot; hsnlabs">
  <meta property="og:description" content="Interactive 12-component blueprint of the hsnlabs Enterprise Agentic Development Life Cycle (ADLC): LangGraph state machines, Pydantic guardrails, Databricks, Snowflake, MCP, and LangSmith observability.">
  <meta property="og:image" content="https://hsnlabs.ai/assets/brand/og-image.png">
  <meta property="og:image:width" content="1200">
  <meta property="og:image:height" content="630">
  <meta name="twitter:card" content="summary_large_image">
  <meta name="twitter:url" content="https://hsnlabs.ai/architecture.html">
  <meta name="twitter:title" content="Enterprise Agentic Architecture Blueprint &middot; hsnlabs">
  <meta name="twitter:description" content="Interactive 12-component blueprint of the hsnlabs Enterprise Agentic Development Life Cycle (ADLC): LangGraph state machines, Pydantic guardrails, Databricks, Snowflake, MCP, and LangSmith observability.">
  <meta name="twitter:image" content="https://hsnlabs.ai/assets/brand/og-image.png">
  <link rel="canonical" href="https://hsnlabs.ai/architecture.html">
  <link rel="icon" href="/assets/brand/favicons/favicon.ico">
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=JetBrains+Mono:wght@500;600;700&family=Plus+Jakarta+Sans:wght@600;700&display=swap" rel="stylesheet">
  <style>
    * {{
      margin: 0;
      padding: 0;
      box-sizing: border-box;
    }}
    html, body {{
      width: 100%;
      height: 100%;
      overflow: hidden;
      background-color: {C_WHITE};
      background-image: radial-gradient({C_HAIR} 1.15px, transparent 1.15px);
      background-size: 18px 18px;
      font-family: {FONT_SANS};
      color: {C_INK};
      -webkit-font-smoothing: antialiased;
    }}
    .arch-shell {{
      width: 100vw;
      height: 100vh;
      display: flex;
      flex-direction: column;
    }}
    .arch-topbar {{
      height: 54px;
      flex: none;
      padding: 0 16px;
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 12px;
      background: {C_CANVAS};
      border-bottom: 1.5px solid {C_INK};
      z-index: 20;
    }}
    .arch-topbar-left, .arch-topbar-right {{
      display: flex;
      align-items: center;
      gap: 8px;
    }}
    .arch-btn {{
      height: 34px;
      padding: 0 12px;
      display: inline-flex;
      align-items: center;
      justify-content: center;
      gap: 6px;
      background: {C_WHITE};
      border: 1.25px solid {C_INK};
      border-radius: 8px;
      color: {C_INK};
      font-family: {FONT_SANS};
      font-size: 13px;
      font-weight: 600;
      text-decoration: none;
      cursor: pointer;
      user-select: none;
      transition: background 0.14s ease;
    }}
    .arch-btn-icon {{
      width: 34px;
      padding: 0;
    }}
    .arch-val {{
      min-width: 54px;
      padding: 0 10px;
      font-family: {FONT_MONO};
      font-size: 12px;
      font-weight: 600;
      font-variant-numeric: tabular-nums;
    }}
    .arch-btn:hover {{
      background: #D6EEFD;
    }}
    .arch-badge {{
      height: 34px;
      padding: 0 12px;
      display: inline-flex;
      align-items: center;
      gap: 8px;
      background: {C_WHITE};
      border: 1.25px solid {C_INK};
      border-radius: 8px;
      font-family: {FONT_MONO};
      font-size: 12px;
      font-weight: 600;
      color: {C_INK};
    }}
    .arch-badge-dot {{
      width: 7px;
      height: 7px;
      border-radius: 9999px;
      background: #16A34A;
    }}
    .arch-viewport {{
      position: relative;
      flex: 1 1 auto;
      width: 100%;
      overflow: hidden;
      cursor: grab;
      touch-action: none;
      user-select: none;
      -webkit-user-select: none;
    }}
    .arch-viewport:active {{
      cursor: grabbing;
    }}
    .arch-canvas {{
      position: absolute;
      top: 0;
      left: 0;
      width: {W}px;
      height: {H}px;
      transform-origin: 0 0;
      will-change: transform;
    }}
    .blueprint-svg {{
      display: block;
      width: {W}px;
      height: {H}px;
    }}
    @media (max-width: 768px) {{
      .arch-badge {{ display: none; }}
      .arch-topbar {{ padding: 0 10px; }}
    }}
  </style>
  <!-- Apollo Website Visitor Tracking -->
  <script>function initApollo(){{var n=Math.random().toString(36).substring(7),o=document.createElement("script");
o.src="https://assets.apollo.io/micro/website-tracker/tracker.iife.js?nocache="+n,o.async=!0,o.defer=!0,
o.onload=function(){{window.trackingFunctions.onLoad({{appId:"69e90a89f9d8290015e5446a"}})}},
document.head.appendChild(o)}}initApollo();</script>
  <link rel="alternate" type="text/markdown" href="https://hsnlabs.ai/architecture.md">
  <!-- Meta Pixel Code -->
  <script>
    !function(f,b,e,v,n,t,s)
    {{if(f.fbq)return;n=f.fbq=function(){{n.callMethod?
    n.callMethod.apply(n,arguments):n.queue.push(arguments)}};
    if(!f._fbq)f._fbq=n;n.push=n;n.loaded=!0;n.version='2.0';
    n.queue=[];t=b.createElement(e);t.async=!0;
    t.src=v;s=b.getElementsByTagName(e)[0];
    s.parentNode.insertBefore(t,s)}}(window, document,'script',
    'https://connect.facebook.net/en_US/fbevents.js');
    fbq('init', '1168556849093631');
    fbq('track', 'PageView');
  </script>
</head>
<body>
  <div class="arch-shell">
    <header class="arch-topbar">
      <div class="arch-topbar-left">
        <a href="/" class="arch-btn" aria-label="Back to site">
          <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><path d="M19 12H5M12 19l-7-7 7-7"/></svg>
          <span>Back to Site</span>
        </a>
        <div class="arch-badge">
          <span class="arch-badge-dot"></span>
          <span>hsnlabs · Agentic Architecture</span>
        </div>
      </div>

      <div class="arch-topbar-right">
        <button type="button" class="arch-btn arch-btn-icon" id="btnZoomOut" title="Zoom out" aria-label="Zoom out">−</button>
        <button type="button" class="arch-btn arch-val" id="btnZoomVal" title="Reset zoom" aria-label="Reset zoom">100%</button>
        <button type="button" class="arch-btn arch-btn-icon" id="btnZoomIn" title="Zoom in" aria-label="Zoom in">+</button>
        <button type="button" class="arch-btn" id="btnReset" title="Fit to view" aria-label="Fit to view">FIT</button>
      </div>
    </header>

    <div class="arch-viewport" id="archViewport">
      <div class="arch-canvas" id="archCanvas">
        {svg_markup}
      </div>
    </div>
  </div>

  <script>
  (function() {{
    var viewport = document.getElementById('archViewport');
    var canvas = document.getElementById('archCanvas');
    var btnIn = document.getElementById('btnZoomIn');
    var btnOut = document.getElementById('btnZoomOut');
    var btnVal = document.getElementById('btnZoomVal');
    var btnReset = document.getElementById('btnReset');
    if (!viewport || !canvas) return;

    var W = {W}, H = {H};
    var scale = 0.65, panX = 0, panY = 0;
    var minScale = 0.35, maxScale = 2.4;
    var isDragging = false, moved = false;
    var startX = 0, startY = 0, startPanX = 0, startPanY = 0;
    var touchDist = 0, touchScale = 1, touchMidX = 0, touchMidY = 0;

    function clamp(v, lo, hi) {{ return Math.min(hi, Math.max(lo, v)); }}

    function fitView() {{
      var vw = viewport.clientWidth || window.innerWidth;
      var vh = viewport.clientHeight || (window.innerHeight - 54);
      var fit = Math.min((vw - 24) / W, (vh - 24) / H);
      minScale = Math.max(0.12, +(fit * 0.85).toFixed(3));
      scale = clamp(fit, minScale, 1.15);
      panX = (vw - W * scale) / 2;
      panY = (vh - H * scale) / 2;
      render();
    }}

    function initMobileOrDesktop() {{
      var vw = viewport.clientWidth || window.innerWidth;
      var vh = viewport.clientHeight || (window.innerHeight - 54);
      fitView();
      if (vw < 640) {{
        // Start focused comfortably on Phase I (width=560) so text is readable immediately on phone, while FIT shows all 3 phases
        scale = clamp((vw - 24) / 560, minScale, maxScale);
        panX = 8 - 32 * scale;
        panY = 12;
        render();
      }}
    }}

    function clampPan() {{
      var vw = viewport.clientWidth || window.innerWidth;
      var vh = viewport.clientHeight || (window.innerHeight - 54);
      var sw = W * scale, sh = H * scale;
      if (sw <= vw - 32) {{
        panX = (vw - sw) / 2;
      }} else {{
        panX = clamp(panX, vw - 24 - sw, 24);
      }}
      if (sh <= vh - 28) {{
        panY = (vh - sh) / 2;
      }} else {{
        panY = clamp(panY, vh - 24 - sh, 24);
      }}
    }}

    function render() {{
      clampPan();
      canvas.style.transform = 'translate3d(' + Math.round(panX) + 'px,' + Math.round(panY) + 'px,0) scale(' + scale + ')';
      if (btnVal) btnVal.textContent = Math.round(scale * 100) + '%';
    }}

    function zoomAt(cx, cy, factor) {{
      var next = clamp(scale * factor, minScale, maxScale);
      if (next === scale) return;
      panX = cx - (cx - panX) * (next / scale);
      panY = cy - (cy - panY) * (next / scale);
      scale = next;
      render();
    }}

    viewport.addEventListener('mousedown', function(e) {{
      if (e.button !== 0) return;
      isDragging = true;
      moved = false;
      startX = e.clientX;
      startY = e.clientY;
      startPanX = panX;
      startPanY = panY;
    }});
    window.addEventListener('mousemove', function(e) {{
      if (!isDragging) return;
      var dx = e.clientX - startX;
      var dy = e.clientY - startY;
      if (Math.hypot(dx, dy) > 5) moved = true;
      panX = startPanX + dx;
      panY = startPanY + dy;
      render();
    }});
    window.addEventListener('mouseup', function() {{ isDragging = false; }});

    canvas.addEventListener('click', function(e) {{
      if (moved && e.target.closest('a')) {{
        e.preventDefault();
        e.stopPropagation();
      }}
      moved = false;
    }}, true);

    viewport.addEventListener('wheel', function(e) {{
      e.preventDefault();
      var rect = viewport.getBoundingClientRect();
      var factor = e.deltaY < 0 ? 1.12 : 0.89;
      zoomAt(e.clientX - rect.left, e.clientY - rect.top, factor);
    }}, {{ passive: false }});

    viewport.addEventListener('dblclick', function(e) {{
      var rect = viewport.getBoundingClientRect();
      if (scale > minScale * 1.35) {{
        fitView();
      }} else {{
        zoomAt(e.clientX - rect.left, e.clientY - rect.top, 1.65);
      }}
    }});

    viewport.addEventListener('touchstart', function(e) {{
      if (e.touches.length === 1) {{
        isDragging = true;
        moved = false;
        startX = e.touches[0].clientX;
        startY = e.touches[0].clientY;
        startPanX = panX;
        startPanY = panY;
      }} else if (e.touches.length === 2) {{
        isDragging = false;
        var dx = e.touches[0].clientX - e.touches[1].clientX;
        var dy = e.touches[0].clientY - e.touches[1].clientY;
        touchDist = Math.hypot(dx, dy);
        touchScale = scale;
        var rect = viewport.getBoundingClientRect();
        touchMidX = (e.touches[0].clientX + e.touches[1].clientX) / 2 - rect.left;
        touchMidY = (e.touches[0].clientY + e.touches[1].clientY) / 2 - rect.top;
      }}
    }}, {{ passive: true }});

    viewport.addEventListener('touchmove', function(e) {{
      e.preventDefault();
      if (isDragging && e.touches.length === 1) {{
        var dx = e.touches[0].clientX - startX;
        var dy = e.touches[0].clientY - startY;
        if (Math.hypot(dx, dy) > 5) moved = true;
        panX = startPanX + dx;
        panY = startPanY + dy;
        render();
      }} else if (e.touches.length === 2 && touchDist > 0) {{
        var dx = e.touches[0].clientX - e.touches[1].clientX;
        var dy = e.touches[0].clientY - e.touches[1].clientY;
        var next = clamp(touchScale * (Math.hypot(dx, dy) / touchDist), minScale, maxScale);
        panX = touchMidX - (touchMidX - panX) * (next / scale);
        panY = touchMidY - (touchMidY - panY) * (next / scale);
        scale = next;
        render();
      }}
    }}, {{ passive: false }});

    viewport.addEventListener('touchend', function() {{
      isDragging = false;
      touchDist = 0;
    }});

    if (btnIn) btnIn.addEventListener('click', function() {{
      zoomAt((viewport.clientWidth || 1000) / 2, (viewport.clientHeight || 600) / 2, 1.22);
    }});
    if (btnOut) btnOut.addEventListener('click', function() {{
      zoomAt((viewport.clientWidth || 1000) / 2, (viewport.clientHeight || 600) / 2, 1 / 1.22);
    }});
    if (btnVal) btnVal.addEventListener('click', fitView);
    if (btnReset) btnReset.addEventListener('click', fitView);

    window.addEventListener('resize', fitView);
    initMobileOrDesktop();
  }})();
  </script>
</body>
</html>"""


def main():
    svg_markup = build_svg()
    OUT_SVG.write_text('<?xml version="1.0" encoding="UTF-8"?>\n' + svg_markup, encoding="utf-8")
    OUT_HTML.write_text(build_html(svg_markup), encoding="utf-8")
    print(f"Wrote {OUT_SVG} ({len(svg_markup)} bytes)")
    print(f"Wrote {OUT_HTML} ({len(OUT_HTML.read_text(encoding='utf-8'))} bytes)")


if __name__ == "__main__":
    main()
