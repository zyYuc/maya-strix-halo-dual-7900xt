#!/usr/bin/env python3
"""Render internationalized English SVG benchmark charts and the editorial hero banner
in a warm Nordic ceramic gallery light theme.

Outputs:
  - docs/hero-banner.svg              (1280x640 social preview & README hero banner)
  - docs/benchmark-standard-long.svg  (Chart 1: Standard Long-Context 5K-120K Cold vs Warm)
  - docs/benchmark-real-code.svg      (Chart 2: High-Uniqueness Real Codebase 5K-120K)
  - docs/benchmark-turbo-pareto.svg   (Chart 3: Turbo 0/1/2 Speed vs Mean KL Pareto Frontier)
  - docs/benchmark-evolution.svg      (Chart 4: Optimization Journey 70725c61 -> e2242689)

Usage:
  python3 scripts/render_charts.py
"""
from __future__ import annotations

import html
import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SHOWCASE_PATH = ROOT / "bench" / "showcase-20261229.json"
UNIFIED_PATH = ROOT / "bench" / "unified-compare-20261227.json"

OUT_HERO = ROOT / "docs" / "hero-banner.svg"
OUT_STD = ROOT / "docs" / "benchmark-standard-long.svg"
OUT_REAL = ROOT / "docs" / "benchmark-real-code.svg"
OUT_PARETO = ROOT / "docs" / "benchmark-turbo-pareto.svg"
OUT_EVO = ROOT / "docs" / "benchmark-evolution.svg"

BG = "#FAF8F4"
PANEL_BG = "#FFFFFF"
BORDER = "#E5DED3"
GRID = "#E7E1D7"
TEXT = "#23211E"
SUBTEXT = "#645E56"
FONT = "Inter, -apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif"
MONO = "'SFMono-Regular', Menlo, Consolas, 'Liberation Mono', monospace"

COLORS = {
    "no_turbo": "#2F5485",      # Ceramic Indigo
    "turbo1_fast": "#B87D2B",   # Warm Ochre
    "turbo2_b6_p4": "#256D67",  # Pine Teal
    "turbo2_b3_p2": "#C45B3E",  # Terracotta
    "cold": "#2F5485",          # Cold first-read
    "warm": "#256D67",          # Warm re-read after settle
}


def nice_ceil(val: float, step: float) -> float:
    return math.ceil(val / step) * step


def esc(s: str) -> str:
    return html.escape(str(s), quote=True)


def _fmt_uniq_range(prompts: list[dict]) -> str:
    vals = [p["eight_gram_uniq"] for p in prompts if "eight_gram_uniq" in p]
    if not vals:
        return "N/A"
    return f"{min(vals):.3f}-{max(vals):.3f}"


def fmt1(v: float) -> str:
    return f"{math.floor(v * 10.0 + 0.5) / 10.0:.1f}"


def _norm_ladder(d: dict) -> dict:
    out = {}
    for k, v in d.items():
        nk = k[4:] if k.startswith("std-") else k
        out[nk] = v
    return out


def render_hero_banner() -> str:
    W, H = 1280, 640
    out = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="Maya Strix Halo + Dual RX 7900 XT Hero Banner">',
        "<defs>",
        '  <linearGradient id="bgGrad" x1="0" y1="0" x2="1" y2="1">',
        '    <stop offset="0%" stop-color="#FCFBF8"/>',
        '    <stop offset="55%" stop-color="#FAF7F1"/>',
        '    <stop offset="100%" stop-color="#F2ECE2"/>',
        "  </linearGradient>",
        '  <pattern id="dotGrid" width="24" height="24" patternUnits="userSpaceOnUse">',
        '    <circle cx="2" cy="2" r="1.05" fill="#DDD5C8" opacity="0.65"/>',
        "  </pattern>",
        '  <filter id="cardShadow" x="-4%" y="-4%" width="108%" height="112%">',
        '    <feDropShadow dx="0" dy="6" stdDeviation="10" flood-color="#23211E" flood-opacity="0.055"/>',
        "  </filter>",
        '  <marker id="arrowTeal" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">',
        '    <path d="M 1 1 L 9 5 L 1 9 z" fill="#256D67"/>',
        "  </marker>",
        "</defs>",
        "<style>",
        f"  text{{font-family:{FONT};}}",
        f"  .mono{{font-family:{MONO};}}",
        "  .pill{font-size:11.6px;font-weight:700;letter-spacing:0.8px;fill:#256D67;}",
        "  .h1{font-size:45px;font-weight:800;letter-spacing:-1.1px;fill:#1E1C1A;}",
        "  .h1-sub{font-size:41px;font-weight:700;letter-spacing:-0.9px;fill:#2F5485;}",
        "  .lead{font-size:15px;fill:#5A544C;font-weight:500;}",
        "  .sec{font-size:10.8px;font-weight:700;letter-spacing:1.0px;fill:#7D756A;}",
        "  .kpi-num{font-size:40px;font-weight:800;letter-spacing:-1.0px;}",
        "  .kpi-unit{font-size:16px;font-weight:700;}",
        "  .kpi-lbl{font-size:13.2px;font-weight:700;fill:#23211E;}",
        "  .kpi-sub{font-size:11.5px;fill:#645E56;}",
        "  .node-t{font-size:13px;font-weight:700;fill:#23211E;}",
        "  .node-s{font-size:10.8px;fill:#645E56;}",
        "  .foot{font-size:12.2px;fill:#645E56;}",
        "</style>",

        f'<rect width="{W}" height="{H}" fill="url(#bgGrad)"/>',
        f'<rect width="{W}" height="{H}" fill="url(#dotGrid)"/>',
        '<circle cx="1190" cy="70" r="240" fill="#256D67" opacity="0.045"/>',
        '<circle cx="80" cy="590" r="210" fill="#2F5485" opacity="0.045"/>',
        '<rect x="0" y="0" width="1280" height="6" fill="#256D67"/>',
        '<rect x="420" y="0" width="220" height="6" fill="#2F5485"/>',
        '<rect x="640" y="0" width="120" height="6" fill="#B87D2B"/>',

        # Left column: Badge + Title + Lead
        '<rect x="52" y="46" width="386" height="30" rx="15" fill="#E8F2F0" stroke="#BBD8D4" stroke-width="1"/>',
        '<text x="68" y="65" class="pill">ROCM 10.2.0  ·  PROJECT MAYA  ·  EXL3 2.5 BPW</text>',

        '<text x="52" y="130" class="h1">Maya Strix Halo</text>',
        '<text x="52" y="179" class="h1-sub">+ Dual RX 7900 XT</text>',
        '<text x="52" y="213" class="lead">DeepSeek-V4.1-Flash-1214 (512K) on 128 GB Mini-PC + 2× OCuLink eGPUs</text>',
        '<text x="52" y="236" class="lead">Reproducible tuning recipe, dual-corpus benchmarks &amp; RDNA3 engine fork</text>',

        # Left column: Architecture topology card
        '<g filter="url(#cardShadow)">',
        f'  <rect x="52" y="268" width="586" height="296" rx="16" fill="{PANEL_BG}" stroke="{BORDER}" stroke-width="1.2"/>',
        "</g>",
        '<text x="74" y="298" class="sec">HETEROGENEOUS 3-GPU TOPOLOGY (ZERO SWAP · 128 GB UMA)</text>',

        # Host Box (FAEX1 + 8060S)
        '<rect x="74" y="316" width="260" height="166" rx="12" fill="#F6F3EC" stroke="#D8CFC1" stroke-width="1.2"/>',
        '<text x="90" y="340" class="node-t">FEVM FAEX1 Mini-PC</text>',
        '<text x="90" y="358" class="node-s">Ryzen AI Max+ 395 · 16C/32T</text>',
        '<text x="90" y="374" class="node-s">128 GB LPDDR5x (~229 GB/s)</text>',
        # Nested 8060S Helper Pool
        '<rect x="88" y="388" width="232" height="80" rx="9" fill="#E9F3F1" stroke="#B7D6D1" stroke-width="1.1"/>',
        '<text x="102" y="410" font-size="12.8" font-weight="700" fill="#1F5B56">Radeon 8060S (gfx1151)</text>',
        '<text x="102" y="428" class="node-s">110 GB Resident Helper Pool</text>',
        '<text x="102" y="446" class="node-s">~9,853 Experts · 96.5% Off-VRAM</text>',

        # NVMe pill under Host
        '<rect x="74" y="496" width="260" height="48" rx="10" fill="#FBF6EE" stroke="#E4D3B7" stroke-width="1.1"/>',
        '<text x="90" y="517" font-size="12.8" font-weight="700" fill="#8C5D1B">1 TB PC SN740 NVMe (PCIe 4.0)</text>',
        '<text x="90" y="534" class="node-s">361 GB Pack · 1 MiB Sliced Async Read</text>',

        # Two OCuLink links
        '<line x1="336" y1="364" x2="404" y2="364" stroke="#256D67" stroke-width="2.4" marker-end="url(#arrowTeal)"/>',
        '<text x="369" y="354" text-anchor="middle" font-size="10.2" font-weight="700" fill="#256D67">OCuLink</text>',
        '<text x="369" y="379" text-anchor="middle" font-size="9.5" fill="#645E56">PCIe 4×4</text>',

        '<line x1="336" y1="456" x2="404" y2="456" stroke="#256D67" stroke-width="2.4" marker-end="url(#arrowTeal)"/>',
        '<text x="369" y="446" text-anchor="middle" font-size="10.2" font-weight="700" fill="#256D67">OCuLink</text>',
        '<text x="369" y="471" text-anchor="middle" font-size="9.5" fill="#645E56">PCIe 4×4</text>',

        # GPU 0 Box
        '<rect x="410" y="316" width="206" height="100" rx="12" fill="#EEF3F9" stroke="#C0D0E4" stroke-width="1.2"/>',
        '<text x="426" y="340" font-size="13" font-weight="700" fill="#23436E">GPU 0 · RX 7900 XT</text>',
        '<text x="426" y="359" class="node-s">20 GB VRAM · gfx1100 TP2</text>',
        '<text x="426" y="376" class="node-s">Vastarmor + Minisforum DEG1</text>',
        '<text x="426" y="397" font-size="10.6" font-weight="700" fill="#2F5485">~1,240 Hot Experts · -60 mV</text>',

        # GPU 1 Box
        '<rect x="410" y="430" width="206" height="114" rx="12" fill="#EEF3F9" stroke="#C0D0E4" stroke-width="1.2"/>',
        '<text x="426" y="454" font-size="13" font-weight="700" fill="#23436E">GPU 1 · RX 7900 XT</text>',
        '<text x="426" y="473" class="node-s">20 GB VRAM · gfx1100 TP2</text>',
        '<text x="426" y="490" class="node-s">Sapphire + ADT-K43SG</text>',
        '<text x="426" y="510" font-size="10.6" font-weight="700" fill="#2F5485">~1,240 Hot Experts · -60 mV</text>',
        '<text x="426" y="528" font-size="10.2" fill="#645E56">CHUNK_ALIAS: +632 MiB/GPU</text>',

        # Right column: 2x2 Editorial KPI Cards (wider 278px each)
        '<g filter="url(#cardShadow)">',
        f'  <rect x="658" y="48" width="278" height="246" rx="16" fill="{PANEL_BG}" stroke="{BORDER}" stroke-width="1.2"/>',
        f'  <rect x="952" y="48" width="278" height="246" rx="16" fill="{PANEL_BG}" stroke="{BORDER}" stroke-width="1.2"/>',
        f'  <rect x="658" y="310" width="278" height="254" rx="16" fill="{PANEL_BG}" stroke="{BORDER}" stroke-width="1.2"/>',
        f'  <rect x="952" y="310" width="278" height="254" rx="16" fill="{PANEL_BG}" stroke="{BORDER}" stroke-width="1.2"/>',
        "</g>",

        # Card 1: 120K Prefill
        '<rect x="680" y="70" width="44" height="5" rx="2.5" fill="#256D67"/>',
        '<text x="680" y="98" class="sec">120K LONG-CONTEXT PREFILL</text>',
        '<text x="680" y="156" class="kpi-num" fill="#256D67">1,724</text>',
        '<text x="794" y="156" class="kpi-unit" fill="#256D67">tok/s</text>',
        '<text x="680" y="188" class="kpi-lbl">Standard Corpus (Warm, No Turbo)</text>',
        '<text x="680" y="213" class="kpi-sub">1,522 tok/s on 120K Real Codebase</text>',
        '<text x="680" y="233" class="kpi-sub">Streaming 32,795 experts (107 GB)</text>',
        '<rect x="680" y="250" width="174" height="24" rx="6" fill="#E8F2F0"/>',
        '<text x="691" y="266" font-size="11" font-weight="700" fill="#256D67">reused=0 · full cold re-read</text>',

        # Card 2: 60K/120K Decode
        '<rect x="974" y="70" width="44" height="5" rx="2.5" fill="#2F5485"/>',
        '<text x="974" y="98" class="sec">LONG-CONTEXT DECODE &amp; RECALL</text>',
        '<text x="974" y="156" class="kpi-num" fill="#2F5485">107.3</text>',
        '<text x="1088" y="156" class="kpi-unit" fill="#2F5485">tok/s</text>',
        '<text x="974" y="188" class="kpi-lbl">60K Cold Decode (104.5 at 120K)</text>',
        '<text x="974" y="213" class="kpi-sub">85.9 tok/s on 120K Real Codebase</text>',
        '<text x="974" y="233" class="kpi-sub">DSpark speculative decode (conf 0.35)</text>',
        '<rect x="974" y="250" width="192" height="24" rx="6" fill="#EEF3F9"/>',
        '<text x="985" y="266" font-size="11" font-weight="700" fill="#2F5485">50 / 50 (100%) 5-Needle Recall</text>',

        # Card 3: Turbo 2.0
        '<rect x="680" y="332" width="44" height="5" rx="2.5" fill="#C45B3E"/>',
        '<text x="680" y="360" class="sec">TURBO 2.0 PARETO FRONTIER</text>',
        '<text x="680" y="418" class="kpi-num" fill="#256D67">+12.9%</text>',
        '<text x="680" y="448" class="kpi-lbl">Balanced b6_p4 (66.6 tok/s avg)</text>',
        '<text x="680" y="471" class="kpi-sub">ΔPPL +0.030% · Top-1 97.4% · KL 0.0040</text>',
        '<line x1="680" y1="490" x2="914" y2="490" stroke="#EAE4DA" stroke-width="1"/>',
        '<text x="680" y="514" font-size="14.2" font-weight="800" fill="#C45B3E">b3_p2 Max: +25.4% (74.0 tok/s)</text>',
        '<text x="680" y="536" class="kpi-sub">+37.8% zh_reason · KL 0.0147 (4,347 tok)</text>',

        # Card 4: Lossless Engineering & Upstream
        '<rect x="974" y="332" width="44" height="5" rx="2.5" fill="#B87D2B"/>',
        '<text x="974" y="360" class="sec">LOSSLESS KERNELS &amp; UPSTREAM</text>',
        '<text x="974" y="418" class="kpi-num" fill="#B87D2B">-39.2%</text>',
        '<text x="974" y="448" class="kpi-lbl">Short Follow-up Latency vs Stock</text>',
        '<text x="974" y="471" class="kpi-sub">+15.6% 20K Prefill · +35.7% 60K Decode</text>',
        '<line x1="974" y1="490" x2="1208" y2="490" stroke="#EAE4DA" stroke-width="1"/>',
        '<text x="974" y="514" font-size="13.8" font-weight="800" fill="#23211E">6 Upstream PRs · #2078 Merged</text>',
        '<text x="974" y="536" class="kpi-sub">CHUNK_ALIAS · READ_SLICE · SHORT_MARK</text>',

        # Bottom footer bar
        f'<line x1="52" y1="592" x2="{W - 52}" y2="592" stroke="#DCD4C7" stroke-width="1"/>',
        '<text x="52" y="617" class="foot mono">github.com/zyYuc/maya-strix-halo-dual-7900xt</text>',
        f'<text x="{W - 52}" y="617" text-anchor="end" class="foot">Engine Fork: zyYuc/project-maya@strix-halo-xt (e2242689) · Ubuntu 26.04 · Kernel 7.0 · MIT</text>',
        "</svg>",
    ]
    return "\n".join(out)


def render_context_ladder(
    data: dict,
    *,
    title: str,
    subtitle_corpus: str,
    aria_label: str,
    ladder_key: str,
    prompts_key: str,
    settle_key: str,
    footnote_extra: str,
    ref_line_note: str = "",
) -> str:
    W, H = 1160, 840
    meta = data["meta"]
    ladder_nt = _norm_ladder(data[ladder_key])
    prompts = data.get(prompts_key, [])
    tags = ["5k", "8k", "20k", "60k", "120k"]
    x_tokens = [ladder_nt[t]["actual_tokens"] for t in tags]
    log_min = math.log2(min(x_tokens) * 0.78)
    log_max = math.log2(max(x_tokens) * 1.30)

    left, right = 94, 1072

    def sx(tok: float) -> float:
        return left + (math.log2(tok) - log_min) / (log_max - log_min) * (right - left)

    p1_top, p1_bot = 172, 390
    pf_cold = [ladder_nt[t]["cold"]["prefill_tps"] for t in tags]
    pf_warm = [ladder_nt[t]["warm"]["prefill_tps"] for t in tags]
    disk_cold = [ladder_nt[t]["cold"].get("disk_gb") for t in tags]
    disk_warm = [ladder_nt[t]["warm"].get("disk_gb") for t in tags]
    pf_max = nice_ceil(max(pf_cold + pf_warm) * 1.24, 250)

    def sy1(v: float) -> float:
        return p1_bot - (v / pf_max) * (p1_bot - p1_top)

    p2_top, p2_bot = 504, 728
    dec_cold = [ladder_nt[t]["cold"]["decode_tps"] for t in tags]
    dec_warm = [ladder_nt[t]["warm"]["decode_tps"] for t in tags]
    mpr_cold = [ladder_nt[t]["cold"].get("ms_per_round") for t in tags]
    mpr_warm = [ladder_nt[t]["warm"].get("ms_per_round") for t in tags]
    dec_max = nice_ceil(max(dec_cold + dec_warm) * 1.26, 20)

    def sy2(v: float) -> float:
        return p2_bot - (v / dec_max) * (p2_bot - p2_top)

    nt_cold_ok = sum(1 for t in tags if ladder_nt[t]["cold"]["needle"]["hits"] == 5)
    nt_warm_ok = sum(1 for t in tags if ladder_nt[t]["warm"]["needle"]["hits"] == 5)
    settle_s = meta.get(settle_key, meta.get("settle_wait_s", 20))
    u_range = _fmt_uniq_range(prompts)

    out = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" role="img" aria-label="{esc(aria_label)}">',
        "<style>",
        f"text{{font-family:{FONT};}}",
        f".title{{font-size:23px;font-weight:800;letter-spacing:-0.4px;fill:{TEXT};}}",
        f".sub{{font-size:12.6px;fill:{SUBTEXT};}}",
        f".panel{{font-size:15.5px;font-weight:700;fill:{TEXT};}}",
        f".tick{{font-size:12px;fill:{SUBTEXT};}}",
        f".legend{{font-size:12.2px;fill:{TEXT};font-weight:500;}}",
        ".val{font-size:12.0px;font-weight:800;}",
        f".val-sub{{font-size:10.0px;fill:{SUBTEXT};}}",
        f".grid{{stroke:{GRID};stroke-width:1;stroke-dasharray:3 4;}}",
        ".axis{stroke:#C9C0B4;stroke-width:1.2;}",
        "</style>",
        f'<rect width="{W}" height="{H}" rx="14" fill="{BG}" stroke="{BORDER}" stroke-width="1.2"/>',
        f'<text x="44" y="45" class="title">{esc(title)}</text>',
        f'<text x="44" y="70" class="sub">FEVM FAEX1 (Ryzen AI Max+ 395, 128 GB) + 2× RX 7900 XT 20 GB (OCuLink) + 8060S Helper Pool · ROCm {esc(meta["rocm"])} · EXL3 2.5 bpw · thinking off · temp=0</text>',
        f'<text x="44" y="92" class="sub">{esc(subtitle_corpus)} (8-gram uniq {esc(u_range)}) · 5-Needle Recall: Cold {nt_cold_ok}/5 · Warm {nt_warm_ok}/5 (100%) · No-Turbo Lossless Baseline (reused=0)</text>',

        f'<rect x="34" y="114" width="{W - 68}" height="310" rx="12" fill="{PANEL_BG}" stroke="{BORDER}" stroke-width="1"/>',
        '<text x="54" y="143" class="panel">Prefill Throughput (tok/s, higher is better · NVMe disk read GB)</text>',
        f'<line x1="650" y1="138" x2="682" y2="138" stroke="{COLORS["cold"]}" stroke-width="2.8"/>',
        '<text x="690" y="142" class="legend">Cold (post drop_caches)</text>',
        f'<line x1="862" y1="138" x2="894" y2="138" stroke="{COLORS["warm"]}" stroke-width="2.8" stroke-dasharray="7 4"/>',
        f'<text x="902" y="142" class="legend">Warm ({settle_s}s idle settle, cold=1)</text>',
    ]

    pf_step = 250 if pf_max <= 1500 else 500
    y = 0.0
    while y <= pf_max + 1e-6:
        yy = sy1(y)
        out.append(f'<line class="grid" x1="{left}" y1="{yy:.1f}" x2="{right}" y2="{yy:.1f}"/>')
        out.append(f'<text class="tick" x="{left - 10}" y="{yy + 4:.1f}" text-anchor="end">{int(y)}</text>')
        y += pf_step
    out.append(f'<line class="axis" x1="{left}" y1="{p1_bot}" x2="{right}" y2="{p1_bot}"/>')

    for t, tok in zip(tags, x_tokens):
        xx = sx(tok)
        out.append(f'<line class="grid" x1="{xx:.1f}" y1="{p1_top}" x2="{xx:.1f}" y2="{p1_bot}"/>')
        out.append(f'<text class="tick" x="{xx:.1f}" y="{p1_bot + 19}" text-anchor="middle">{t.upper()}</text>')

    d_cold = " ".join(f"{'M' if i == 0 else 'L'}{sx(tok):.1f} {sy1(v):.1f}" for i, (tok, v) in enumerate(zip(x_tokens, pf_cold)))
    d_warm = " ".join(f"{'M' if i == 0 else 'L'}{sx(tok):.1f} {sy1(v):.1f}" for i, (tok, v) in enumerate(zip(x_tokens, pf_warm)))
    out.append(f'<path d="{d_cold}" fill="none" stroke="{COLORS["cold"]}" stroke-width="2.8"/>')
    out.append(f'<path d="{d_warm}" fill="none" stroke="{COLORS["warm"]}" stroke-width="2.8" stroke-dasharray="7 4"/>')

    for t, tok, vc, vw, dc, dw in zip(tags, x_tokens, pf_cold, pf_warm, disk_cold, disk_warm):
        xx = sx(tok)
        yc, yw = sy1(vc), sy1(vw)
        out.append(f'<circle cx="{xx:.1f}" cy="{yc:.1f}" r="4.8" fill="{COLORS["cold"]}" stroke="#fff" stroke-width="1.4"/>')
        out.append(f'<circle cx="{xx:.1f}" cy="{yw:.1f}" r="4.8" fill="{COLORS["warm"]}" stroke="#fff" stroke-width="1.4"/>')
        dc_s = f" · {dc:.0f} GB" if dc is not None else ""
        dw_s = f" · {dw:.0f} GB" if dw is not None else ""
        if vw >= vc:
            top_v, top_sub, top_col, top_y = vw, f"W{dw_s}", COLORS["warm"], yw
            bot_v, bot_sub, bot_col, bot_y = vc, f"C{dc_s}", COLORS["cold"], yc
        else:
            top_v, top_sub, top_col, top_y = vc, f"C{dc_s}", COLORS["cold"], yc
            bot_v, bot_sub, bot_col, bot_y = vw, f"W{dw_s}", COLORS["warm"], yw
        y_top_lbl = max(p1_top - 4, top_y - 23)
        y_bot_lbl = min(p1_bot - 14, max(bot_y + 18, y_top_lbl + 48))
        out.append(f'<text class="val" x="{xx:.1f}" y="{y_top_lbl:.1f}" text-anchor="middle" fill="{top_col}" paint-order="stroke" stroke="#fff" stroke-width="3.5">{top_v:.0f}</text>')
        out.append(f'<text class="val-sub" x="{xx:.1f}" y="{y_top_lbl + 12:.1f}" text-anchor="middle" paint-order="stroke" stroke="#fff" stroke-width="3">{esc(top_sub)}</text>')
        out.append(f'<text class="val" x="{xx:.1f}" y="{y_bot_lbl:.1f}" text-anchor="middle" fill="{bot_col}" paint-order="stroke" stroke="#fff" stroke-width="3.5">{bot_v:.0f}</text>')
        out.append(f'<text class="val-sub" x="{xx:.1f}" y="{y_bot_lbl + 12:.1f}" text-anchor="middle" paint-order="stroke" stroke="#fff" stroke-width="3">{esc(bot_sub)}</text>')

    out.extend([
        f'<rect x="34" y="442" width="{W - 68}" height="332" rx="12" fill="{PANEL_BG}" stroke="{BORDER}" stroke-width="1"/>',
        '<text x="54" y="471" class="panel">Decode Throughput (tok/s, 256 tokens · ms/round)</text>',
        f'<line x1="650" y1="466" x2="682" y2="466" stroke="{COLORS["cold"]}" stroke-width="2.8"/>',
        '<text x="690" y="470" class="legend">Cold (first pass)</text>',
        f'<line x1="862" y1="466" x2="894" y2="466" stroke="{COLORS["warm"]}" stroke-width="2.8" stroke-dasharray="7 4"/>',
        f'<text x="902" y="470" class="legend">Warm (post {settle_s}s settle)</text>',
    ])

    dec_step = 20 if dec_max <= 160 else 40
    y = 0.0
    while y <= dec_max + 1e-6:
        yy = sy2(y)
        out.append(f'<line class="grid" x1="{left}" y1="{yy:.1f}" x2="{right}" y2="{yy:.1f}"/>')
        out.append(f'<text class="tick" x="{left - 10}" y="{yy + 4:.1f}" text-anchor="end">{int(y)}</text>')
        y += dec_step
    out.append(f'<line class="axis" x1="{left}" y1="{p2_bot}" x2="{right}" y2="{p2_bot}"/>')

    for t, tok in zip(tags, x_tokens):
        xx = sx(tok)
        out.append(f'<line class="grid" x1="{xx:.1f}" y1="{p2_top}" x2="{xx:.1f}" y2="{p2_bot}"/>')
        out.append(f'<text class="tick" x="{xx:.1f}" y="{p2_bot + 20}" text-anchor="middle">{t.upper()}</text>')

    if ref_line_note:
        out.append(f'<text class="val-sub" x="54" y="492">{esc(ref_line_note)}</text>')

    dc_path = " ".join(f"{'M' if i == 0 else 'L'}{sx(tok):.1f} {sy2(v):.1f}" for i, (tok, v) in enumerate(zip(x_tokens, dec_cold)))
    dw_path = " ".join(f"{'M' if i == 0 else 'L'}{sx(tok):.1f} {sy2(v):.1f}" for i, (tok, v) in enumerate(zip(x_tokens, dec_warm)))
    out.append(f'<path d="{dc_path}" fill="none" stroke="{COLORS["cold"]}" stroke-width="2.8"/>')
    out.append(f'<path d="{dw_path}" fill="none" stroke="{COLORS["warm"]}" stroke-width="2.8" stroke-dasharray="7 4"/>')

    for t, tok, vc, vw, mc, mw in zip(tags, x_tokens, dec_cold, dec_warm, mpr_cold, mpr_warm):
        xx = sx(tok)
        yc, yw = sy2(vc), sy2(vw)
        out.append(f'<circle cx="{xx:.1f}" cy="{yc:.1f}" r="4.8" fill="{COLORS["cold"]}" stroke="#fff" stroke-width="1.4"/>')
        out.append(f'<circle cx="{xx:.1f}" cy="{yw:.1f}" r="4.8" fill="{COLORS["warm"]}" stroke="#fff" stroke-width="1.4"/>')
        mc_s = f" · {mc:.1f} ms" if mc is not None else ""
        mw_s = f" · {mw:.1f} ms" if mw is not None else ""
        if vw >= vc:
            top_v, top_sub, top_col, top_y = vw, f"W{mw_s}", COLORS["warm"], yw
            bot_v, bot_sub, bot_col, bot_y = vc, f"C{mc_s}", COLORS["cold"], yc
        else:
            top_v, top_sub, top_col, top_y = vc, f"C{mc_s}", COLORS["cold"], yc
            bot_v, bot_sub, bot_col, bot_y = vw, f"W{mw_s}", COLORS["warm"], yw
        y_top_lbl = max(p2_top - 4, top_y - 23)
        y_bot_lbl = min(p2_bot - 14, max(bot_y + 18, y_top_lbl + 48))
        out.append(f'<text class="val" x="{xx:.1f}" y="{y_top_lbl:.1f}" text-anchor="middle" fill="{top_col}" paint-order="stroke" stroke="#fff" stroke-width="3.5">{top_v:.1f}</text>')
        out.append(f'<text class="val-sub" x="{xx:.1f}" y="{y_top_lbl + 12:.1f}" text-anchor="middle" paint-order="stroke" stroke="#fff" stroke-width="3">{esc(top_sub)}</text>')
        out.append(f'<text class="val" x="{xx:.1f}" y="{y_bot_lbl:.1f}" text-anchor="middle" fill="{bot_col}" paint-order="stroke" stroke="#fff" stroke-width="3.5">{bot_v:.1f}</text>')
        out.append(f'<text class="val-sub" x="{xx:.1f}" y="{y_bot_lbl + 12:.1f}" text-anchor="middle" paint-order="stroke" stroke="#fff" stroke-width="3">{esc(bot_sub)}</text>')

    out.append(f'<text x="44" y="{H - 36}" class="sub">Note: Log2 X-axis. Cold = first prefill after drop_caches; Warm = full re-read (cold=1, reused=0, zero KV cache reuse) after {settle_s}s idle expert settle (DS4_SETTLE_POOL).</text>')
    out.append(f'<text x="44" y="{H - 15}" class="sub">{esc(footnote_extra)}</text>')
    out.append("</svg>")
    return "\n".join(out)


def render_turbo_pareto(data: dict) -> str:
    W, H = 1160, 556
    meta = data["meta"]
    arms = data["arms"]
    ppl = data["ppl"]

    order = [
        ("no_turbo", "No Turbo", COLORS["no_turbo"]),
        ("turbo1_fast", "Turbo 1.0", COLORS["turbo1_fast"]),
        ("turbo2_b6_p4", "Turbo 2 Balanced", COLORS["turbo2_b6_p4"]),
        ("turbo2_b3_p2", "Turbo 2 Max", COLORS["turbo2_b3_p2"]),
    ]

    cats = [
        ("3-Domain Avg", lambda k: arms[k]["weighted"]["tps"]),
        ("General (all6)", lambda k: arms[k]["domains"]["all6"]["decode_tps"]),
        ("Code (code_gen)", lambda k: arms[k]["domains"]["code_gen"]["decode_tps"]),
        ("ZH Reasoning", lambda k: arms[k]["domains"]["zh_reason"]["decode_tps"]),
    ]
    l_left, l_right, l_top, l_bot = 74, 622, 174, 444
    max_bar = nice_ceil(max(fn(k) for _, fn in cats for k, _, _ in order) * 1.18, 20)

    def sy_b(v: float) -> float:
        return l_bot - (v / max_bar) * (l_bot - l_top)

    out = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" role="img" aria-label="Turbo speed vs quality Pareto frontier">',
        "<style>",
        f"text{{font-family:{FONT};}}",
        f".title{{font-size:22.5px;font-weight:800;letter-spacing:-0.4px;fill:{TEXT};}}",
        f".sub{{font-size:12.6px;fill:{SUBTEXT};}}",
        f".panel{{font-size:15.2px;font-weight:700;fill:{TEXT};}}",
        f".tick{{font-size:11.6px;fill:{SUBTEXT};}}",
        ".val{font-size:10.8px;font-weight:800;}",
        f".legend{{font-size:11.8px;fill:{TEXT};font-weight:500;}}",
        f".grid{{stroke:{GRID};stroke-width:1;stroke-dasharray:3 4;}}",
        ".axis{stroke:#C9C0B4;stroke-width:1.2;}",
        "</style>",
        f'<rect width="{W}" height="{H}" rx="14" fill="{BG}" stroke="{BORDER}" stroke-width="1.2"/>',
        f'<text x="40" y="42" class="title">Turbo Mode Pareto Frontier: Decode Speed vs Quality Loss (ROCm {esc(meta["rocm"])})</text>',
        '<text x="40" y="66" class="sub">Left: 3-domain 512-token decode throughput (higher is better) · Right: 4-domain 4,347-token Mean KL divergence vs weighted tok/s (top-left is better)</text>',

        f'<rect x="28" y="88" width="612" height="418" rx="12" fill="{PANEL_BG}" stroke="{BORDER}" stroke-width="1"/>',
        '<text x="48" y="116" class="panel">3-Domain Decode Throughput (tok/s, 512 tokens · T=0)</text>',
    ]

    lx = 48
    leg_offsets = [108, 114, 154, 130]
    for (k, lbl, col), w_off in zip(order, leg_offsets):
        out.append(f'<rect x="{lx}" y="130" width="12" height="12" rx="3" fill="{col}"/>')
        out.append(f'<text x="{lx + 17}" y="140" class="legend">{esc(lbl)}</text>')
        lx += w_off

    step_b = 20 if max_bar <= 140 else 40
    y = 0.0
    while y <= max_bar + 1e-6:
        yy = sy_b(y)
        out.append(f'<line class="grid" x1="{l_left}" y1="{yy:.1f}" x2="{l_right}" y2="{yy:.1f}"/>')
        out.append(f'<text class="tick" x="{l_left - 8}" y="{yy + 4:.1f}" text-anchor="end">{int(y)}</text>')
        y += step_b
    out.append(f'<line class="axis" x1="{l_left}" y1="{l_bot}" x2="{l_right}" y2="{l_bot}"/>')

    group_w = (l_right - l_left) / len(cats)
    bar_w = 24.0
    gap = 5.0
    total_bw = len(order) * bar_w + (len(order) - 1) * gap
    for ci, (cname, fn) in enumerate(cats):
        gx = l_left + ci * group_w + (group_w - total_bw) / 2.0
        for bi, (k, _, col) in enumerate(order):
            v = fn(k)
            bx = gx + bi * (bar_w + gap)
            by = sy_b(v)
            bh = l_bot - by
            out.append(f'<rect x="{bx:.1f}" y="{by:.1f}" width="{bar_w:.1f}" height="{bh:.1f}" rx="3" fill="{col}"/>')
            out.append(f'<text class="val" x="{bx + bar_w / 2:.1f}" y="{by - 5:.1f}" text-anchor="middle" fill="{col}">{fmt1(v)}</text>')
        cx = l_left + (ci + 0.5) * group_w
        out.append(f'<text class="tick" x="{cx:.1f}" y="{l_bot + 19}" text-anchor="middle">{esc(cname)}</text>')
        base_v = fn("no_turbo")
        b6_pct = (fn("turbo2_b6_p4") - base_v) / base_v * 100.0
        b3_pct = (fn("turbo2_b3_p2") - base_v) / base_v * 100.0
        out.append(f'<text x="{cx:.1f}" y="{l_bot + 36}" text-anchor="middle" font-size="10.2" font-weight="700" fill="{COLORS["turbo2_b6_p4"]}">b6_p4 {b6_pct:+.1f}%</text>')
        out.append(f'<text x="{cx:.1f}" y="{l_bot + 50}" text-anchor="middle" font-size="10.2" font-weight="700" fill="{COLORS["turbo2_b3_p2"]}">b3_p2 {b3_pct:+.1f}%</text>')

    r_left, r_right, r_top, r_bot = 716, 1094, 158, 434
    out.extend([
        f'<rect x="658" y="88" width="474" height="418" rx="12" fill="{PANEL_BG}" stroke="{BORDER}" stroke-width="1"/>',
        '<text x="678" y="116" class="panel">Decode Speed vs Distribution Shift (Mean KL)</text>',
        '<text x="678" y="136" class="sub">Top-left is optimal: faster (up) &amp; closer to lossless (left)</text>',
    ])

    kls = [ppl[k]["mean_kl"] for k, _, _ in order]
    tps_vals = [arms[k]["weighted"]["tps"] for k, _, _ in order]
    kl_max = max(0.02, math.ceil(max(kls) * 1.30 / 0.005) * 0.005)
    tp_min = math.floor((min(tps_vals) - 4) / 5) * 5
    tp_max = math.ceil((max(tps_vals) + 6) / 5) * 5

    def sx_p(kl: float) -> float:
        return r_left + (kl / kl_max) * (r_right - r_left)

    def sy_p(tp: float) -> float:
        return r_bot - ((tp - tp_min) / (tp_max - tp_min)) * (r_bot - r_top)

    n_x = 4
    for i in range(n_x + 1):
        kv = kl_max * i / n_x
        xx = sx_p(kv)
        out.append(f'<line class="grid" x1="{xx:.1f}" y1="{r_top}" x2="{xx:.1f}" y2="{r_bot}"/>')
        out.append(f'<text class="tick" x="{xx:.1f}" y="{r_bot + 18}" text-anchor="middle">{kv:.3f}</text>')
    y_tp = tp_min
    while y_tp <= tp_max + 1e-6:
        yy = sy_p(y_tp)
        out.append(f'<line class="grid" x1="{r_left}" y1="{yy:.1f}" x2="{r_right}" y2="{yy:.1f}"/>')
        out.append(f'<text class="tick" x="{r_left - 8}" y="{yy + 4:.1f}" text-anchor="end">{int(y_tp)}</text>')
        y_tp += 5
    out.append(f'<line class="axis" x1="{r_left}" y1="{r_bot}" x2="{r_right}" y2="{r_bot}"/>')
    out.append(f'<line class="axis" x1="{r_left}" y1="{r_top}" x2="{r_left}" y2="{r_bot}"/>')
    out.append(f'<text class="tick" x="{(r_left + r_right) / 2:.1f}" y="{r_bot + 38}" text-anchor="middle">Mean KL Divergence (lower is cleaner · 0 = lossless)</text>')

    front = ["no_turbo", "turbo2_b6_p4", "turbo2_b3_p2"]
    fd = " ".join(f"{'M' if i == 0 else 'L'}{sx_p(ppl[k]['mean_kl']):.1f} {sy_p(arms[k]['weighted']['tps']):.1f}" for i, k in enumerate(front))
    out.append(f'<path d="{fd}" fill="none" stroke="{COLORS["turbo2_b6_p4"]}" stroke-width="2.0" stroke-dasharray="5 4" opacity="0.75"/>')

    for k, lbl, col in order:
        kl = ppl[k]["mean_kl"]
        dp = ppl[k]["delta_ppl_pct"]
        t1 = ppl[k]["top1_match_pct"]
        tp = arms[k]["weighted"]["tps"]
        px, py = sx_p(kl), sy_p(tp)
        r = 8.5 if k == "turbo2_b6_p4" else 6.8
        out.append(f'<circle cx="{px:.1f}" cy="{py:.1f}" r="{r}" fill="{col}" stroke="#FFFFFF" stroke-width="2"/>')
        if k == "no_turbo":
            ax, ay, anc = px + 14, py + 4, "start"
            title_lbl = f"{lbl} ({fmt1(tp)} t/s)"
        elif k == "turbo2_b6_p4":
            ax, ay, anc = r_left + 14, py - 74, "start"
            title_lbl = f"★ {lbl} ({fmt1(tp)} t/s · Default)"
            out.append(f'<line x1="{px:.1f}" y1="{py - 10:.1f}" x2="{px + 2:.1f}" y2="{ay + 20:.1f}" stroke="{col}" stroke-width="1.1" opacity="0.7"/>')
        elif k == "turbo2_b3_p2":
            ax, ay, anc = r_right - 4, py - 24, "end"
            title_lbl = f"{lbl} ({fmt1(tp)} t/s)"
        else:
            ax, ay, anc = r_right - 4, py + 40, "end"
            title_lbl = f"{lbl} ({fmt1(tp)} t/s)"
            out.append(f'<line x1="{px:.1f}" y1="{py + 9:.1f}" x2="{px:.1f}" y2="{ay - 14:.1f}" stroke="{col}" stroke-width="1.1" opacity="0.7"/>')
        out.append(f'<text x="{ax:.1f}" y="{ay:.1f}" text-anchor="{anc}" font-size="11.4" font-weight="800" fill="{col}" paint-order="stroke" stroke="#FFFFFF" stroke-width="4">{esc(title_lbl)}</text>')
        out.append(f'<text x="{ax:.1f}" y="{ay + 15:.1f}" text-anchor="{anc}" font-size="10.0" fill="{SUBTEXT}" paint-order="stroke" stroke="#FFFFFF" stroke-width="3.5">ΔPPL {dp:+.3f}% · Top1 {fmt1(t1)}% · KL {kl:.4f}</text>')

    f7 = data.get("prefill_fast7_quality", {}).get("fast7") or {}
    if f7:
        ratio = 0.199185 / f7["mean_kl"] if f7.get("mean_kl") else 0.0
        out.append(
            f'<text x="40" y="{H - 20}" class="sub">Prefill Quality Note: Active FAST7 subset measures Mean KL {f7["mean_kl"]:.4f} (ΔPPL {f7["delta_ppl_pct"]:+.3f}%, Top1 {f7["top1_match_pct"]:.1f}%), '
            f'{ratio:.1f}× lower shift than full DS4_PROMPT_FAST=1 (KL 0.1992, ΔPPL +1.766%).</text>'
        )
    out.append("</svg>")
    return "\n".join(out)


def render_evolution(unified: dict) -> str:
    W, H = 1160, 560
    e2e_rows = [
        ("Follow-up +89 tok", "+64.3%", "951 → 579 ms (-39.2% time)", 64.3, COLORS["turbo2_b6_p4"]),
        ("60K Warm Decode", "+36.6%", "69.8 → 95.4 tok/s", 36.6, COLORS["no_turbo"]),
        ("60K Cold Decode", "+35.7%", "62.7 → 85.1 tok/s", 35.7, COLORS["no_turbo"]),
        ("20K Cold Prefill", "+15.6%", "963 → 1,113 tok/s", 15.6, COLORS["turbo2_b6_p4"]),
        ("4K Cold Prefill", "+12.9%", "402 → 454 tok/s", 12.9, COLORS["turbo2_b6_p4"]),
        ("60K Cold Prefill", "+11.2%", "1,344 → 1,494 t/s (-12.7 GB)", 11.2, COLORS["turbo2_b6_p4"]),
        ("20K Warm Prefill", "+10.9%", "1,017 → 1,128 tok/s", 10.9, COLORS["turbo2_b6_p4"]),
    ]

    iso_rows = [
        ("DS4_PROMPT_CPU_LIGHT=4", "PR #2204 · 56-304 tok follow-up", "-23.5% time", 23.5, COLORS["turbo2_b6_p4"]),
        ("DS4_SHORT_MARK=1", "PR #2365 · 2-7 tok 4K restore (KL=0)", "-21.9% time", 21.9, COLORS["turbo2_b6_p4"]),
        ("Turbo 2.0 b6_p4", "3-domain decode (KL 0.0040)", "+12.9% tok/s", 12.9, COLORS["turbo2_b3_p2"]),
        ("DS4_READ_SLICE=1", "PR #2364 · 8K warm prefill (KL=0)", "-10.6% time", 10.6, COLORS["no_turbo"]),
        ("V2 RDNA3 Kernels", "PR #2211 · 60K cold prefill", "-5.9% time", 5.9, COLORS["no_turbo"]),
        ("FAST7 Prefill Subset", "20K cold prefill (KL 0.0063)", "-4.2% time", 4.2, COLORS["turbo1_fast"]),
        ("DS4_CHUNK_ALIAS=1", "e2242689 · 8K/20K/60K cold (KL=0)", "-2.8% / 632M", 2.8, COLORS["turbo2_b6_p4"]),
    ]

    out = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" role="img" aria-label="Optimization Journey and Verified Gains">',
        "<style>",
        f"text{{font-family:{FONT};}}",
        f".title{{font-size:22.5px;font-weight:800;letter-spacing:-0.4px;fill:{TEXT};}}",
        f".sub{{font-size:12.4px;fill:{SUBTEXT};}}",
        f".panel{{font-size:15.2px;font-weight:700;fill:{TEXT};}}",
        f".row-t{{font-size:12.4px;font-weight:700;fill:{TEXT};}}",
        f".row-s{{font-size:10.5px;fill:{SUBTEXT};}}",
        ".bar-v{font-size:11.8px;font-weight:800;}",
        "</style>",
        f'<rect width="{W}" height="{H}" rx="14" fill="{BG}" stroke="{BORDER}" stroke-width="1.2"/>',
        '<text x="40" y="42" class="title">Optimization Journey: Stock v1.2.21 (70725c61) to Active Build (e2242689)</text>',
        '<text x="40" y="66" class="sub">Left: Head-to-head cumulative speedup under frozen profile (bench/unified-compare-20261227.json) · Right: Isolated verified gains per feature</text>',

        # Left Panel
        f'<rect x="28" y="88" width="540" height="422" rx="12" fill="{PANEL_BG}" stroke="{BORDER}" stroke-width="1"/>',
        '<text x="48" y="117" class="panel">Cumulative Gains: Stock 70725c61 vs ca3a7dcd</text>',
        '<text x="48" y="136" class="sub">Same weights &amp; read-only profile · ROCm 7.2.4 → 10.2.0 (pre-SLICE/FAST7/ALIAS)</text>',
    ]

    l_bar_x, l_bar_w = 228, 252
    l_max = 70.0
    for idx, (label, badge, detail, val, col) in enumerate(e2e_rows):
        ry = 168 + idx * 48
        out.append(f'<text x="48" y="{ry + 4}" class="row-t">{esc(label)}</text>')
        out.append(f'<text x="48" y="{ry + 19}" class="row-s">{esc(detail)}</text>')
        out.append(f'<rect x="{l_bar_x}" y="{ry - 8}" width="{l_bar_w}" height="18" rx="9" fill="#F2EDE4"/>')
        bw = max(16.0, (val / l_max) * l_bar_w)
        out.append(f'<rect x="{l_bar_x}" y="{ry - 8}" width="{bw:.1f}" height="18" rx="9" fill="{col}"/>')
        out.append(f'<text x="{l_bar_x + l_bar_w + 10}" y="{ry + 5}" class="bar-v" fill="{col}">{esc(badge)}</text>')

    # Right Panel
    out.extend([
        f'<rect x="588" y="88" width="544" height="422" rx="12" fill="{PANEL_BG}" stroke="{BORDER}" stroke-width="1"/>',
        '<text x="608" y="117" class="panel">Isolated Feature Gains (1v1 / ABBA Verified)</text>',
        '<text x="608" y="136" class="sub">Per-feature deltas on target workload (not additive · details in CHANGELOG.md)</text>',
    ])

    r_bar_x, r_bar_w = 824, 198
    r_max = 26.0
    for idx, (label, detail, badge, val, col) in enumerate(iso_rows):
        ry = 168 + idx * 48
        out.append(f'<text x="608" y="{ry + 4}" class="row-t">{esc(label)}</text>')
        out.append(f'<text x="608" y="{ry + 19}" class="row-s">{esc(detail)}</text>')
        out.append(f'<rect x="{r_bar_x}" y="{ry - 8}" width="{r_bar_w}" height="18" rx="9" fill="#F2EDE4"/>')
        bw = max(16.0, (val / r_max) * r_bar_w)
        out.append(f'<rect x="{r_bar_x}" y="{ry - 8}" width="{bw:.1f}" height="18" rx="9" fill="{col}"/>')
        out.append(f'<text x="{r_bar_x + r_bar_w + 10}" y="{ry + 5}" class="bar-v" fill="{col}">{esc(badge)}</text>')

    out.append(f'<text x="40" y="{H - 22}" class="sub">Additional host win: CPU 3.6 GHz + balance_power cuts ~20 W wall power, cools CPU by 8.1 °C (83.9 → 75.8 °C), and boosts Radeon 8060S clock by +81 MHz.</text>')
    out.append("</svg>")
    return "\n".join(out)


def main() -> None:
    showcase = json.loads(SHOWCASE_PATH.read_text(encoding="utf-8"))
    unified = json.loads(UNIFIED_PATH.read_text(encoding="utf-8"))
    OUT_STD.parent.mkdir(parents=True, exist_ok=True)

    OUT_HERO.write_text(render_hero_banner(), encoding="utf-8")
    OUT_STD.write_text(
        render_context_ladder(
            showcase,
            title="DeepSeek-V4.1-Flash-1214 Standard Long-Context Scaling (5K-120K)",
            subtitle_corpus="Repeating numbered engineering blocks",
            aria_label="DeepSeek-V4.1-Flash-1214 standard long-context benchmark",
            ladder_key="ladder_standard_noturbo",
            prompts_key="prompts_standard",
            settle_key="std_settle_wait_s",
            ref_line_note="Condition: Cold = first read after drop_caches; Warm = full re-read (cold=1, reused=0) after 20s idle expert settle",
            footnote_extra="Standard repeating blocks reach 1,724 tok/s warm prefill & 104.5 tok/s decode at 120K (60K cold decode 107.3 tok/s). See benchmark-real-code.svg for high-uniqueness stress tests.",
        ),
        encoding="utf-8",
    )
    OUT_REAL.write_text(
        render_context_ladder(
            showcase,
            title="DeepSeek-V4.1-Flash-1214 Real Codebase Stress Test (High Uniqueness)",
            subtitle_corpus="Deduplicated source code & technical docs",
            aria_label="DeepSeek-V4.1-Flash-1214 real codebase stress test",
            ladder_key="ladder_noturbo",
            prompts_key="prompts",
            settle_key="settle_wait_s",
            ref_line_note="Stress profile: 120K streams 32,795 experts (107-112 GB from NVMe) while sustaining 1,504-1,522 tok/s prefill & 84-86 tok/s decode",
            footnote_extra="High-uniqueness real codebase stress test (8-gram uniq 0.940-0.979). For 4-mode Turbo speed vs KL quality Pareto, see benchmark-turbo-pareto.svg.",
        ),
        encoding="utf-8",
    )
    OUT_PARETO.write_text(render_turbo_pareto(showcase), encoding="utf-8")
    OUT_EVO.write_text(render_evolution(unified), encoding="utf-8")

    for p in (OUT_HERO, OUT_STD, OUT_REAL, OUT_PARETO, OUT_EVO):
        print(f"wrote {p}")


if __name__ == "__main__":
    main()
