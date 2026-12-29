#!/usr/bin/env python3
"""从 bench/showcase-20261229.json 自动生成三张北欧陶瓷画廊浅色风矢量 SVG 图表。

输出：
  - docs/benchmark-standard-5phrase.svg  （首页图 1：合成标准长文 5K–120K 冷/暖 Prefill 与 Decode）
  - docs/benchmark-real-code.svg         （首页图 2：真实代码库文档 5K–120K 冷/暖 Prefill 与 Decode）
  - docs/benchmark-turbo-pareto.svg      （首页图 3：4 场景 Turbo 0/1/2 分组柱状图 + Mean KL 帕累托前沿）

用法：
  python3 scripts/render_charts.py
"""
from __future__ import annotations

import html
import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA_PATH = ROOT / "bench" / "showcase-20261229.json"
OUT_STD = ROOT / "docs" / "benchmark-standard-5phrase.svg"
OUT_REAL = ROOT / "docs" / "benchmark-real-code.svg"
OUT_PARETO = ROOT / "docs" / "benchmark-turbo-pareto.svg"

BG = "#FAF8F4"
PANEL_BG = "#FFFFFF"
BORDER = "#E6E0D6"
GRID = "#E5DFD5"
TEXT = "#2C2A27"
SUBTEXT = "#6E685F"
MUTED = "#9B9388"
FONT = "-apple-system, 'PingFang SC', 'Hiragino Sans GB', 'Microsoft YaHei', Arial, sans-serif"

COLORS = {
    "no_turbo": "#3B5B8A",      # 靛蓝
    "turbo1_fast": "#B87D2B",   # 琥珀
    "turbo2_b6_p4": "#2E6F6B",  # 松针青
    "turbo2_b3_p2": "#C45C3E",  # 陶土红
    "cold": "#3B5B8A",          # 靛蓝：冷态首读
    "warm": "#2E6F6B",          # 松针青：暖态重读
}


def nice_ceil(val: float, step: float) -> float:
    return math.ceil(val / step) * step


def esc(s: str) -> str:
    return html.escape(str(s), quote=True)


def _fmt_uniq_range(prompts: list[dict]) -> str:
    vals = [p["eight_gram_uniq"] for p in prompts if "eight_gram_uniq" in p]
    if not vals:
        return "N/A"
    return f"{min(vals):.3f}–{max(vals):.3f}"


def fmt1(v: float) -> str:
    return f"{math.floor(v * 10.0 + 0.5) / 10.0:.1f}"


def _norm_ladder(d: dict) -> dict:
    out = {}
    for k, v in d.items():
        nk = k[4:] if k.startswith("std-") else k
        out[nk] = v
    return out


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
    W, H = 1140, 828
    meta = data["meta"]
    ladder_nt = _norm_ladder(data[ladder_key])
    prompts = data.get(prompts_key, [])
    tags = ["5k", "8k", "20k", "60k", "120k"]
    x_tokens = [ladder_nt[t]["actual_tokens"] for t in tags]
    log_min = math.log2(min(x_tokens) * 0.80)
    log_max = math.log2(max(x_tokens) * 1.28)

    left, right = 92, 1054
    def sx(tok: float) -> float:
        return left + (math.log2(tok) - log_min) / (log_max - log_min) * (right - left)

    # ---- 上面板：冷/暖 Prefill（附读盘 GB） ----
    p1_top, p1_bot = 168, 384
    pf_cold = [ladder_nt[t]["cold"]["prefill_tps"] for t in tags]
    pf_warm = [ladder_nt[t]["warm"]["prefill_tps"] for t in tags]
    disk_cold = [ladder_nt[t]["cold"].get("disk_gb") for t in tags]
    disk_warm = [ladder_nt[t]["warm"].get("disk_gb") for t in tags]
    pf_max = nice_ceil(max(pf_cold + pf_warm) * 1.22, 250)
    def sy1(v: float) -> float:
        return p1_bot - (v / pf_max) * (p1_bot - p1_top)

    # ---- 下面板：冷/暖 Decode（附 ms/r） ----
    p2_top, p2_bot = 496, 720
    dec_cold = [ladder_nt[t]["cold"]["decode_tps"] for t in tags]
    dec_warm = [ladder_nt[t]["warm"]["decode_tps"] for t in tags]
    mpr_cold = [ladder_nt[t]["cold"].get("ms_per_round") for t in tags]
    mpr_warm = [ladder_nt[t]["warm"].get("ms_per_round") for t in tags]
    dec_max = nice_ceil(max(dec_cold + dec_warm) * 1.24, 20)
    def sy2(v: float) -> float:
        return p2_bot - (v / dec_max) * (p2_bot - p2_top)

    nt_cold_ok = sum(1 for t in tags if ladder_nt[t]["cold"]["needle"]["hits"] == 5)
    nt_warm_ok = sum(1 for t in tags if ladder_nt[t]["warm"]["needle"]["hits"] == 5)
    settle_s = meta.get(settle_key, meta.get("settle_wait_s", 20))
    u_range = _fmt_uniq_range(prompts)

    out = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" role="img" aria-label="{esc(aria_label)}">',
        '<style>',
        f'text{{font-family:{FONT};fill:{TEXT};}}',
        '.title{font-size:23.5px;font-weight:700;letter-spacing:-0.2px;}',
        '.sub{font-size:12.8px;fill:' + SUBTEXT + ';}',
        '.panel{font-size:16px;font-weight:700;fill:' + TEXT + ';}',
        '.tick{font-size:12px;fill:' + SUBTEXT + ';}',
        '.legend{font-size:12.4px;fill:' + TEXT + ';}',
        '.val{font-size:11.6px;font-weight:700;}',
        '.val-sub{font-size:10.0px;fill:' + SUBTEXT + ';}',
        '.grid{stroke:' + GRID + ';stroke-width:1;stroke-dasharray:3 4;}',
        '.axis{stroke:#C9C0B4;stroke-width:1.2;}',
        '</style>',
        f'<rect width="{W}" height="{H}" rx="14" fill="{BG}" stroke="{BORDER}" stroke-width="1.2"/>',
        f'<text x="46" y="45" class="title">{esc(title)}</text>',
        f'<text x="46" y="70" class="sub">Ryzen AI Max+ 395（128 GB）+ 2× RX 7900 XT 20 GB（OCuLink）+ 8060S 辅助池 · ROCm {esc(meta["rocm"])} · EXL3 2.5 bpw · thinking off · temp=0</text>',
        f'<text x="46" y="92" class="sub">{esc(subtitle_corpus)}（8-gram {esc(u_range)}）· 5 暗号检索：冷 {nt_cold_ok}/5 · 暖 {nt_warm_ok}/5 全中 · 无损基准（reused=0）</text>',

        # 上面板卡片
        f'<rect x="34" y="114" width="{W - 68}" height="304" rx="10" fill="{PANEL_BG}" stroke="{BORDER}" stroke-width="1"/>',
        '<text x="54" y="142" class="panel">读题速度 Prefill（tok/s，越高越好 · 附读盘 GB）</text>',
        f'<line x1="654" y1="137" x2="686" y2="137" stroke="{COLORS["cold"]}" stroke-width="2.8"/>',
        '<text x="694" y="141" class="legend">冷态（清页缓存首读）</text>',
        f'<line x1="852" y1="137" x2="884" y2="137" stroke="{COLORS["warm"]}" stroke-width="2.8" stroke-dasharray="7 4"/>',
        f'<text x="892" y="141" class="legend">暖态（空闲 {settle_s}s 后重读）</text>',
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
        out.append(f'<circle cx="{xx:.1f}" cy="{yc:.1f}" r="4.8" fill="{COLORS["cold"]}" stroke="#fff" stroke-width="1.3"/>')
        out.append(f'<circle cx="{xx:.1f}" cy="{yw:.1f}" r="4.8" fill="{COLORS["warm"]}" stroke="#fff" stroke-width="1.3"/>')
        dc_s = f" · {dc:.0f}G" if dc is not None else ""
        dw_s = f" · {dw:.0f}G" if dw is not None else ""
        if vw >= vc:
            top_v, top_sub, top_col, top_y = vw, f"暖{dw_s}", COLORS["warm"], yw
            bot_v, bot_sub, bot_col, bot_y = vc, f"冷{dc_s}", COLORS["cold"], yc
        else:
            top_v, top_sub, top_col, top_y = vc, f"冷{dc_s}", COLORS["cold"], yc
            bot_v, bot_sub, bot_col, bot_y = vw, f"暖{dw_s}", COLORS["warm"], yw
        y_top_lbl = max(p1_top - 4, top_y - 22)
        y_bot_lbl = min(p1_bot - 14, max(bot_y + 18, y_top_lbl + 48))
        out.append(f'<text class="val" x="{xx:.1f}" y="{y_top_lbl:.1f}" text-anchor="middle" fill="{top_col}">{top_v:.0f}</text>')
        out.append(f'<text class="val-sub" x="{xx:.1f}" y="{y_top_lbl + 12:.1f}" text-anchor="middle">{esc(top_sub)}</text>')
        out.append(f'<text class="val" x="{xx:.1f}" y="{y_bot_lbl:.1f}" text-anchor="middle" fill="{bot_col}">{bot_v:.0f}</text>')
        out.append(f'<text class="val-sub" x="{xx:.1f}" y="{y_bot_lbl + 12:.1f}" text-anchor="middle">{esc(bot_sub)}</text>')

    # 下面板卡片
    out.extend([
        f'<rect x="34" y="436" width="{W - 68}" height="328" rx="10" fill="{PANEL_BG}" stroke="{BORDER}" stroke-width="1"/>',
        '<text x="54" y="464" class="panel">吐字速度 Decode（tok/s，256 tok · 附每轮耗时）</text>',
        f'<line x1="654" y1="459" x2="686" y2="459" stroke="{COLORS["cold"]}" stroke-width="2.8"/>',
        '<text x="694" y="463" class="legend">冷态（首轮）</text>',
        f'<line x1="852" y1="459" x2="884" y2="459" stroke="{COLORS["warm"]}" stroke-width="2.8" stroke-dasharray="7 4"/>',
        f'<text x="892" y="463" class="legend">暖态（空闲 {settle_s}s 后）</text>',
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
        out.append(f'<text class="val-sub" x="54" y="484">{esc(ref_line_note)}</text>')

    dc_path = " ".join(f"{'M' if i == 0 else 'L'}{sx(tok):.1f} {sy2(v):.1f}" for i, (tok, v) in enumerate(zip(x_tokens, dec_cold)))
    dw_path = " ".join(f"{'M' if i == 0 else 'L'}{sx(tok):.1f} {sy2(v):.1f}" for i, (tok, v) in enumerate(zip(x_tokens, dec_warm)))
    out.append(f'<path d="{dc_path}" fill="none" stroke="{COLORS["cold"]}" stroke-width="2.8"/>')
    out.append(f'<path d="{dw_path}" fill="none" stroke="{COLORS["warm"]}" stroke-width="2.8" stroke-dasharray="7 4"/>')

    for t, tok, vc, vw, mc, mw in zip(tags, x_tokens, dec_cold, dec_warm, mpr_cold, mpr_warm):
        xx = sx(tok)
        yc, yw = sy2(vc), sy2(vw)
        out.append(f'<circle cx="{xx:.1f}" cy="{yc:.1f}" r="4.8" fill="{COLORS["cold"]}" stroke="#fff" stroke-width="1.3"/>')
        out.append(f'<circle cx="{xx:.1f}" cy="{yw:.1f}" r="4.8" fill="{COLORS["warm"]}" stroke="#fff" stroke-width="1.3"/>')
        mc_s = f" · {mc:.1f}ms" if mc is not None else ""
        mw_s = f" · {mw:.1f}ms" if mw is not None else ""
        if vw >= vc:
            top_v, top_sub, top_col, top_y = vw, f"暖{mw_s}", COLORS["warm"], yw
            bot_v, bot_sub, bot_col, bot_y = vc, f"冷{mc_s}", COLORS["cold"], yc
        else:
            top_v, top_sub, top_col, top_y = vc, f"冷{mc_s}", COLORS["cold"], yc
            bot_v, bot_sub, bot_col, bot_y = vw, f"暖{mw_s}", COLORS["warm"], yw
        y_top_lbl = max(p2_top - 4, top_y - 22)
        y_bot_lbl = min(p2_bot - 14, max(bot_y + 18, y_top_lbl + 48))
        out.append(f'<text class="val" x="{xx:.1f}" y="{y_top_lbl:.1f}" text-anchor="middle" fill="{top_col}">{top_v:.1f}</text>')
        out.append(f'<text class="val-sub" x="{xx:.1f}" y="{y_top_lbl + 12:.1f}" text-anchor="middle">{esc(top_sub)}</text>')
        out.append(f'<text class="val" x="{xx:.1f}" y="{y_bot_lbl:.1f}" text-anchor="middle" fill="{bot_col}">{bot_v:.1f}</text>')
        out.append(f'<text class="val-sub" x="{xx:.1f}" y="{y_bot_lbl + 12:.1f}" text-anchor="middle">{esc(bot_sub)}</text>')

    out.append(f'<text x="46" y="{H - 35}" class="sub">注：横轴为对数刻度；冷态指清空 Linux 页缓存后首读；暖态指同提示词空闲等待 {settle_s}s（触发热点专家搬运进显存与 8060S 池）后带 cold=1 全量重读，非 KV 缓存复用。</text>')
    out.append(f'<text x="46" y="{H - 14}" class="sub">{esc(footnote_extra)}</text>')
    out.append("</svg>")
    return "\n".join(out)


def render_turbo_pareto(data: dict) -> str:
    W, H = 1140, 540
    meta = data["meta"]
    arms = data["arms"]
    ppl = data["ppl"]

    order = [
        ("no_turbo", "不开 Turbo", COLORS["no_turbo"]),
        ("turbo1_fast", "Turbo 1.0", COLORS["turbo1_fast"]),
        ("turbo2_b6_p4", "Turbo 2 均衡", COLORS["turbo2_b6_p4"]),
        ("turbo2_b3_p2", "Turbo 2 狂飙", COLORS["turbo2_b3_p2"]),
    ]

    # 100% 同起跑线：三域加权 + 通用 all6 + 代码 code_gen + 中文推理 zh_reason
    cats = [
        ("三域加权", lambda k: arms[k]["weighted"]["tps"]),
        ("通用 all6", lambda k: arms[k]["domains"]["all6"]["decode_tps"]),
        ("代码 code_gen", lambda k: arms[k]["domains"]["code_gen"]["decode_tps"]),
        ("中文推理 zh_reason", lambda k: arms[k]["domains"]["zh_reason"]["decode_tps"]),
    ]
    l_left, l_right, l_top, l_bot = 74, 616, 168, 434
    max_bar = nice_ceil(max(fn(k) for _, fn in cats for k, _, _ in order) * 1.18, 20)
    def sy_b(v: float) -> float:
        return l_bot - (v / max_bar) * (l_bot - l_top)

    out = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" role="img" aria-label="Turbo speed vs quality Pareto">',
        '<style>',
        f'text{{font-family:{FONT};fill:{TEXT};}}',
        '.title{font-size:22px;font-weight:700;}',
        '.sub{font-size:12.8px;fill:' + SUBTEXT + ';}',
        '.panel{font-size:15.5px;font-weight:700;}',
        '.tick{font-size:11.6px;fill:' + SUBTEXT + ';}',
        '.val{font-size:10.6px;font-weight:700;}',
        '.legend{font-size:12.2px;fill:' + TEXT + ';}',
        '.grid{stroke:' + GRID + ';stroke-width:1;stroke-dasharray:3 4;}',
        '.axis{stroke:#C9C0B4;stroke-width:1.2;}',
        '</style>',
        f'<rect width="{W}" height="{H}" rx="14" fill="{BG}" stroke="{BORDER}" stroke-width="1.2"/>',
        f'<text x="40" y="42" class="title">Turbo 档位总决选：速度 vs 质量损失（ROCm {esc(meta["rocm"])} 同版本实测）</text>',
        '<text x="40" y="66" class="sub">左图：三域 512 tok 同起跑线吐字速度（越高越好） · 右图：4 域 4,347 tok（DS4_PPL_STEP=1）KL 散度 vs 加权均速（越靠左上越好）</text>',

        # 左面板框
        f'<rect x="28" y="88" width="606" height="404" rx="10" fill="{PANEL_BG}" stroke="{BORDER}" stroke-width="1"/>',
        '<text x="48" y="116" class="panel">三域日常场景吐字速度（tok/s，512 tok · T=0）</text>',
    ]

    lx = 48
    for k, lbl, col in order:
        out.append(f'<rect x="{lx}" y="128" width="12" height="12" rx="3" fill="{col}"/>')
        out.append(f'<text x="{lx + 17}" y="138" class="legend">{esc(lbl)}</text>')
        lx += 17 + len(lbl) * 11 + 30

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
        out.append(f'<text x="{cx:.1f}" y="{l_bot + 35}" text-anchor="middle" font-size="10.2" fill="{COLORS["turbo2_b6_p4"]}">T2均 {b6_pct:+.1f}%</text>')
        out.append(f'<text x="{cx:.1f}" y="{l_bot + 49}" text-anchor="middle" font-size="10.2" fill="{COLORS["turbo2_b3_p2"]}">T2狂 {b3_pct:+.1f}%</text>')

    # ---- 右面板：帕累托散点图 ----
    r_left, r_right, r_top, r_bot = 712, 1074, 156, 422
    out.extend([
        f'<rect x="652" y="88" width="460" height="404" rx="10" fill="{PANEL_BG}" stroke="{BORDER}" stroke-width="1"/>',
        '<text x="672" y="116" class="panel">速度 vs 概率分布偏移（Mean KL）</text>',
        '<text x="672" y="136" class="sub">左上角更优：越快（上）且越接近无损基准（左）</text>',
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
    out.append(f'<text class="tick" x="{(r_left + r_right) / 2:.1f}" y="{r_bot + 38}" text-anchor="middle">Mean KL（越低越保真 · 0 = 完全无损）</text>')

    front = ["no_turbo", "turbo2_b6_p4", "turbo2_b3_p2"]
    fd = " ".join(f"{'M' if i == 0 else 'L'}{sx_p(ppl[k]['mean_kl']):.1f} {sy_p(arms[k]['weighted']['tps']):.1f}" for i, k in enumerate(front))
    out.append(f'<path d="{fd}" fill="none" stroke="{COLORS["turbo2_b6_p4"]}" stroke-width="1.8" stroke-dasharray="5 4" opacity="0.7"/>')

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
            title_lbl = f"{lbl} ({fmt1(tp)})"
        elif k == "turbo2_b6_p4":
            ax, ay, anc = r_left + 14, py - 70, "start"
            title_lbl = f"★ {lbl} ({fmt1(tp)} · 推荐)"
            out.append(f'<line x1="{px:.1f}" y1="{py - 10:.1f}" x2="{px + 2:.1f}" y2="{ay + 20:.1f}" stroke="{col}" stroke-width="1.1" opacity="0.7"/>')
        elif k == "turbo2_b3_p2":
            ax, ay, anc = r_right - 4, py - 24, "end"
            title_lbl = f"{lbl} ({fmt1(tp)})"
        else:
            ax, ay, anc = r_right - 4, py + 38, "end"
            title_lbl = f"{lbl} ({fmt1(tp)})"
            out.append(f'<line x1="{px:.1f}" y1="{py + 9:.1f}" x2="{px:.1f}" y2="{ay - 14:.1f}" stroke="{col}" stroke-width="1.1" opacity="0.7"/>')
        out.append(f'<text x="{ax:.1f}" y="{ay:.1f}" text-anchor="{anc}" font-size="11.4" font-weight="700" fill="{col}" paint-order="stroke" stroke="#FFFFFF" stroke-width="4">{esc(title_lbl)}</text>')
        out.append(f'<text x="{ax:.1f}" y="{ay + 15:.1f}" text-anchor="{anc}" font-size="10.0" fill="{SUBTEXT}" paint-order="stroke" stroke="#FFFFFF" stroke-width="3.5">ΔPPL {dp:+.3f}% · Top1 {fmt1(t1)}% · KL {kl:.4f}</text>')

    f7 = data.get("prefill_fast7_quality", {}).get("fast7") or {}
    if f7:
        ratio = 0.199185 / f7["mean_kl"] if f7.get("mean_kl") else 0.0
        out.append(
            f'<text x="40" y="{H - 19}" class="sub">读题精度注：现役 FAST7 的 Mean KL 仅 {f7["mean_kl"]:.4f}（ΔPPL {f7["delta_ppl_pct"]:+.3f}%，Top1 {f7["top1_match_pct"]:.1f}%），'
            f'比整包 DS4_PROMPT_FAST=1（KL 0.1992，ΔPPL +1.766%）低约 {ratio:.1f}×。</text>'
        )
    out.append("</svg>")
    return "\n".join(out)


def main() -> None:
    data = json.loads(DATA_PATH.read_text(encoding="utf-8"))
    OUT_STD.parent.mkdir(parents=True, exist_ok=True)
    OUT_STD.write_text(
        render_context_ladder(
            data,
            title="DeepSeek-V4.1-Flash-1214 合成标准长文测速（Standard 5-Phrase）",
            subtitle_corpus="合成标准中英工程模板循环长文，对标社区 five-phrase 口径",
            aria_label="DeepSeek-V4.1-Flash-1214 standard five-phrase context scaling",
            ladder_key="ladder_standard_noturbo",
            prompts_key="prompts_standard",
            settle_key="std_settle_wait_s",
            ref_line_note="社区公开参考（不同权重/双卡）：five-phrase 128K Prefill 1,528–1,623 · Decode 24.2–55.0 tok/s（双 7900 XTX 2.9 bpw）",
            footnote_extra="口径说明：本图使用带递增编号的重复工程模板（高度复用专家工作集，120K 暖态 1,724 / 104.5 tok/s）；真实代码库极限压测见 benchmark-real-code.svg。",
        ),
        encoding="utf-8",
    )
    OUT_REAL.write_text(
        render_context_ladder(
            data,
            title="DeepSeek-V4.1-Flash-1214 真实代码库极限压测（高唯一度）",
            subtitle_corpus="去重真实源码与文档混合语料",
            aria_label="DeepSeek-V4.1-Flash-1214 real code context scaling",
            ladder_key="ladder_noturbo",
            prompts_key="prompts",
            settle_key="settle_wait_s",
            ref_line_note="压力特征：120K 单轮需从 NVMe 按需搬运 3.2 万+ 个专家（读盘 107–112 GB），仍保持 1,504–1,522 tok/s 读题与 84–86 tok/s 吐字",
            footnote_extra="口径说明：本图为高唯一度真实代码库极限压力测试；4 档 Turbo 同起跑线对比及 PPL/KL 质量损失见 benchmark-turbo-pareto.svg。",
        ),
        encoding="utf-8",
    )
    OUT_PARETO.write_text(render_turbo_pareto(data), encoding="utf-8")
    print(f"wrote {OUT_STD}")
    print(f"wrote {OUT_REAL}")
    print(f"wrote {OUT_PARETO}")


if __name__ == "__main__":
    main()
