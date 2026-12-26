#!/usr/bin/env python3
"""Generate futuristic 3D glossy bubble-matrix GitHub contribution SVGs:
  1. space-shooter-bubbles.svg — Cyber starfighter blasting 3D emerald bubbles
  2. snake-dark.svg            — 12-segment liquid plasma cyber-snake (dark)
  3. snake-light.svg           — 12-segment liquid plasma cyber-snake (light)

Fetches live contribution data via GitHub GraphQL API (GITHUB_TOKEN / GH_TOKEN)
or reads a cached JSON file (--data-file). Pure Python 3 stdlib, zero extra deps.
"""

from __future__ import annotations

import argparse
import collections
import json
import math
import os
import random
import urllib.request
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, List, Optional, Tuple


LEVEL_MAP = {
    "NONE": 0,
    "FIRST_QUARTILE": 1,
    "SECOND_QUARTILE": 2,
    "THIRD_QUARTILE": 3,
    "FOURTH_QUARTILE": 4,
}

# ---------------------------------------------------------------------------
# Color Themes
# ---------------------------------------------------------------------------

THEMES = {
    "dark": {
        "bg_start": "#050814",
        "bg_mid": "#0A1020",
        "bg_end": "#0D1117",
        "bg_glow_a": "#00F5FF",
        "bg_glow_b": "#7B2FF7",
        "bg_glow_c": "#00F5A0",
        "bg_glow_opacity": "0.11",
        "grid_dot": "rgba(0,245,255,0.11)",
        "border_a": "#00F5FF",
        "border_b": "#7B2FF7",
        "border_c": "#FF2E97",
        "border_opacity": "0.58",
        "hud_bracket": "#00F5FF",
        "hud_bracket_b": "#FF2E97",
        "text_primary": "#E2F1FF",
        "text_muted": "#7C93B0",
        "accent": "#00F5FF",
        "accent_b": "#FF2E97",
        "live_dot": "#00F5A0",
        "track_bg": "rgba(255,255,255,0.06)",
        "track_stroke": "rgba(0,245,255,0.22)",
        "scanner_color": "#00F5FF",
        "scanner_opacity": "0.13",
        "empty_top": "#1E293B",
        "empty_mid": "#111827",
        "empty_edge": "#0B1120",
        "empty_stroke": "rgba(148,163,184,0.18)",
        "empty_gloss": "rgba(255,255,255,0.14)",
        "bubbles": {
            "c1": {"hi": "#34D399", "mid": "#0F8A5F", "edge": "#063D2C", "rim": "rgba(52,211,153,0.62)", "glow": "#10B981", "glow_op": "0.26", "bar_a": "#065F46", "bar_b": "#10B981", "r": 5.5},
            "c2": {"hi": "#6EE7B7", "mid": "#10B981", "edge": "#065F46", "rim": "rgba(110,231,183,0.75)", "glow": "#22C55E", "glow_op": "0.35", "bar_a": "#059669", "bar_b": "#34D399", "r": 6.0},
            "c3": {"hi": "#A7F3D0", "mid": "#22D37A", "edge": "#047857", "rim": "rgba(167,243,208,0.88)", "glow": "#34D399", "glow_op": "0.46", "bar_a": "#10B981", "bar_b": "#6EE7B7", "r": 6.4},
            "c4": {"hi": "#E0FFF4", "mid": "#00F5A0", "edge": "#00997A", "rim": "rgba(0,245,255,0.95)", "glow": "#00F5A0", "glow_op": "0.62", "bar_a": "#00F5A0", "bar_b": "#00F5FF", "r": 6.8},
        },
        "snake_head_mid": "#00F5FF",
        "snake_eye": "#FFFFFF",
        "snake_eye_glow": "#0D1117",
        "snake_palette": [
            ("#E0FFFF", "#00F5FF", "#0284C7", "#00F5FF"),
            ("#E0F2FE", "#38BDF8", "#0369A1", "#38BDF8"),
            ("#DBEAFE", "#60A5FA", "#1D4ED8", "#60A5FA"),
            ("#E0E7FF", "#818CF8", "#4338CA", "#6366F1"),
            ("#EDE9FE", "#8B5CF6", "#5B21B6", "#7B2FF7"),
            ("#F3E8FF", "#A855F7", "#6B21A8", "#9333EA"),
            ("#FAE8FF", "#C084FC", "#7E22CE", "#A855F7"),
            ("#FAE8FF", "#E879F9", "#A21CAF", "#D946EF"),
            ("#FCE7F3", "#F472B6", "#BE185D", "#EC4899"),
            ("#FFE4E6", "#FF2E97", "#9D174D", "#FF2E97"),
            ("#FFE4E6", "#FB7185", "#BE123C", "#F43F5E"),
            ("#FFF1F2", "#FDA4AF", "#E11D48", "#FB7185"),
        ],
    },
    "light": {
        "bg_start": "#F8FAFC",
        "bg_mid": "#F0F9FF",
        "bg_end": "#EEF2FF",
        "bg_glow_a": "#06B6D4",
        "bg_glow_b": "#7C3AED",
        "bg_glow_c": "#10B981",
        "bg_glow_opacity": "0.09",
        "grid_dot": "rgba(15,23,42,0.08)",
        "border_a": "#06B6D4",
        "border_b": "#7C3AED",
        "border_c": "#EC4899",
        "border_opacity": "0.45",
        "hud_bracket": "#0891B2",
        "hud_bracket_b": "#DB2777",
        "text_primary": "#0F172A",
        "text_muted": "#475569",
        "accent": "#0891B2",
        "accent_b": "#DB2777",
        "live_dot": "#10B981",
        "track_bg": "rgba(15,23,42,0.06)",
        "track_stroke": "rgba(8,145,178,0.22)",
        "scanner_color": "#06B6D4",
        "scanner_opacity": "0.09",
        "empty_top": "#FFFFFF",
        "empty_mid": "#E2E8F0",
        "empty_edge": "#CBD5E1",
        "empty_stroke": "rgba(100,116,139,0.22)",
        "empty_gloss": "rgba(255,255,255,0.85)",
        "bubbles": {
            "c1": {"hi": "#ECFDF5", "mid": "#86EFAC", "edge": "#22C55E", "rim": "rgba(34,197,94,0.52)", "glow": "#4ADE80", "glow_op": "0.24", "bar_a": "#86EFAC", "bar_b": "#4ADE80", "r": 5.5},
            "c2": {"hi": "#D1FAE5", "mid": "#34D399", "edge": "#059669", "rim": "rgba(16,185,129,0.62)", "glow": "#10B981", "glow_op": "0.30", "bar_a": "#34D399", "bar_b": "#10B981", "r": 6.0},
            "c3": {"hi": "#A7F3D0", "mid": "#10B981", "edge": "#047857", "rim": "rgba(4,120,87,0.62)", "glow": "#059669", "glow_op": "0.36", "bar_a": "#10B981", "bar_b": "#059669", "r": 6.4},
            "c4": {"hi": "#CFFAFE", "mid": "#059669", "edge": "#064E3B", "rim": "rgba(6,182,212,0.80)", "glow": "#059669", "glow_op": "0.42", "bar_a": "#059669", "bar_b": "#0891B2", "r": 6.8},
        },
        "snake_head_mid": "#06B6D4",
        "snake_eye": "#FFFFFF",
        "snake_eye_glow": "#0F172A",
        "snake_palette": [
            ("#FFFFFF", "#06B6D4", "#0E7490", "#0891B2"),
            ("#E0F2FE", "#0EA5E9", "#0369A1", "#0284C7"),
            ("#DBEAFE", "#3B82F6", "#1D4ED8", "#2563EB"),
            ("#E0E7FF", "#6366F1", "#4338CA", "#4F46E5"),
            ("#EDE9FE", "#7C3AED", "#5B21B6", "#6D28D9"),
            ("#F3E8FF", "#9333EA", "#6B21A8", "#7E22CE"),
            ("#FAE8FF", "#A855F7", "#7E22CE", "#9333EA"),
            ("#FAE8FF", "#C026D3", "#86198F", "#A21CAF"),
            ("#FCE7F3", "#DB2777", "#9D174D", "#BE185D"),
            ("#FFE4E6", "#E11D48", "#9F1239", "#BE123C"),
            ("#FFE4E6", "#F43F5E", "#BE123C", "#E11D48"),
            ("#FFF1F2", "#FB7185", "#E11D48", "#F43F5E"),
        ],
    },
}


@dataclass
class GridCell:
    col: int
    row: int
    level: int  # 0..4
    count: int
    date: str

    @property
    def cx(self) -> float:
        return self.col * 16.0 + 8.0

    @property
    def cy(self) -> float:
        return self.row * 16.0 + 8.0

    @property
    def level_key(self) -> str:
        return f"c{self.level}"


# ---------------------------------------------------------------------------
# Contribution Data Loading
# ---------------------------------------------------------------------------

def fetch_contributions_graphql(username: str, token: str) -> dict:
    query = (
        "query($u:String!){user(login:$u){contributionsCollection{"
        "contributionCalendar{totalContributions weeks{contributionDays{"
        "date contributionCount contributionLevel}}}}}}"
    )
    payload = json.dumps({"query": query, "variables": {"u": username}}).encode("utf-8")
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=payload,
        headers={
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json",
            "User-Agent": "futuristic-contrib-generator/2.0",
        },
    )
    with urllib.request.urlopen(req, timeout=20) as resp:
        return json.loads(resp.read().decode("utf-8"))


def parse_calendar(data: dict) -> Tuple[int, int, List[GridCell]]:
    cal = data["data"]["user"]["contributionsCollection"]["contributionCalendar"]
    total = int(cal["totalContributions"])
    weeks = cal["weeks"]
    cells: List[GridCell] = []
    for col, week in enumerate(weeks):
        for row, day in enumerate(week["contributionDays"]):
            lv = LEVEL_MAP.get(day["contributionLevel"], 0)
            cells.append(
                GridCell(
                    col=col,
                    row=row,
                    level=lv,
                    count=int(day["contributionCount"]),
                    date=day["date"],
                )
            )
    return total, len(weeks), cells


# ---------------------------------------------------------------------------
# Shared SVG Defs & Bubble Rendering Helpers
# ---------------------------------------------------------------------------

def build_common_defs(
    theme: dict,
    card_x: float,
    card_y: float,
    card_w: float,
    card_h: float,
    include_snake: bool = False,
) -> List[str]:
    defs = [
        f'<linearGradient id="bg-grad" x1="0%" y1="0%" x2="100%" y2="100%">'
        f'<stop offset="0%" stop-color="{theme["bg_start"]}"/>'
        f'<stop offset="52%" stop-color="{theme["bg_mid"]}"/>'
        f'<stop offset="100%" stop-color="{theme["bg_end"]}"/>'
        f'</linearGradient>',
        f'<linearGradient id="border-grad" x1="0%" y1="0%" x2="100%" y2="100%">'
        f'<stop offset="0%" stop-color="{theme["border_a"]}" stop-opacity="{theme["border_opacity"]}"/>'
        f'<stop offset="50%" stop-color="{theme["border_b"]}" stop-opacity="{theme["border_opacity"]}"/>'
        f'<stop offset="100%" stop-color="{theme["border_c"]}" stop-opacity="{theme["border_opacity"]}"/>'
        f'</linearGradient>',
        f'<radialGradient id="neb-a" cx="15%" cy="18%" r="48%">'
        f'<stop offset="0%" stop-color="{theme["bg_glow_a"]}" stop-opacity="{theme["bg_glow_opacity"]}"/>'
        f'<stop offset="100%" stop-color="{theme["bg_glow_a"]}" stop-opacity="0"/>'
        f'</radialGradient>',
        f'<radialGradient id="neb-b" cx="84%" cy="80%" r="46%">'
        f'<stop offset="0%" stop-color="{theme["bg_glow_b"]}" stop-opacity="{theme["bg_glow_opacity"]}"/>'
        f'<stop offset="100%" stop-color="{theme["bg_glow_b"]}" stop-opacity="0"/>'
        f'</radialGradient>',
        f'<radialGradient id="neb-c" cx="50%" cy="48%" r="40%">'
        f'<stop offset="0%" stop-color="{theme["bg_glow_c"]}" stop-opacity="{float(theme["bg_glow_opacity"]) * 0.72:.3f}"/>'
        f'<stop offset="100%" stop-color="{theme["bg_glow_c"]}" stop-opacity="0"/>'
        f'</radialGradient>',
        f'<linearGradient id="scan-grad" x1="0%" y1="0%" x2="100%" y2="0%">'
        f'<stop offset="0%" stop-color="{theme["scanner_color"]}" stop-opacity="0"/>'
        f'<stop offset="50%" stop-color="{theme["scanner_color"]}" stop-opacity="{theme["scanner_opacity"]}"/>'
        f'<stop offset="100%" stop-color="{theme["scanner_color"]}" stop-opacity="0"/>'
        f'</linearGradient>',
        f'<pattern id="dot-grid" width="16" height="16" patternUnits="userSpaceOnUse">'
        f'<circle cx="8" cy="8" r="0.65" fill="{theme["grid_dot"]}"/>'
        f'</pattern>',
        f'<clipPath id="card-clip"><rect x="{card_x}" y="{card_y}" width="{card_w}" height="{card_h}" rx="18" ry="18"/></clipPath>',
        f'<radialGradient id="bub-empty" cx="35%" cy="32%" r="68%">'
        f'<stop offset="0%" stop-color="{theme["empty_top"]}"/>'
        f'<stop offset="65%" stop-color="{theme["empty_mid"]}"/>'
        f'<stop offset="100%" stop-color="{theme["empty_edge"]}"/>'
        f'</radialGradient>',
        '<linearGradient id="spec-hi" x1="0%" y1="0%" x2="100%" y2="100%">'
        '<stop offset="0%" stop-color="#FFFFFF" stop-opacity="0.92"/>'
        '<stop offset="100%" stop-color="#FFFFFF" stop-opacity="0.08"/>'
        '</linearGradient>',
        # Laser plasma gradient for Space Shooter
        '<linearGradient id="laser-grad" x1="0%" y1="0%" x2="0%" y2="100%">'
        '<stop offset="0%" stop-color="#FFFFFF"/>'
        '<stop offset="35%" stop-color="#00F5FF"/>'
        '<stop offset="100%" stop-color="#FF2E97" stop-opacity="0.15"/>'
        '</linearGradient>',
        '<linearGradient id="ship-hull" x1="0%" y1="0%" x2="0%" y2="100%">'
        '<stop offset="0%" stop-color="#E0FFFF"/>'
        '<stop offset="40%" stop-color="#00F5FF"/>'
        '<stop offset="100%" stop-color="#7B2FF7"/>'
        '</linearGradient>',
        '<linearGradient id="ship-wing" x1="0%" y1="0%" x2="100%" y2="100%">'
        '<stop offset="0%" stop-color="#38BDF8"/>'
        '<stop offset="55%" stop-color="#7B2FF7"/>'
        '<stop offset="100%" stop-color="#FF2E97"/>'
        '</linearGradient>',
        '<radialGradient id="thruster-glow" cx="50%" cy="20%" r="70%">'
        '<stop offset="0%" stop-color="#FFFFFF"/>'
        '<stop offset="35%" stop-color="#00F5FF"/>'
        '<stop offset="75%" stop-color="#FF2E97" stop-opacity="0.7"/>'
        '<stop offset="100%" stop-color="#FF2E97" stop-opacity="0"/>'
        '</radialGradient>',
    ]

    for lv, cfg in theme["bubbles"].items():
        defs.append(
            f'<radialGradient id="bub-{lv}" cx="32%" cy="28%" r="72%">'
            f'<stop offset="0%" stop-color="{cfg["hi"]}"/>'
            f'<stop offset="46%" stop-color="{cfg["mid"]}"/>'
            f'<stop offset="100%" stop-color="{cfg["edge"]}"/>'
            f'</radialGradient>'
        )
        defs.append(
            f'<radialGradient id="glow-{lv}" cx="50%" cy="50%" r="50%">'
            f'<stop offset="0%" stop-color="{cfg["glow"]}" stop-opacity="{cfg["glow_op"]}"/>'
            f'<stop offset="55%" stop-color="{cfg["glow"]}" stop-opacity="{float(cfg["glow_op"]) * 0.32:.2f}"/>'
            f'<stop offset="100%" stop-color="{cfg["glow"]}" stop-opacity="0"/>'
            f'</radialGradient>'
        )
        defs.append(
            f'<linearGradient id="bar-{lv}" x1="0%" y1="0%" x2="100%" y2="0%">'
            f'<stop offset="0%" stop-color="{cfg["bar_a"]}"/>'
            f'<stop offset="100%" stop-color="{cfg["bar_b"]}"/>'
            f'</linearGradient>'
        )

    if include_snake:
        for i, (hi, mid, edge, glow) in enumerate(theme["snake_palette"]):
            defs.append(
                f'<radialGradient id="sn-grad-{i}" cx="32%" cy="28%" r="72%">'
                f'<stop offset="0%" stop-color="{hi}"/>'
                f'<stop offset="45%" stop-color="{mid}"/>'
                f'<stop offset="100%" stop-color="{edge}"/>'
                f'</radialGradient>'
            )
            defs.append(
                f'<radialGradient id="sn-glow-{i}" cx="50%" cy="50%" r="50%">'
                f'<stop offset="0%" stop-color="{glow}" stop-opacity="0.72"/>'
                f'<stop offset="50%" stop-color="{glow}" stop-opacity="0.22"/>'
                f'<stop offset="100%" stop-color="{glow}" stop-opacity="0"/>'
                f'</radialGradient>'
            )
    return defs


def render_legend(theme: dict, legend_x_start: float = 742, y: float = -36) -> str:
    parts = [
        f'<text x="{legend_x_start - 10}" y="{y + 3}" font-family="ui-monospace,SFMono-Regular,Menlo,Monaco,Consolas,monospace" '
        f'font-size="8.5" letter-spacing="1.2" fill="{theme["text_muted"]}" text-anchor="end">LESS</text>'
    ]
    for idx, lv in enumerate(["empty", "c1", "c2", "c3", "c4"]):
        lx = legend_x_start + idx * 14
        if lv == "empty":
            parts.append(
                f'<circle cx="{lx}" cy="{y}" r="4.3" fill="url(#bub-empty)" stroke="{theme["empty_stroke"]}" stroke-width="0.7"/>'
            )
        else:
            cfg = theme["bubbles"][lv]
            lr = 4.6 + idx * 0.25
            parts.append(
                f'<circle cx="{lx}" cy="{y}" r="{lr + 2.2:.1f}" fill="url(#glow-{lv})"/>'
                f'<circle cx="{lx}" cy="{y}" r="{lr:.2f}" fill="url(#bub-{lv})" stroke="{cfg["rim"]}" stroke-width="0.6"/>'
                f'<ellipse cx="{lx - 1.3:.1f}" cy="{y - 1.5:.1f}" rx="1.6" ry="0.9" transform="rotate(-35 {lx - 1.3:.1f} {y - 1.5:.1f})" fill="#FFFFFF" opacity="0.82"/>'
            )
    parts.append(
        f'<text x="{legend_x_start + 66}" y="{y + 3}" font-family="ui-monospace,SFMono-Regular,Menlo,Monaco,Consolas,monospace" '
        f'font-size="8.5" letter-spacing="1.2" fill="{theme["text_muted"]}">MORE</text>'
    )
    return "".join(parts)


def render_hud_brackets(theme: dict, card_x: float, card_y: float, card_w: float, card_h: float) -> str:
    bx0, by0, bx1, by1 = card_x + 8, card_y + 8, card_x + card_w - 8, card_y + card_h - 8
    bl = 14
    return (
        f'<path d="M {bx0} {by0 + bl} L {bx0} {by0} L {bx0 + bl} {by0}" stroke="{theme["hud_bracket"]}" stroke-width="1.6" stroke-linecap="round" fill="none" opacity="0.85"/>'
        f'<path d="M {bx1 - bl} {by0} L {bx1} {by0} L {bx1} {by0 + bl}" stroke="{theme["hud_bracket_b"]}" stroke-width="1.6" stroke-linecap="round" fill="none" opacity="0.85"/>'
        f'<path d="M {bx0} {by1 - bl} L {bx0} {by1} L {bx0 + bl} {by1}" stroke="{theme["hud_bracket_b"]}" stroke-width="1.6" stroke-linecap="round" fill="none" opacity="0.85"/>'
        f'<path d="M {bx1 - bl} {by1} L {bx1} {by1} L {bx1} {by1 - bl}" stroke="{theme["hud_bracket"]}" stroke-width="1.6" stroke-linecap="round" fill="none" opacity="0.85"/>'
    )


def render_bubble_orb(theme: dict, lv_key: str, shimmer_delay: Optional[float] = None) -> str:
    cfg = theme["bubbles"][lv_key]
    r = cfg["r"]
    shimmer_attr = (
        f' class="b-shimmer" style="animation-delay:-{shimmer_delay:.1f}s"'
        if shimmer_delay is not None
        else ""
    )
    return (
        f'<g{shimmer_attr}>'
        f'<circle r="{r + 3.1:.1f}" fill="url(#glow-{lv_key})"/>'
        f'<circle r="{r:.2f}" fill="url(#bub-{lv_key})" stroke="{cfg["rim"]}" stroke-width="0.8"/>'
        f'<ellipse cx="{-r * 0.30:.2f}" cy="{-r * 0.32:.2f}" rx="{r * 0.38:.2f}" ry="{r * 0.21:.2f}" '
        f'transform="rotate(-35 {-r * 0.30:.2f} {-r * 0.32:.2f})" fill="url(#spec-hi)"/>'
        f'<circle cx="{-r * 0.44:.2f}" cy="{-r * 0.36:.2f}" r="{max(0.55, r * 0.11):.2f}" fill="#FFFFFF" opacity="0.95"/>'
        f'<circle cx="{r * 0.33:.2f}" cy="{r * 0.36:.2f}" r="{max(0.65, r * 0.12):.2f}" fill="#FFFFFF" opacity="0.34"/>'
        f'</g>'
    )


def render_empty_socket(theme: dict, cx: float, cy: float) -> str:
    return (
        f'<g transform="translate({cx:g},{cy:g})">'
        f'<circle r="4.6" fill="url(#bub-empty)" stroke="{theme["empty_stroke"]}" stroke-width="0.75"/>'
        f'<ellipse cx="-1.3" cy="-1.5" rx="1.5" ry="0.78" transform="rotate(-35 -1.3 -1.5)" fill="{theme["empty_gloss"]}"/>'
        f'</g>'
    )


# ---------------------------------------------------------------------------
# 1. Futuristic 3D Bubble Space Shooter SVG Generator
# ---------------------------------------------------------------------------

def build_space_shooter_svg(total_contrib: int, n_weeks: int, cells: List[GridCell]) -> str:
    theme = THEMES["dark"]
    active = [c for c in cells if c.level > 0]

    # Bottom-row-first alternating serpentine sweep so lasers never cross unhit bubbles!
    targets: List[GridCell] = []
    max_row = max((c.row for c in active), default=6)
    for r in range(max_row, -1, -1):
        row_cells = [c for c in active if c.row == r]
        row_cells.sort(key=lambda c: c.col, reverse=((max_row - r) % 2 == 1))
        targets.extend(row_cells)

    grid_w = n_weeks * 16.0
    vb_x, vb_y, vb_w, vb_h = -28, -60, int(grid_w + 56), 278
    card_x, card_y, card_w, card_h = -22, -54, grid_w + 44, 266
    ship_y = 158.0
    bar_y = 186.0

    # Animation timing: generous smooth galactic arcade run (~26s loop)
    n_t = max(1, len(targets))
    # Leave ~6% at start (intro hover) and ~8% at end (victory pause + respawn)
    t_start = 4.0
    t_end = 91.5
    slot = (t_end - t_start) / n_t
    dur_ms = max(20000, min(36000, n_t * 280))

    # Deterministic twinkling starfield
    rng = random.Random(9369)
    stars = []
    for i in range(62):
        sx = rng.uniform(card_x + 12, card_x + card_w - 12)
        sy = rng.uniform(-18, bar_y - 8)
        sr = rng.choice([0.6, 0.8, 1.0, 1.35])
        sdelay = rng.uniform(0, 4.0)
        scol = rng.choice(["#E2F1FF", "#00F5FF", "#A7F3D0", "#F472B6", "#C084FC"])
        stars.append(
            f'<circle class="star" cx="{sx:.1f}" cy="{sy:.1f}" r="{sr:.2f}" '
            f'fill="{scol}" style="animation-delay:-{sdelay:.1f}s"/>'
        )

    css = [
        '.card-border{stroke:url(#border-grad);stroke-width:1.4;fill:url(#bg-grad)}',
        '.live-dot{animation:livePulse 1.8s ease-in-out infinite}',
        '@keyframes livePulse{0%,100%{opacity:1}50%{opacity:0.35}}',
        '.scanner{animation:scanSweep 9s ease-in-out infinite}',
        '@keyframes scanSweep{0%{transform:translateX(-120px);opacity:0}12%{opacity:1}88%{opacity:1}100%{transform:translateX(940px);opacity:0}}',
        '.star{animation:twinkle 3.6s ease-in-out infinite}',
        '@keyframes twinkle{0%,100%{opacity:0.18}50%{opacity:0.92}}',
        '.b-shimmer{animation:bubShimmer 3.8s ease-in-out infinite}',
        '@keyframes bubShimmer{0%,100%{opacity:0.78}50%{opacity:1}}',
        f'.b-act{{animation:none {dur_ms}ms linear infinite;transform-origin:0 0}}',
        f'.b-pop{{fill:none;stroke-width:1.6;opacity:0;animation:none {dur_ms}ms linear infinite;transform-origin:0 0}}',
        f'.b-spark{{opacity:0;animation:none {dur_ms}ms linear infinite;transform-origin:0 0}}',
        f'.lz{{opacity:0;animation:none {dur_ms}ms linear infinite}}',
        f'.ship{{animation:shipMove {dur_ms}ms ease-in-out infinite}}',
        '.thruster{animation:thrusterPulse 0.24s ease-in-out infinite alternate;transform-origin:0 11px}',
        '@keyframes thrusterPulse{0%{transform:scaleY(0.85);opacity:0.8}100%{transform:scaleY(1.28);opacity:1}}',
        f'.prog{{transform-origin:0 0;transform:scaleX(0);animation:progGrow {dur_ms}ms linear infinite}}',
    ]

    # Ship X keyframes + Laser bolts + Bubble pops + Sparks
    ship_kf = [f'0%{{transform:translate({grid_w / 2:.1f}px,{ship_y:.1f}px)}}']
    prog_kf = ['0%{transform:scaleX(0)}']
    bubble_els: List[str] = []
    pop_els: List[str] = []
    laser_els: List[str] = []
    spark_els: List[str] = []

    for idx, c in enumerate(targets):
        t0 = t_start + idx * slot
        t_arrive = t0 + slot * 0.34
        t_fire = t0 + slot * 0.38
        t_hit = t0 + slot * 0.88
        t_ring_end = min(98.5, t_hit + 2.2)
        t_gone = min(98.5, t_hit + 0.55)
        cid = f"s{idx}"

        # Ship glides smoothly to column and briefly locks while firing
        ship_kf.append(f'{t_arrive:.2f}%,{t_fire + slot * 0.14:.2f}%{{transform:translate({c.cx:.1f}px,{ship_y:.1f}px)}}')
        # Progress bar increments on each bubble hit
        prog_ratio = (idx + 1) / n_t
        prog_kf.append(f'{t_hit:.2f}%{{transform:scaleX({prog_ratio:.3f})}}')

        # Plasma laser bolt flying vertically from ship nose to bubble center
        y_start = ship_y - 16.0
        y_end = c.cy
        css.append(
            f'@keyframes lz{cid}{{'
            f'0%,{max(0.0, t_fire - 0.04):.2f}%{{transform:translate({c.cx:.1f}px,{y_start:.1f}px);opacity:0}}'
            f'{t_fire:.2f}%{{transform:translate({c.cx:.1f}px,{y_start:.1f}px);opacity:1}}'
            f'{t_hit:.2f}%{{transform:translate({c.cx:.1f}px,{y_end:.1f}px);opacity:1}}'
            f'{min(99.5, t_hit + 0.16):.2f}%,100%{{transform:translate({c.cx:.1f}px,{y_end:.1f}px);opacity:0}}}}'
            f'.lz{cid}{{animation-name:lz{cid}}}'
        )
        laser_els.append(
            f'<g class="lz lz{cid}">'
            f'<rect x="-4.5" y="-10" width="9" height="42" rx="4.5" fill="#00F5FF" opacity="0.28"/>'
            f'<rect x="-1.7" y="-12" width="3.4" height="38" rx="1.7" fill="url(#laser-grad)"/>'
            f'<circle cx="0" cy="-10" r="2.7" fill="#FFFFFF"/>'
            f'</g>'
        )

        # Bubble pop animation
        cfg = theme["bubbles"][c.level_key]
        css.append(
            f'@keyframes bb{cid}{{'
            f'0%,{max(0.0, t_hit - 0.14):.2f}%{{transform:scale(1);opacity:1}}'
            f'{t_hit:.2f}%{{transform:scale(1.42);opacity:1}}'
            f'{min(99.0, t_hit + 0.22):.2f}%{{transform:scale(0.1);opacity:0.5}}'
            f'{t_gone:.2f}%,98.6%{{transform:scale(0);opacity:0}}'
            f'100%{{transform:scale(1);opacity:1}}}}'
            f'.bb{cid}{{animation-name:bb{cid}}}'
        )
        css.append(
            f'@keyframes pp{cid}{{'
            f'0%,{max(0.0, t_hit - 0.04):.2f}%{{transform:scale(0.4);opacity:0}}'
            f'{t_hit:.2f}%{{transform:scale(0.95);opacity:0.98}}'
            f'{t_ring_end:.2f}%,100%{{transform:scale(2.55);opacity:0}}}}'
            f'.pp{cid}{{animation-name:pp{cid}}}'
        )
        # 4 tiny sparks flying diagonally on impact
        for si, (dx, dy) in enumerate([(-11, -10), (11, -10), (-12, 9), (12, 9)]):
            css.append(
                f'@keyframes sp{cid}_{si}{{'
                f'0%,{max(0.0, t_hit - 0.02):.2f}%{{transform:translate(0px,0px) scale(0.4);opacity:0}}'
                f'{t_hit:.2f}%{{transform:translate(0px,0px) scale(1);opacity:1}}'
                f'{min(99.5, t_hit + 1.45):.2f}%,100%{{transform:translate({dx}px,{dy}px) scale(0);opacity:0}}}}'
                f'.sp{cid}_{si}{{animation-name:sp{cid}_{si}}}'
            )
            spark_els.append(
                f'<g transform="translate({c.cx:g},{c.cy:g})">'
                f'<circle class="b-spark sp{cid}_{si}" r="1.6" fill="{"#00F5FF" if si % 2 == 0 else "#FF2E97"}"/>'
                f'</g>'
            )

        hi_delay = ((c.col * 11 + c.row * 17) % 36) / 10.0 if c.level >= 3 else None
        bubble_els.append(
            f'<g transform="translate({c.cx:g},{c.cy:g})">'
            f'<g class="b-act bb{cid}">{render_bubble_orb(theme, c.level_key, hi_delay)}</g>'
            f'</g>'
        )
        pop_els.append(
            f'<g transform="translate({c.cx:g},{c.cy:g})">'
            f'<circle class="b-pop pp{cid}" r="{cfg["r"]:.2f}" stroke="{cfg["glow"]}"/>'
            f'</g>'
        )

    ship_kf.append(f'96%,100%{{transform:translate({grid_w / 2:.1f}px,{ship_y:.1f}px)}}')
    prog_kf.append('98%,100%{transform:scaleX(1)}')
    css.append(f'@keyframes shipMove{{{"".join(ship_kf)}}}')
    css.append(f'@keyframes progGrow{{{"".join(prog_kf)}}}')

    socket_els = [render_empty_socket(theme, c.cx, c.cy) for c in cells]
    defs = build_common_defs(theme, card_x, card_y, card_w, card_h, include_snake=False)
    defs.append(
        '<linearGradient id="ss-prog-grad" x1="0%" y1="0%" x2="100%" y2="0%">'
        '<stop offset="0%" stop-color="#059669"/>'
        '<stop offset="50%" stop-color="#00F5A0"/>'
        '<stop offset="100%" stop-color="#00F5FF"/>'
        '</linearGradient>'
    )

    # Futuristic sleek cyber starfighter
    starfighter = (
        f'<g class="ship" transform="translate({grid_w / 2:.1f},{ship_y:.1f})">'
        # Soft ambient engine/shield aura
        '<circle r="19" fill="#00F5FF" opacity="0.10"/>'
        # Twin glowing plasma thruster flames
        '<g class="thruster">'
        '<ellipse cx="-6.2" cy="15.5" rx="2.7" ry="7.2" fill="url(#thruster-glow)"/>'
        '<ellipse cx="6.2" cy="15.5" rx="2.7" ry="7.2" fill="url(#thruster-glow)"/>'
        '<ellipse cx="0" cy="14.5" rx="3.0" ry="6.2" fill="#00F5FF" opacity="0.65"/>'
        '</g>'
        # Swept delta wings
        '<path d="M 0 -11 L 16 10 L 11 12 L 5 6 L -5 6 L -11 12 L -16 10 Z" fill="url(#ship-wing)" stroke="#E0FFFF" stroke-opacity="0.7" stroke-width="0.7"/>'
        # Twin wingtip neon cannons
        '<rect x="-13.6" y="0" width="2.4" height="10" rx="1.2" fill="#00F5FF"/>'
        '<rect x="11.2" y="0" width="2.4" height="10" rx="1.2" fill="#00F5FF"/>'
        '<circle cx="-12.4" cy="0" r="1.4" fill="#FFFFFF"/>'
        '<circle cx="12.4" cy="0" r="1.4" fill="#FFFFFF"/>'
        # Main aerodynamic fuselage
        '<path d="M 0 -15 L 5.6 5 L 3.8 11 L -3.8 11 L -5.6 5 Z" fill="url(#ship-hull)" stroke="#FFFFFF" stroke-opacity="0.85" stroke-width="0.7"/>'
        # Glowing cockpit visor
        '<ellipse cx="0" cy="-2.2" rx="2.3" ry="5.0" fill="#0A1020" stroke="#00F5FF" stroke-width="0.8"/>'
        '<ellipse cx="-0.6" cy="-3.4" rx="0.9" ry="2.2" fill="#FFFFFF" opacity="0.75"/>'
        '</g>'
    )

    # Progress bar capsule
    progress_bar = (
        f'<rect x="0" y="{bar_y}" width="{grid_w:.0f}" height="12" rx="6" ry="6" '
        f'fill="{theme["track_bg"]}" stroke="{theme["track_stroke"]}" stroke-width="0.8"/>'
        f'<clipPath id="ss-bar-clip"><rect x="1" y="{bar_y + 1}" width="{grid_w - 2:.0f}" height="10" rx="5" ry="5"/></clipPath>'
        f'<g clip-path="url(#ss-bar-clip)">'
        f'<rect class="prog" x="1" y="{bar_y + 1}" width="{grid_w - 2:.0f}" height="10" fill="url(#ss-prog-grad)"/>'
        f'</g>'
    )

    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{vb_x} {vb_y} {vb_w} {vb_h}" width="{vb_w}" height="{vb_h}">',
        '<desc>Futuristic 3D Bubble Space Shooter — GitHub contribution graph rendered as glossy neon bubbles</desc>',
        f'<defs>{"".join(defs)}</defs>',
        f'<style>{"".join(css)}</style>',
        f'<rect class="card-border" x="{card_x}" y="{card_y}" width="{card_w}" height="{card_h}" rx="18" ry="18"/>',
        '<g clip-path="url(#card-clip)">',
        f'<rect x="{card_x}" y="{card_y}" width="{card_w}" height="{card_h}" fill="url(#neb-a)"/>',
        f'<rect x="{card_x}" y="{card_y}" width="{card_w}" height="{card_h}" fill="url(#neb-b)"/>',
        f'<rect x="{card_x}" y="{card_y}" width="{card_w}" height="{card_h}" fill="url(#neb-c)"/>',
        f'<rect x="{card_x}" y="{card_y}" width="{card_w}" height="{card_h}" fill="url(#dot-grid)"/>',
        f'<g class="layer-stars">{"".join(stars)}</g>',
        f'<rect class="scanner" x="0" y="{card_y}" width="110" height="{card_h}" fill="url(#scan-grad)"/>',
        '</g>',
        f'<line x1="0" y1="-24" x2="{grid_w:.0f}" y2="-24" stroke="{theme["track_stroke"]}" stroke-width="0.8"/>',
        render_hud_brackets(theme, card_x, card_y, card_w, card_h),
        f'<circle class="live-dot" cx="6" cy="-36" r="3.4" fill="{theme["live_dot"]}"/>',
        f'<circle class="live-dot" cx="6" cy="-36" r="6.2" fill="{theme["live_dot"]}" opacity="0.22"/>',
        f'<text x="16" y="-32.5" font-family="ui-monospace,SFMono-Regular,Menlo,Monaco,Consolas,monospace" '
        f'font-size="10.5" font-weight="700" letter-spacing="1.8" fill="{theme["text_primary"]}">'
        f'SPACE.SHOOTER <tspan fill="{theme["accent"]}">//</tspan> BUBBLE MATRIX</text>',
        f'<text x="275" y="-32.5" font-family="ui-monospace,SFMono-Regular,Menlo,Monaco,Consolas,monospace" '
        f'font-size="9" letter-spacing="1.1" fill="{theme["text_muted"]}">'
        f'· {total_contrib} CONTR · {len(active)} TARGETS</text>',
        render_legend(theme, legend_x_start=grid_w - 106, y=-36),
        f'<g class="layer-sockets">{"".join(socket_els)}</g>',
        f'<g class="layer-bubbles">{"".join(bubble_els)}</g>',
        f'<g class="layer-lasers">{"".join(laser_els)}</g>',
        f'<g class="layer-pops">{"".join(pop_els)}</g>',
        f'<g class="layer-sparks">{"".join(spark_els)}</g>',
        starfighter,
        f'<g class="layer-progress">{progress_bar}</g>',
        f'<text x="4" y="{bar_y + 22:.0f}" font-family="ui-monospace,SFMono-Regular,Menlo,Monaco,Consolas,monospace" '
        f'font-size="8.2" letter-spacing="1.4" fill="{theme["text_muted"]}">BUBBLES CLEARED</text>',
        f'<text x="{grid_w - 4:.0f}" y="{bar_y + 22:.0f}" text-anchor="end" font-family="ui-monospace,SFMono-Regular,Menlo,Monaco,Consolas,monospace" '
        f'font-size="8.2" letter-spacing="1.4" fill="{theme["accent"]}">STARFIGHTER v2.0 · ONLINE</text>',
        '</svg>',
    ]
    return "".join(parts)


# ---------------------------------------------------------------------------
# 2. Futuristic 3D Bubble Matrix & Liquid Cyber-Snake SVG Generator
# ---------------------------------------------------------------------------

def plan_snake_path(n_weeks: int, n_rows: int, cells: List[GridCell]) -> Tuple[List[Tuple[int, int]], Dict[Tuple[int, int], int]]:
    """Build a crisp, natural-looking grid path that eats every active bubble
    (level 1 -> 4 priority, nearest neighbor BFS!) and loops cleanly back to start.
    """
    active_map: Dict[Tuple[int, int], int] = {(c.col, c.row): c.level for c in cells if c.level > 0}
    remaining = set(active_map.keys())
    min_c, max_c = 0, n_weeks - 1
    min_r, max_r = -1, n_rows - 1  # Allow gliding along the top margin row -1

    def bfs_path(start: Tuple[int, int], targets: set, avoid: set) -> Optional[List[Tuple[int, int]]]:
        q = collections.deque([(start, [])])
        seen = {start}
        while q:
            pos, p = q.popleft()
            if pos in targets:
                return p
            cx, cy = pos
            for dx, dy in ((1, 0), (0, 1), (-1, 0), (0, -1)):
                nx, ny = cx + dx, cy + dy
                if min_c <= nx <= max_c and min_r <= ny <= max_r and (nx, ny) not in seen:
                    if (nx, ny) in avoid and (nx, ny) not in targets:
                        continue
                    seen.add((nx, ny))
                    q.append(((nx, ny), p + [(nx, ny)]))
        return None

    cur = (0, -1)
    path: List[Tuple[int, int]] = [cur]
    eat_tick: Dict[Tuple[int, int], int] = {}

    for lv in (1, 2, 3, 4):
        tier_targets = {pt for pt, l in active_map.items() if l == lv and pt in remaining}
        higher = {pt for pt, l in active_map.items() if l > lv and pt in remaining}
        while tier_targets:
            step = bfs_path(cur, tier_targets, higher)
            if step is None:
                step = bfs_path(cur, tier_targets, set())
            if not step:
                break
            for pt in step:
                path.append(pt)
                if pt in remaining and active_map[pt] <= lv:
                    eat_tick[pt] = len(path) - 1
                    remaining.remove(pt)
                    tier_targets.discard(pt)
                elif pt in remaining:
                    # Passed over a higher-tier bubble during fallback
                    eat_tick[pt] = len(path) - 1
                    remaining.remove(pt)
            cur = path[-1]

    # Return cleanly to start for seamless loop
    home = bfs_path(cur, {(0, -1)}, set())
    if home:
        path.extend(home[:-1])
    return path, eat_tick


def compress_snake_kf(path: List[Tuple[int, int]], lag: float) -> Tuple[str, Tuple[float, float]]:
    n = len(path)
    raw_pts: List[Tuple[float, float, float]] = []
    for i in range(n):
        prev_pt = path[(i - 1) % n]
        cur_pt = path[i]
        next_pt = path[(i + 1) % n]
        if (cur_pt[0] - prev_pt[0], cur_pt[1] - prev_pt[1]) != (next_pt[0] - cur_pt[0], next_pt[1] - cur_pt[1]):
            raw_pts.append(((i + lag) % n, cur_pt[0] * 16.0 + 8.0, cur_pt[1] * 16.0 + 8.0))
    raw_pts.sort(key=lambda it: it[0])
    if not raw_pts:
        x0, y0 = path[0][0] * 16.0 + 8.0, path[0][1] * 16.0 + 8.0
        return f"0%,100%{{transform:translate({x0:g}px,{y0:g}px)}}", (x0, y0)
    last_i, last_x, last_y = raw_pts[-1]
    first_i, first_x, first_y = raw_pts[0]
    gap = (n - last_i) + first_i
    frac = (n - last_i) / gap if gap > 0 else 0.0
    zero_pt = (round(last_x + (first_x - last_x) * frac, 1), round(last_y + (first_y - last_y) * frac, 1))
    all_pts = [(0.0, zero_pt)]
    for si, px, py in raw_pts:
        pct = round((si / n) * 100.0, 2)
        if 0.0 < pct < 100.0:
            all_pts.append((pct, (round(px, 1), round(py, 1))))
    all_pts.append((100.0, zero_pt))
    groups: Dict[Tuple[float, float], List[str]] = {}
    order: List[Tuple[float, float]] = []
    for pct, pt in all_pts:
        sel_p = f"{pct:.2f}".rstrip("0").rstrip(".") + "%"
        if pt not in groups:
            groups[pt] = []
            order.append(pt)
        if sel_p not in groups[pt]:
            groups[pt].append(sel_p)
    return "".join(f"{','.join(groups[pt])}{{transform:translate({pt[0]:g}px,{pt[1]:g}px)}}" for pt in order), zero_pt


def build_head_rot_kf(path: List[Tuple[int, int]]) -> Tuple[str, int]:
    n = len(path)
    angles = []
    last_a = 0
    for i in range(n):
        nxt = path[(i + 1) % n]
        cur = path[i]
        dx, dy = nxt[0] - cur[0], nxt[1] - cur[1]
        if abs(dx) >= abs(dy) and dx != 0:
            last_a = 0 if dx > 0 else 180
        elif dy != 0:
            last_a = 90 if dy > 0 else -90
        angles.append(last_a)
    parts = [f"0%{{transform:rotate({angles[0]}deg)}}"]
    prev = angles[0]
    for i in range(1, n):
        if angles[i] != prev:
            p_prev = max(0.0, (i / n) * 100.0 - 0.02)
            p_cur = (i / n) * 100.0
            parts.append(f"{p_prev:.2f}%{{transform:rotate({prev}deg)}}")
            parts.append(f"{p_cur:.2f}%{{transform:rotate({angles[i]}deg)}}")
            prev = angles[i]
    parts.append(f"100%{{transform:rotate({prev}deg)}}")
    return "".join(parts), angles[0]


def build_snake_svg(total_contrib: int, n_weeks: int, cells: List[GridCell], mode: str) -> str:
    theme = THEMES[mode]
    n_rows = 7
    grid_w = n_weeks * 16.0
    path, eat_tick = plan_snake_path(n_weeks, n_rows, cells)
    n_ticks = max(1, len(path))
    dur_ms = max(24000, min(42000, n_ticks * 105))

    vb_x, vb_y, vb_w, vb_h = -28, -60, int(grid_w + 56), 240
    card_x, card_y, card_w, card_h = -22, -54, grid_w + 44, 228

    active = [c for c in cells if c.level > 0]
    css = [
        '.card-border{stroke:url(#border-grad);stroke-width:1.4;fill:url(#bg-grad)}',
        '.live-dot{animation:livePulse 1.8s ease-in-out infinite}',
        '@keyframes livePulse{0%,100%{opacity:1}50%{opacity:0.35}}',
        '.scanner{animation:scanSweep 8.5s ease-in-out infinite}',
        '@keyframes scanSweep{0%{transform:translateX(-120px);opacity:0}12%{opacity:1}88%{opacity:1}100%{transform:translateX(940px);opacity:0}}',
        f'.b-act{{animation:none {dur_ms}ms linear infinite;transform-origin:0 0}}',
        f'.b-pop{{fill:none;stroke-width:1.6;opacity:0;animation:none {dur_ms}ms linear infinite;transform-origin:0 0}}',
        '.b-shimmer{animation:bubShimmer 3.8s ease-in-out infinite}',
        '@keyframes bubShimmer{0%,100%{opacity:0.78}50%{opacity:1}}',
        f'.sn{{animation:none linear {dur_ms}ms infinite}}',
        f'.sh-dir{{animation:shDir linear {dur_ms}ms infinite;transform-origin:0 0}}',
        '.sh-aura{animation:headAura 1.4s ease-in-out infinite}',
        '@keyframes headAura{0%,100%{opacity:0.55}50%{opacity:0.9}}',
        '.sh-tongue{animation:tongueFlick 2.2s ease-in-out infinite}',
        '@keyframes tongueFlick{0%,72%,100%{opacity:0}78%,90%{opacity:0.95}}',
        f'.prog{{transform-origin:0 0;transform:scaleX(0);animation:snProg {dur_ms}ms linear infinite}}',
    ]

    socket_els = [render_empty_socket(theme, c.cx, c.cy) for c in cells]
    bubble_els: List[str] = []
    pop_els: List[str] = []
    eat_events = []

    for idx, c in enumerate(active):
        tick = eat_tick.get((c.col, c.row), int(n_ticks * 0.9))
        t = (tick / n_ticks) * 100.0
        eat_events.append(t)
        cid = f"c{idx}"
        t_pre = max(0.0, t - 0.16)
        t_hit = max(0.0, t - 0.04)
        t_burst = min(100.0, t + 0.18)
        t_gone = min(100.0, t + 0.42)
        t_ring_end = min(100.0, t + 1.35)
        css.append(
            f'@keyframes b{cid}{{0%,{t_pre:.2f}%{{transform:scale(1);opacity:1}}'
            f'{t_hit:.2f}%{{transform:scale(1.36);opacity:1}}'
            f'{t_burst:.2f}%{{transform:scale(0.12);opacity:0.55}}'
            f'{t_gone:.2f}%,99.3%{{transform:scale(0);opacity:0}}100%{{transform:scale(1);opacity:1}}}}'
            f'.b{cid}{{animation-name:b{cid}}}'
        )
        css.append(
            f'@keyframes p{cid}{{0%,{t_hit:.2f}%{{transform:scale(0.5);opacity:0}}'
            f'{t:.2f}%{{transform:scale(0.95);opacity:0.95}}'
            f'{t_ring_end:.2f}%,100%{{transform:scale(2.35);opacity:0}}}}'
            f'.p{cid}{{animation-name:p{cid}}}'
        )
        hi_delay = ((c.col * 11 + c.row * 17) % 36) / 10.0 if c.level >= 3 else None
        bubble_els.append(
            f'<g transform="translate({c.cx:g},{c.cy:g})">'
            f'<g class="b-act b{cid}">{render_bubble_orb(theme, c.level_key, hi_delay)}</g>'
            f'</g>'
        )
        cfg = theme["bubbles"][c.level_key]
        pop_els.append(
            f'<g transform="translate({c.cx:g},{c.cy:g})">'
            f'<circle class="b-pop p{cid}" r="{cfg["r"]:.2f}" stroke="{cfg["glow"]}"/>'
            f'</g>'
        )

    eat_events.sort()
    prog_kf = ['0%{transform:scaleX(0)}']
    for i, te in enumerate(eat_events):
        prog_kf.append(f'{te:.2f}%{{transform:scaleX({(i + 1) / max(1, len(eat_events)):.3f})}}')
    prog_kf.append('99%,100%{transform:scaleX(1)}')
    css.append(f'@keyframes snProg{{{"".join(prog_kf)}}}')

    # Liquid 12-segment plasma cyber-snake
    n_segs = len(theme["snake_palette"])
    radii = [7.5] + [round(7.0 - (i - 1) * (4.4 / max(1, n_segs - 2)), 2) for i in range(1, n_segs)]
    head_rot_kf, head_init_ang = build_head_rot_kf(path)
    css.append(f'@keyframes shDir{{{head_rot_kf}}}')

    seg_markup: List[str] = []
    for i in range(n_segs - 1, -1, -1):
        kf, (sx, sy) = compress_snake_kf(path, lag=i * 0.42)
        css.append(f'@keyframes sn{i}{{{kf}}}.sn.sn{i}{{transform:translate({sx:g}px,{sy:g}px);animation-name:sn{i}}}')
        r = radii[i]
        glow_op = max(0.18, 0.58 - i * 0.036)
        if i == 0:
            seg_markup.append(
                f'<g class="sn sn0">'
                f'<circle class="sh-aura" r="{r + 4.8:.1f}" fill="url(#sn-glow-0)" opacity="0.72"/>'
                f'<g class="sh-dir" transform="rotate({head_init_ang})">'
                f'<path class="sh-tongue" d="M {r - 0.5:.1f} 0 L {r + 5.2:.1f} 0 M {r + 3.2:.1f} -1.8 L {r + 5.6:.1f} 0 L {r + 3.2:.1f} 1.8" '
                f'stroke="#FF2E97" stroke-width="1.2" stroke-linecap="round" fill="none"/>'
                f'<path d="M -2.2 -{r - 0.8:.1f} L -6.8 -{r + 1.6:.1f} L -4.2 -2.2 Z" fill="{theme["snake_head_mid"]}" opacity="0.82"/>'
                f'<path d="M -2.2 {r - 0.8:.1f} L -6.8 {r + 1.6:.1f} L -4.2 2.2 Z" fill="{theme["snake_head_mid"]}" opacity="0.82"/>'
                f'<ellipse cx="0.6" cy="0" rx="{r + 0.9:.1f}" ry="{r - 0.3:.1f}" fill="url(#sn-grad-0)" stroke="#FFFFFF" stroke-opacity="0.78" stroke-width="0.9"/>'
                f'<ellipse cx="-0.4" cy="-2.7" rx="3.8" ry="1.45" fill="#FFFFFF" opacity="0.58"/>'
                f'<rect x="1.8" y="-4.1" width="3.9" height="8.2" rx="1.9" fill="{theme["snake_eye_glow"]}" opacity="0.58"/>'
                f'<circle cx="3.7" cy="-2.25" r="1.45" fill="{theme["snake_eye"]}"/>'
                f'<circle cx="3.7" cy="2.25" r="1.45" fill="{theme["snake_eye"]}"/>'
                f'<circle cx="4.15" cy="-2.25" r="0.65" fill="{theme["snake_head_mid"]}"/>'
                f'<circle cx="4.15" cy="2.25" r="0.65" fill="{theme["snake_head_mid"]}"/>'
                f'</g></g>'
            )
        else:
            seg_markup.append(
                f'<g class="sn sn{i}">'
                f'<circle r="{r + 2.8:.1f}" fill="url(#sn-glow-{i})" opacity="{glow_op:.2f}"/>'
                f'<circle r="{r:.2f}" fill="url(#sn-grad-{i})" stroke="#FFFFFF" stroke-opacity="{max(0.22, 0.58 - i * 0.03):.2f}" stroke-width="0.6"/>'
                f'<ellipse cx="{-r * 0.28:.2f}" cy="{-r * 0.30:.2f}" rx="{r * 0.36:.2f}" ry="{r * 0.19:.2f}" '
                f'transform="rotate(-35 {-r * 0.28:.2f} {-r * 0.30:.2f})" fill="#FFFFFF" opacity="{max(0.25, 0.65 - i * 0.035):.2f}"/>'
                f'</g>'
            )

    defs = build_common_defs(theme, card_x, card_y, card_w, card_h, include_snake=True)
    defs.append(
        '<linearGradient id="sn-prog-grad" x1="0%" y1="0%" x2="100%" y2="0%">'
        '<stop offset="0%" stop-color="#059669"/>'
        '<stop offset="55%" stop-color="#00F5A0"/>'
        '<stop offset="100%" stop-color="#00F5FF"/>'
        '</linearGradient>'
    )

    progress_bar = (
        f'<rect x="0" y="141" width="{grid_w:.0f}" height="12" rx="6" ry="6" '
        f'fill="{theme["track_bg"]}" stroke="{theme["track_stroke"]}" stroke-width="0.8"/>'
        f'<clipPath id="sn-bar-clip"><rect x="1" y="142" width="{grid_w - 2:.0f}" height="10" rx="5" ry="5"/></clipPath>'
        f'<g clip-path="url(#sn-bar-clip)">'
        f'<rect class="prog" x="1" y="142" width="{grid_w - 2:.0f}" height="10" fill="url(#sn-prog-grad)"/>'
        f'</g>'
    )

    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{vb_x} {vb_y} {vb_w} {vb_h}" width="{vb_w}" height="{vb_h}">',
        f'<desc>Futuristic 3D Bubble Contribution Snake ({mode} theme)</desc>',
        f'<defs>{"".join(defs)}</defs>',
        f'<style>{"".join(css)}</style>',
        f'<rect class="card-border" x="{card_x}" y="{card_y}" width="{card_w}" height="{card_h}" rx="18" ry="18"/>',
        '<g clip-path="url(#card-clip)">',
        f'<rect x="{card_x}" y="{card_y}" width="{card_w}" height="{card_h}" fill="url(#neb-a)"/>',
        f'<rect x="{card_x}" y="{card_y}" width="{card_w}" height="{card_h}" fill="url(#neb-b)"/>',
        f'<rect x="{card_x}" y="{card_y}" width="{card_w}" height="{card_h}" fill="url(#neb-c)"/>',
        f'<rect x="{card_x}" y="{card_y}" width="{card_w}" height="{card_h}" fill="url(#dot-grid)"/>',
        f'<rect class="scanner" x="0" y="{card_y}" width="110" height="{card_h}" fill="url(#scan-grad)"/>',
        '</g>',
        f'<line x1="0" y1="-24" x2="{grid_w:.0f}" y2="-24" stroke="{theme["track_stroke"]}" stroke-width="0.8"/>',
        render_hud_brackets(theme, card_x, card_y, card_w, card_h),
        f'<circle class="live-dot" cx="6" cy="-36" r="3.4" fill="{theme["live_dot"]}"/>',
        f'<circle class="live-dot" cx="6" cy="-36" r="6.2" fill="{theme["live_dot"]}" opacity="0.22"/>',
        f'<text x="16" y="-32.5" font-family="ui-monospace,SFMono-Regular,Menlo,Monaco,Consolas,monospace" '
        f'font-size="10.5" font-weight="700" letter-spacing="1.8" fill="{theme["text_primary"]}">'
        f'NEURAL.CONTRIB <tspan fill="{theme["accent"]}">//</tspan> BUBBLE MATRIX</text>',
        f'<text x="275" y="-32.5" font-family="ui-monospace,SFMono-Regular,Menlo,Monaco,Consolas,monospace" '
        f'font-size="9" letter-spacing="1.1" fill="{theme["text_muted"]}">'
        f'· {total_contrib} CONTR · {len(active)} ACTIVE NODES</text>',
        render_legend(theme, legend_x_start=grid_w - 106, y=-36),
        f'<g class="layer-sockets">{"".join(socket_els)}</g>',
        f'<g class="layer-bubbles">{"".join(bubble_els)}</g>',
        f'<g class="layer-pops">{"".join(pop_els)}</g>',
        f'<g class="layer-progress">{progress_bar}</g>',
        f'<text x="4" y="164" font-family="ui-monospace,SFMono-Regular,Menlo,Monaco,Consolas,monospace" '
        f'font-size="8.2" letter-spacing="1.4" fill="{theme["text_muted"]}">HARVEST PROGRESS</text>',
        f'<text x="{grid_w - 4:.0f}" y="164" text-anchor="end" font-family="ui-monospace,SFMono-Regular,Menlo,Monaco,Consolas,monospace" '
        f'font-size="8.2" letter-spacing="1.4" fill="{theme["accent"]}">CYBER-SNAKE v2.0 · ONLINE</text>',
        f'<g class="layer-snake">{"".join(seg_markup)}</g>',
        '</svg>',
    ]
    return "".join(parts)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--username", default=os.environ.get("GITHUB_REPOSITORY_OWNER", "vivek9369"))
    parser.add_argument("--data-file", help="Optional cached GitHub GraphQL JSON file")
    parser.add_argument("--out-dir", default="assets", help="Output directory for SVG files")
    args = parser.parse_args()

    if args.data_file:
        data = json.loads(Path(args.data_file).read_text(encoding="utf-8"))
    else:
        token = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
        if not token:
            raise SystemExit("Missing GITHUB_TOKEN or GH_TOKEN (or pass --data-file)")
        data = fetch_contributions_graphql(args.username, token)

    total, n_weeks, cells = parse_calendar(data)
    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    ss_svg = build_space_shooter_svg(total, n_weeks, cells)
    (out_dir / "space-shooter-bubbles.svg").write_text(ss_svg, encoding="utf-8")

    sn_dark = build_snake_svg(total, n_weeks, cells, "dark")
    (out_dir / "snake-dark.svg").write_text(sn_dark, encoding="utf-8")

    sn_light = build_snake_svg(total, n_weeks, cells, "light")
    (out_dir / "snake-light.svg").write_text(sn_light, encoding="utf-8")

    print(f"Generated for @{args.username} ({total} contributions, {n_weeks} weeks):")
    for fn in ("space-shooter-bubbles.svg", "snake-dark.svg", "snake-light.svg"):
        p = out_dir / fn
        print(f"  {p} ({p.stat().st_size:,} bytes)")


if __name__ == "__main__":
    main()
