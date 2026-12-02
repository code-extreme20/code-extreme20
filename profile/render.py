#!/usr/bin/env python3
"""Generate animated SVG profile cards for Harsh Sharma (code-extreme20).

Every card is self-contained for GitHub's SVG image sandbox:
- No JavaScript; only inline CSS keyframes and SMIL animations.
- Bricolage Grotesque (500/700/800) and Fragment Mono subsetted per card with
  fontTools to exact used characters and embedded as base64 WOFF data URIs.
- Text widths measured directly from each font's hmtx table for exact layout.
- Brand icons sourced from profile/icons.json (simple-icons vector paths).
- Supports prefers-reduced-motion and STATIC=1 for final-frame rendering.
"""

from __future__ import annotations

import base64
import html
import io
import json
import math
import os
import random
import re
import urllib.error
import urllib.request
import xml.etree.ElementTree as ET
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from typing import Any

from fontTools.subset import Options as SubsetOptions
from fontTools.subset import Subsetter
from fontTools.ttLib import TTFont
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent
CARDS_DIR = ROOT / "cards"
FONTS_DIR = ROOT / "fonts"
ICONS_PATH = ROOT / "icons.json"

USERNAME = os.environ.get("GITHUB_USERNAME", "code-extreme20")
STATIC_MODE = os.environ.get("STATIC", "0") == "1"

# Strict palette (charcoal + warm accents; never purple or cyan neon)
BG = "#0F1012"
SURFACE = "#16181C"
SURFACE_ALT = "#1C1E22"
BORDER = "#26292E"
TEXT = "#F3EEE6"
MUTED = "#A29C94"
TANGERINE = "#FF8A3D"
BUTTER = "#FFD45C"
SAGE = "#8FD694"
BLUSH = "#FF9EB1"
HEAT = ["#1C1E22", "#2E4429", "#4C7A38", "#8FD694", "#FFD45C", "#FF8A3D"]
SOLID_ACCENTS = [TANGERINE, BLUSH, SAGE, BUTTER]
WARM_CHART_PALETTE = [TANGERINE, BUTTER, SAGE, BLUSH, "#D9A87E", "#6F9B76", "#C97B63"]

# Personal & portfolio configuration
PROFILE: dict[str, Any] = {
    "name": "Harsh Sharma",
    "username": USERNAME,
    "roles": [
        "Full-Stack Developer",
        "Competitive Programmer",
        "Open-Source Builder",
        "AI & Data Science",
    ],
    "college": "St Wilfred's PG College · 2024–2027",
    "location": "Rajasthan, India",
    "learning": "AI & Data Science",
    "status": "shipping",
    "header_orbit": [
        "react",
        "nextdotjs",
        "javascript",
        "nodedotjs",
        "express",
        "mongodb",
        "tailwindcss",
        "git",
    ],
    "chat": [
        ("who are you & where are you based?", "q"),
        ("Hey! I'm Harsh Sharma — a full-stack developer based in Rajasthan, India.", "a"),
        ("where do you study & what are you learning?", "q"),
        ("St Wilfred's PG College (2024–2027), diving deep into AI & Data Science.", "a"),
        ("what's your go-to stack for shipping apps?", "q"),
        ("React, Next.js & Tailwind on the front; Node, Express, MongoDB & MySQL on the back.", "a"),
        ("what are you building lately?", "q"),
        ("Products like Voxify, NESTRO & Finora, plus daily DSA and open-source.", "a"),
    ],
    "rings": [
        {
            "title": "01 // FRONTEND & UI",
            "color": TANGERINE,
            "dir": 1,
            "dur": 24,
            "tilt": -13,
            "tools": [
                "html5", "css3", "javascript", "typescript",
                "react", "nextdotjs", "tailwindcss", "bootstrap",
                "redux", "vite", "sass", "figma",
            ],
        },
        {
            "title": "02 // BACKEND, DATA & AI",
            "color": BUTTER,
            "dir": -1,
            "dur": 28,
            "tilt": 11,
            "tools": [
                "nodedotjs", "express", "mongodb", "mysql",
                "postgresql", "sqlite", "jsonwebtokens", "python",
                "numpy", "pandas", "scikitlearn", "cplusplus",
            ],
        },
        {
            "title": "03 // TOOLS & DEPLOY",
            "color": SAGE,
            "dir": 1,
            "dur": 26,
            "tilt": -13,
            "tools": [
                "git", "github", "postman", "vscode",
                "vercel", "netlify", "npm", "docker",
                "linux", "jupyter", "openapiinitiative", "cloudflare",
            ],
        },
    ],
    "cp": [
        {
            "slug": "leetcode",
            "name": "LeetCode",
            "handle": "@code-extreme20",
            "metric": "320+ Solved",
            "sub": "1,640 Rating · Top 18%",
            "progress": 0.72,
            "color": TANGERINE,
            "sample": True,
        },
        {
            "slug": "codechef",
            "name": "CodeChef",
            "handle": "@code_extreme20",
            "metric": "3★ · 1,625",
            "sub": "Div 2 · 180+ Problems",
            "progress": 0.65,
            "color": BLUSH,
            "sample": True,
        },
        {
            "slug": "geeksforgeeks",
            "name": "GeeksforGeeks",
            "handle": "@codeextreme20",
            "metric": "240+ Solved",
            "sub": "Score 780 · DSA Streak",
            "progress": 0.68,
            "color": SAGE,
            "sample": True,
        },
        {
            "slug": "hackerrank",
            "name": "HackerRank",
            "handle": "@code_extreme20",
            "metric": "5★ Problem Solving",
            "sub": "Gold Badges · JS & SQL",
            "progress": 0.84,
            "color": BUTTER,
            "sample": True,
        },
    ],
    "projects": [
        {
            "file": "11a-project-voxify.svg",
            "repo": "Project-1",
            "subtitle": "Voxify · Text-to-Speech",
            "url": "https://github.com/code-extreme20/Project-1",
            "desc": "Voxify is a full-stack Text-to-Speech web application that converts written text into spoken audio.",
            "lang": "JavaScript",
            "tech": [("react", "React"), ("nodedotjs", "Node.js"), ("express", "Express"), ("mongodb", "MongoDB")],
            "color": TANGERINE,
        },
        {
            "file": "11b-project-nestro.svg",
            "repo": "NESTRO",
            "subtitle": "Furniture E-Commerce",
            "url": "https://github.com/code-extreme20/NESTRO",
            "desc": "Full-stack furniture e-commerce store with storefront, admin dashboard, image uploads and order handling.",
            "lang": "JavaScript",
            "tech": [("react", "React"), ("nodedotjs", "Node.js"), ("express", "Express"), ("mongodb", "MongoDB")],
            "color": BLUSH,
        },
        {
            "file": "11c-project-finora.svg",
            "repo": "Finora-Personal-Finanace-Tracker",
            "subtitle": "Finora · MERN Tracker",
            "url": "https://github.com/code-extreme20/Finora-Personal-Finanace-Tracker",
            "desc": "MERN personal finance tracker with JWT auth, transaction CRUD, budgets, analytics, filters and CSV export.",
            "lang": "JavaScript",
            "tech": [("mongodb", "MongoDB"), ("express", "Express"), ("react", "React"), ("nodedotjs", "Node.js")],
            "color": SAGE,
        },
        {
            "file": "11d-project-portfolio.svg",
            "repo": "Portfolio",
            "subtitle": "Delhi Metro Nav UI",
            "url": "https://github.com/code-extreme20/Portfolio",
            "desc": "Complete responsive React portfolio featuring a Delhi Metro-inspired interactive navigation experience.",
            "lang": "React / CSS",
            "tech": [("react", "React"), ("javascript", "JS"), ("css3", "CSS3"), ("tailwindcss", "Tailwind")],
            "color": BUTTER,
        },
    ],
    "links": [
        {"file": "12a-link-github.svg", "label": "GitHub", "slug": "github", "url": "https://github.com/code-extreme20", "accent": TANGERINE},
        {"file": "12b-link-linkedin.svg", "label": "LinkedIn", "slug": "linkedin", "url": "https://www.linkedin.com/in/harsh-sharma-ab51b6324", "accent": BUTTER},
        {"file": "12c-link-email.svg", "label": "Email", "slug": "gmail", "url": "mailto:harshsharmarch@gmail.com", "accent": BLUSH},
        {"file": "12d-link-instagram.svg", "label": "Instagram", "slug": "instagram", "url": "https://www.instagram.com/harsh_x2006", "accent": SAGE},
        {"file": "12e-link-leetcode.svg", "label": "LeetCode", "slug": "leetcode", "url": "https://leetcode.com/u/code-extreme20/", "accent": TANGERINE},
        {"file": "12f-link-codechef.svg", "label": "CodeChef", "slug": "codechef", "url": "https://www.codechef.com/users/code_extreme20", "accent": BUTTER},
        {"file": "12g-link-gfg.svg", "label": "GFG", "slug": "geeksforgeeks", "url": "https://www.geeksforgeeks.org/user/codeextreme20/", "accent": SAGE},
    ],
    "footer": "Thanks for stopping by — let's build something that scales.",
}

FONT_FILES = {
    "bricolage_500": ("Bricolage Grotesque", 500, FONTS_DIR / "bricolage-grotesque-latin-500-normal.woff"),
    "bricolage_700": ("Bricolage Grotesque", 700, FONTS_DIR / "bricolage-grotesque-latin-700-normal.woff"),
    "bricolage_800": ("Bricolage Grotesque", 800, FONTS_DIR / "bricolage-grotesque-latin-800-normal.woff"),
    "mono": ("Fragment Mono", 400, FONTS_DIR / "fragment-mono-latin-400-normal.woff"),
}


def esc(text: Any) -> str:
    """Escape XML entities including ampersands."""
    return html.escape(str(text), quote=True)


def hex_to_rgb(hx: str) -> tuple[int, int, int]:
    hx = hx.lstrip("#")
    return int(hx[0:2], 16), int(hx[2:4], 16), int(hx[4:6], 16)


def rgb_to_hex(r: int, g: int, b: int) -> str:
    return f"#{max(0, min(255, r)):02X}{max(0, min(255, g)):02X}{max(0, min(255, b)):02X}"


def darken_for_cream(hx: str) -> str:
    """Darken very light brand colours so icons read crisply on cream balls."""
    r, g, b = hex_to_rgb(hx)
    luma = (0.2126 * r + 0.7152 * g + 0.0722 * b) / 255.0
    if luma <= 0.56:
        return "#" + hx.lstrip("#").upper()
    factor = 0.50 / max(luma, 0.01)
    return rgb_to_hex(int(r * factor), int(g * factor), int(b * factor))


def shade_hex(hx: str, factor: float) -> str:
    r, g, b = hex_to_rgb(hx)
    return rgb_to_hex(int(r * factor), int(g * factor), int(b * factor))


def lerp_hex(c1: str, c2: str, t: float) -> str:
    r1, g1, b1 = hex_to_rgb(c1)
    r2, g2, b2 = hex_to_rgb(c2)
    t = max(0.0, min(1.0, t))
    return rgb_to_hex(int(r1 + (r2 - r1) * t), int(g1 + (g2 - g1) * t), int(b1 + (b2 - b1) * t))


def heat_color(count: int, max_count: int) -> str:
    if count <= 0:
        return HEAT[0]
    ratio = count / max(max_count, 1)
    if ratio < 0.18:
        return HEAT[1]
    if ratio < 0.38:
        return HEAT[2]
    if ratio < 0.62:
        return HEAT[3]
    if ratio < 0.84:
        return HEAT[4]
    return HEAT[5]


def fmt_num(n: int) -> str:
    if n >= 10000:
        return f"{n / 1000:.1f}k"
    return f"{n:,}"


class FontKit:
    """Loads fonts once, measures widths via hmtx, and subsets WOFF per card."""

    def __init__(self) -> None:
        self.meta: dict[str, dict[str, Any]] = {}
        for key, (family, weight, path) in FONT_FILES.items():
            raw = path.read_bytes()
            tt = TTFont(io.BytesIO(raw))
            cmap = tt.getBestCmap() or {}
            hmtx = tt["hmtx"]
            upem = tt["head"].unitsPerEm
            space_gid = cmap.get(32, ".notdef")
            space_adv = hmtx[space_gid][0] if space_gid in hmtx.metrics else upem * 0.35
            self.meta[key] = {
                "family": family,
                "weight": weight,
                "raw": raw,
                "cmap": cmap,
                "hmtx": hmtx,
                "upem": upem,
                "space_adv": space_adv,
            }

    def measure(self, font_key: str, size: float, text: str, letter_spacing: float = 0.0) -> float:
        m = self.meta[font_key]
        cmap = m["cmap"]
        hmtx = m["hmtx"]
        upem = m["upem"]
        total_units = 0.0
        for ch in text:
            gid = cmap.get(ord(ch))
            if gid and gid in hmtx.metrics:
                total_units += hmtx[gid][0]
            else:
                total_units += m["space_adv"]
        width = (total_units / upem) * size
        if letter_spacing and len(text) > 1:
            width += letter_spacing * (len(text) - 1)
        return width

    def wrap_lines(self, font_key: str, size: float, text: str, max_width: float, max_lines: int = 2) -> list[str]:
        words = text.split()
        lines: list[str] = []
        cur = ""
        for idx, word in enumerate(words):
            cand = f"{cur} {word}".strip() if cur else word
            if self.measure(font_key, size, cand) <= max_width:
                cur = cand
            else:
                if len(lines) + 1 >= max_lines:
                    # Fit ellipsis onto remaining line
                    rem = f"{cur} {' '.join(words[idx:])}".strip()
                    while rem and self.measure(font_key, size, rem + "…") > max_width:
                        rem = rem[:-1].rstrip()
                    lines.append((rem + "…") if rem else "…")
                    return lines
                if cur:
                    lines.append(cur)
                cur = word
        if cur:
            lines.append(cur)
        return lines[:max_lines]

    def subset_woff_b64(self, font_key: str, chars: set[str]) -> str:
        m = self.meta[font_key]
        tt = TTFont(io.BytesIO(m["raw"]))
        opts = SubsetOptions(layout_features=["*"])
        sub = Subsetter(opts)
        text = "".join(sorted(chars | {" "}))
        sub.populate(text=text)
        sub.subset(tt)
        buf = io.BytesIO()
        tt.flavor = "woff"
        tt.save(buf)
        return base64.b64encode(buf.getvalue()).decode("ascii")


class CardCanvas:
    """Builds one SVG card, tracking used font glyphs for per-card WOFF subsetting."""

    def __init__(self, fonts: FontKit, width: int, height: int, bg: str = BG, border: str = BORDER) -> None:
        self.fonts = fonts
        self.width = width
        self.height = height
        self.bg = bg
        self.border = border
        self.used_chars: dict[str, set[str]] = {k: set() for k in FONT_FILES}
        self.defs: list[str] = []
        self.styles: list[str] = []
        self.body: list[str] = []

    def track(self, font_key: str, text: str) -> None:
        self.used_chars[font_key].update(text)

    def text_el(
        self,
        font_key: str,
        x: float,
        y: float,
        content: str,
        size: float,
        fill: str = TEXT,
        anchor: str = "start",
        extra: str = "",
    ) -> str:
        self.track(font_key, content)
        family, weight, _ = FONT_FILES[font_key]
        return (
            f'<text x="{x:.1f}" y="{y:.1f}" font-family="\'{family}\', sans-serif" '
            f'font-weight="{weight}" font-size="{size}" fill="{fill}" '
            f'text-anchor="{anchor}" {extra}>{esc(content)}</text>'
        )

    def add_def(self, snippet: str) -> None:
        self.defs.append(snippet)

    def add_style(self, css: str) -> None:
        self.styles.append(css)

    def add(self, snippet: str) -> None:
        self.body.append(snippet)

    def add_sample_pill(self, x: float, y: float, label: str = "SAMPLE DATA", on_solid: bool = False) -> None:
        w = self.fonts.measure("mono", 10, label) + 18
        bg = "rgba(15,16,18,0.16)" if on_solid else SURFACE_ALT
        bd = "rgba(15,16,18,0.32)" if on_solid else BORDER
        fg = BG if on_solid else BUTTER
        self.add(
            f'<g transform="translate({x - w:.1f}, {y:.1f})">'
            f'<rect width="{w:.1f}" height="20" rx="10" fill="{bg}" stroke="{bd}" stroke-width="1"/>'
            + self.text_el("mono", w / 2, 13.5, label, 10, fill=fg, anchor="middle")
            + "</g>"
        )

    def render(self) -> str:
        font_faces = []
        for key, chars in self.used_chars.items():
            if not chars:
                continue
            family, weight, _ = FONT_FILES[key]
            b64 = self.fonts.subset_woff_b64(key, chars)
            font_faces.append(
                f"@font-face{{font-family:'{family}';font-weight:{weight};font-style:normal;"
                f"src:url(data:font/woff;base64,{b64}) format('woff');}}"
            )

        reduced_css = (
            "@media (prefers-reduced-motion: reduce){"
            "*,*::before,*::after{animation:none !important;transition:none !important;}}"
        )
        style_block = "<style>\n" + "\n".join(font_faces + self.styles + [reduced_css]) + "\n</style>"
        defs_block = "<defs>\n" + "\n".join(self.defs) + "\n</defs>" if self.defs else ""

        shell = (
            f'<rect x="0.5" y="0.5" width="{self.width - 1}" height="{self.height - 1}" '
            f'rx="18" fill="{self.bg}" stroke="{self.border}" stroke-width="1"/>'
        )
        svg = (
            f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" '
            f'width="{self.width}" height="{self.height}" viewBox="0 0 {self.width} {self.height}" '
            f'role="img">\n'
            f"{style_block}\n{defs_block}\n{shell}\n"
            + "\n".join(self.body)
            + "\n</svg>\n"
        )
        return svg


# ---------------------------------------------------------------------------
# GitHub & Avatar Data Fetching (with clean sample fallbacks)
# ---------------------------------------------------------------------------

def http_get(url: str, headers: dict[str, str] | None = None, data: bytes | None = None) -> bytes:
    hdrs = {"User-Agent": "code-extreme20-profile-renderer"}
    if headers:
        hdrs.update(headers)
    req = urllib.request.Request(url, data=data, headers=hdrs)
    with urllib.request.urlopen(req, timeout=20) as resp:
        return resp.read()


def make_fallback_avatar() -> bytes:
    """Create a warm charcoal/tangerine monogram avatar if offline."""
    img = Image.new("RGB", (240, 240), (22, 24, 28))
    draw = ImageDraw.Draw(img)
    for y in range(240):
        t = y / 239.0
        r = int(28 + 180 * (1 - t) * 0.4)
        g = int(30 + 110 * (1 - t) * 0.35)
        b = int(34 + 50 * t)
        draw.line([(0, y), (240, y)], fill=(r, g, b))
    draw.ellipse((24, 24, 216, 216), fill=(255, 138, 61))
    draw.ellipse((42, 42, 198, 198), fill=(15, 16, 18))
    draw.rectangle((72, 74, 92, 166), fill=(243, 238, 230))
    draw.rectangle((148, 74, 168, 166), fill=(243, 238, 230))
    draw.rectangle((72, 110, 168, 130), fill=(255, 212, 92))
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return buf.getvalue()


def sample_avatar_tiles(raw_png: bytes, grid: int = 24) -> tuple[str, list[dict[str, Any]]]:
    """Sample ~450 circular tiles from avatar bytes + return data URI."""
    img = Image.open(io.BytesIO(raw_png)).convert("RGB")
    thumb = img.resize((220, 220), Image.Resampling.LANCZOS)
    png_buf = io.BytesIO()
    thumb.save(png_buf, format="PNG")
    b64_photo = "data:image/png;base64," + base64.b64encode(png_buf.getvalue()).decode("ascii")

    small = img.resize((grid, grid), Image.Resampling.LANCZOS)
    rng = random.Random(42)
    tiles: list[dict[str, Any]] = []
    center = (grid - 1) / 2.0
    for gy in range(grid):
        for gx in range(grid):
            dist = math.hypot(gx - center, gy - center)
            if dist <= center + 0.52:
                r, g, b = small.getpixel((gx, gy))
                angle = math.atan2(gy - center, gx - center) + rng.uniform(-0.7, 0.7)
                spread = rng.uniform(75, 175)
                tiles.append(
                    {
                        "gx": gx,
                        "gy": gy,
                        "color": rgb_to_hex(r, g, b),
                        "dx": round(math.cos(angle) * spread, 1),
                        "dy": round(math.sin(angle) * spread, 1),
                        "rot": round(rng.uniform(-160, 160), 1),
                    }
                )
    return b64_photo, tiles


def build_sample_calendar(today: date) -> list[dict[str, Any]]:
    """Deterministic 53-week sample contribution calendar."""
    rng = random.Random(2026)
    # Align start to Sunday 52 weeks before current week
    days_since_sun = (today.weekday() + 1) % 7
    start = today - timedelta(days=days_since_sun + 52 * 7)
    days = []
    cur = start
    while cur <= today:
        days_ago = (today - cur).days
        # Realistic active streak + varied weeks
        if days_ago <= 13:
            cnt = rng.choice([2, 3, 5, 7, 9, 4, 6])
        elif rng.random() < 0.34:
            cnt = 0
        else:
            cnt = rng.choices([1, 2, 3, 5, 8, 12, 16], weights=[25, 25, 20, 14, 9, 5, 2])[0]
        if days_ago == 38:
            cnt = 19
        days.append({"date": cur.isoformat(), "count": cnt})
        cur += timedelta(days=1)
    return days


def compute_streaks(days: list[dict[str, Any]]) -> dict[str, Any]:
    total = sum(d["count"] for d in days)
    if not days:
        return {
            "total": 0, "total_range": "",
            "current": 0, "current_range": "",
            "longest": 0, "longest_range": "",
        }

    def fmt_dt(iso: str) -> str:
        return datetime.fromisoformat(iso).strftime("%b %d, %Y")

    # Longest streak
    best_len, best_start, best_end = 0, "", ""
    cur_len, cur_start = 0, ""
    for d in days:
        if d["count"] > 0:
            if cur_len == 0:
                cur_start = d["date"]
            cur_len += 1
            if cur_len >= best_len:
                best_len = cur_len
                best_start = cur_start
                best_end = d["date"]
        else:
            cur_len = 0

    # Current streak (allowing today == 0 if yesterday > 0)
    idx = len(days) - 1
    if idx >= 0 and days[idx]["count"] == 0 and idx > 0 and days[idx - 1]["count"] > 0:
        idx -= 1
    c_len = 0
    c_end = days[idx]["date"] if idx >= 0 and days[idx]["count"] > 0 else ""
    c_start = c_end
    while idx >= 0 and days[idx]["count"] > 0:
        c_start = days[idx]["date"]
        c_len += 1
        idx -= 1

    return {
        "total": total,
        "total_range": f"{fmt_dt(days[0]['date'])} – {fmt_dt(days[-1]['date'])}",
        "current": c_len,
        "current_range": f"{fmt_dt(c_start)} – {fmt_dt(c_end)}" if c_len else "No active streak",
        "longest": best_len,
        "longest_range": f"{fmt_dt(best_start)} – {fmt_dt(best_end)}" if best_len else "—",
    }


def scrape_achievements(username: str) -> tuple[list[dict[str, Any]], bool]:
    sample = [
        {"name": "Pull Shark", "tier": "x2", "glyph": "shark"},
        {"name": "Quickdraw", "tier": "", "glyph": "bolt"},
        {"name": "YOLO", "tier": "", "glyph": "spark"},
        {"name": "Pair Extraordinaire", "tier": "x2", "glyph": "pair"},
        {"name": "Starstruck", "tier": "", "glyph": "star"},
        {"name": "Galaxy Brain", "tier": "", "glyph": "brain"},
    ]
    glyph_map = {
        "pull shark": "shark",
        "quickdraw": "bolt",
        "yolo": "spark",
        "pair extraordinaire": "pair",
        "starstruck": "star",
        "galaxy brain": "brain",
        "public sponsor": "heart",
        "arctic code vault contributor": "vault",
    }
    try:
        raw = http_get(f"https://github.com/{username}?tab=achievements").decode("utf-8", errors="ignore")
        names = re.findall(r'alt="Achievement:\s*([^"]+)"', raw)
        if not names:
            return sample, True
        found: list[dict[str, Any]] = []
        seen: set[str] = set()
        for nm in names:
            clean = nm.strip()
            if clean in seen:
                continue
            seen.add(clean)
            # Search nearby tier label in HTML chunk
            pos = raw.find(f'alt="Achievement: {clean}"')
            chunk = raw[pos : pos + 700] if pos != -1 else ""
            tier_m = re.search(r"achievement-tier-label[^>]*>\s*(x\d+)\s*<", chunk)
            tier = tier_m.group(1) if tier_m else ""
            glyph = glyph_map.get(clean.lower(), "star")
            found.append({"name": clean, "tier": tier, "glyph": glyph})
        return found[:6], False
    except Exception:
        return sample, True


def fetch_github_data(username: str) -> dict[str, Any]:
    today = datetime.now(timezone.utc).date()
    token = os.environ.get("GITHUB_TOKEN", "").strip()

    # Avatar
    try:
        avatar_bytes = http_get(f"https://avatars.githubusercontent.com/{username}?s=400")
    except Exception:
        avatar_bytes = make_fallback_avatar()
    avatar_b64, avatar_tiles = sample_avatar_tiles(avatar_bytes)

    achievements, ach_is_sample = scrape_achievements(username)

    if token:
        query = """
        query($login: String!) {
          user(login: $login) {
            createdAt
            followers { totalCount }
            repositories(first: 100, ownerAffiliations: OWNER, isFork: false) {
              totalCount
              nodes {
                stargazerCount
                languages(first: 10, orderBy: {field: SIZE, direction: DESC}) {
                  edges { size node { name } }
                }
              }
            }
            repositoriesContributedTo(first: 1, contributionTypes: [COMMIT, PULL_REQUEST, ISSUE]) {
              totalCount
            }
            contributionsCollection {
              totalCommitContributions
              totalPullRequestContributions
              totalIssueContributions
              restrictedContributionsCount
              contributionCalendar {
                totalContributions
                weeks {
                  contributionDays { date contributionCount }
                }
              }
            }
          }
        }
        """
        try:
            payload = json.dumps({"query": query, "variables": {"login": username}}).encode("utf-8")
            raw = http_get(
                "https://api.github.com/graphql",
                headers={"Authorization": f"bearer {token}", "Content-Type": "application/json"},
                data=payload,
            )
            res = json.loads(raw)
            u = res["data"]["user"]
            cc = u["contributionsCollection"]
            cal_days = [
                {"date": d["date"], "count": d["contributionCount"]}
                for w in cc["contributionCalendar"]["weeks"]
                for d in w["contributionDays"]
            ]
            lang_bytes: dict[str, int] = {}
            total_stars = 0
            for repo in u["repositories"]["nodes"]:
                total_stars += repo["stargazerCount"]
                for edge in repo["languages"]["edges"]:
                    nm = edge["node"]["name"]
                    lang_bytes[nm] = lang_bytes.get(nm, 0) + edge["size"]
            created_dt = datetime.fromisoformat(u["createdAt"].replace("Z", "+00:00"))
            years = max(1, round((datetime.now(timezone.utc) - created_dt).days / 365.25, 1))
            total_langs = sum(lang_bytes.values()) or 1
            langs = [
                {"name": k, "bytes": v, "pct": round(v * 100.0 / total_langs, 1)}
                for k, v in sorted(lang_bytes.items(), key=lambda kv: kv[1], reverse=True)[:6]
            ]
            return {
                "is_sample": False,
                "ach_is_sample": ach_is_sample,
                "avatar_b64": avatar_b64,
                "avatar_tiles": avatar_tiles,
                "followers": u["followers"]["totalCount"],
                "repos": u["repositories"]["totalCount"],
                "stars": total_stars,
                "contributed_to": u["repositoriesContributedTo"]["totalCount"],
                "commits": cc["totalCommitContributions"] + cc["restrictedContributionsCount"],
                "prs": cc["totalPullRequestContributions"],
                "issues": cc["totalIssueContributions"],
                "years": years,
                "yearly_contribs": cc["contributionCalendar"]["totalContributions"],
                "calendar": cal_days,
                "streaks": compute_streaks(cal_days),
                "languages": langs,
                "achievements": achievements,
            }
        except Exception as exc:
            print(f"[warn] GraphQL fallback triggered: {exc}")

    # Fallback: try public REST for real repos/followers while marking GraphQL stats as sample
    followers, repos_count, years = 1, 10, 1.0
    try:
        u_rest = json.loads(http_get(f"https://api.github.com/users/{username}"))
        followers = int(u_rest.get("followers", followers))
        repos_count = int(u_rest.get("public_repos", repos_count))
        created = u_rest.get("created_at")
        if created:
            created_dt = datetime.fromisoformat(created.replace("Z", "+00:00"))
            years = max(1.0, round((datetime.now(timezone.utc) - created_dt).days / 365.25, 1))
    except Exception:
        pass

    cal_days = build_sample_calendar(today)
    streaks = compute_streaks(cal_days)
    sample_langs = [
        {"name": "JavaScript", "bytes": 462000, "pct": 46.2},
        {"name": "CSS", "bytes": 214000, "pct": 21.4},
        {"name": "HTML", "bytes": 158000, "pct": 15.8},
        {"name": "Python", "bytes": 96000, "pct": 9.6},
        {"name": "TypeScript", "bytes": 70000, "pct": 7.0},
    ]
    return {
        "is_sample": True,
        "ach_is_sample": ach_is_sample,
        "avatar_b64": avatar_b64,
        "avatar_tiles": avatar_tiles,
        "followers": followers,
        "repos": repos_count,
        "stars": 14,
        "contributed_to": 3,
        "commits": 428,
        "prs": 19,
        "issues": 11,
        "years": years,
        "yearly_contribs": streaks["total"],
        "calendar": cal_days,
        "streaks": streaks,
        "languages": sample_langs,
        "achievements": achievements,
    }


# ---------------------------------------------------------------------------
# Card 1: Header (1280 x 500)
# ---------------------------------------------------------------------------

def _typewriter_anim(
    fonts: FontKit,
    font_key: str,
    size: float,
    text: str,
    slot_idx: int,
    total_slots: int,
    offset: float,
    pad: float,
) -> str:
    """Build synchronized discrete SMIL values & keyTimes for typewriter clip/cursor."""
    slot_span = 1.0 / total_slots
    t0 = slot_idx * slot_span
    type_end = t0 + slot_span * 0.36
    hold_end = t0 + slot_span * 0.80
    erase_end = t0 + slot_span * 0.94

    n = max(len(text), 1)
    widths = [fonts.measure(font_key, size, text[:k]) for k in range(n + 1)]
    times: list[float] = []
    vals: list[float] = []

    if t0 > 0.0:
        times.append(0.0)
        vals.append(offset)
    for k in range(n + 1):
        kt = t0 + (type_end - t0) * (k / n)
        times.append(kt)
        vals.append(offset + widths[k] + (pad if k > 0 else 0.0))
    for k in range(n - 1, -1, -1):
        kt = hold_end + (erase_end - hold_end) * ((n - k) / n)
        times.append(kt)
        vals.append(offset + widths[k] + (pad if k > 0 else 0.0))
    if times[-1] < 0.9999:
        times.append(0.9999)
        vals.append(offset)

    kt_s = ";".join(f"{t:.4f}" for t in times)
    val_s = ";".join(f"{v:.1f}" for v in vals)
    return f'values="{val_s}" keyTimes="{kt_s}"'


def render_header(fonts: FontKit, icons: dict[str, Any], data: dict[str, Any]) -> str:
    c = CardCanvas(fonts, 1280, 500)
    cx, cy = 248, 250

    c.add_def(
        f'<linearGradient id="hdr-ring-grad" x1="0%" y1="0%" x2="100%" y2="100%">'
        f'<stop offset="0%" stop-color="{TANGERINE}"/>'
        f'<stop offset="50%" stop-color="{BUTTER}"/>'
        f'<stop offset="100%" stop-color="{SAGE}"/>'
        f'</linearGradient>'
        f'<linearGradient id="hdr-scan-grad" x1="0%" y1="0%" x2="100%" y2="100%">'
        f'<stop offset="0%" stop-color="#FFFFFF" stop-opacity="0"/>'
        f'<stop offset="45%" stop-color="#FFFFFF" stop-opacity="0"/>'
        f'<stop offset="50%" stop-color="#FFFFFF" stop-opacity="0.48"/>'
        f'<stop offset="55%" stop-color="#FFFFFF" stop-opacity="0"/>'
        f'<stop offset="100%" stop-color="#FFFFFF" stop-opacity="0"/>'
        f'</linearGradient>'
        f'<clipPath id="hdr-av-clip"><circle cx="{cx}" cy="{cy}" r="106"/></clipPath>'
    )

    if not STATIC_MODE:
        c.add_style(f"""
        .av-tile {{
          transform-box: fill-box;
          transform-origin: center;
          animation: tileCycle 14s cubic-bezier(.22,.9,.3,1) infinite;
        }}
        @keyframes tileCycle {{
          0% {{ opacity: 0.65; transform: translate(var(--dx), var(--dy)) rotate(var(--r)) scale(0.45); }}
          10%, 78% {{ opacity: 1; transform: translate(0px, 0px) rotate(0deg) scale(1); }}
          92%, 100% {{ opacity: 0.65; transform: translate(var(--dx), var(--dy)) rotate(var(--r)) scale(0.45); }}
        }}
        .av-photo {{
          animation: photoFade 14s ease-in-out infinite;
        }}
        @keyframes photoFade {{
          0%, 14% {{ opacity: 0; }}
          22%, 74% {{ opacity: 1; }}
          82%, 100% {{ opacity: 0; }}
        }}
        .av-scan {{
          animation: scanSweep 14s ease-in-out infinite;
        }}
        @keyframes scanSweep {{
          0%, 24% {{ opacity: 0; transform: translate(-240px, -240px); }}
          27% {{ opacity: 1; }}
          42% {{ opacity: 1; transform: translate(240px, 240px); }}
          45%, 100% {{ opacity: 0; transform: translate(240px, 240px); }}
        }}
        .ring-spin {{
          transform-origin: {cx}px {cy}px;
          animation: ringSpin 16s linear infinite;
        }}
        @keyframes ringSpin {{
          to {{ transform: rotate(360deg); }}
        }}
        .status-dot {{
          animation: pulseDot 2s ease-in-out infinite;
        }}
        @keyframes pulseDot {{
          0%, 100% {{ opacity: 1; }}
          50% {{ opacity: 0.35; }}
        }}
        .cursor-blink {{
          animation: blinkCur 0.9s steps(1, end) infinite;
        }}
        @keyframes blinkCur {{
          0%, 50% {{ opacity: 1; }}
          51%, 100% {{ opacity: 0; }}
        }}
        """)

    # 52 weekly radial bars
    cal = data["calendar"]
    weeks: list[int] = []
    for i in range(0, len(cal), 7):
        weeks.append(sum(d["count"] for d in cal[i : i + 7]))
    weeks = (weeks[-52:] if len(weeks) >= 52 else [0] * (52 - len(weeks)) + weeks)
    max_wk = max(weeks) or 1
    c.add('<g id="hdr-halo">')
    for idx, wcount in enumerate(weeks):
        ang = math.radians(-90 + idx * (360.0 / 52.0))
        col = heat_color(wcount, max_wk)
        bar_len = 8 + (wcount / max_wk) * 26
        r1 = 132
        r2 = r1 + bar_len
        x1, y1 = cx + r1 * math.cos(ang), cy + r1 * math.sin(ang)
        x2, y2 = cx + r2 * math.cos(ang), cy + r2 * math.sin(ang)
        c.add(
            f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" '
            f'stroke="{col}" stroke-width="3.6" stroke-linecap="round"/>'
        )
    c.add("</g>")

    # Dashed orbit circle + 8 tech logos
    orbit_r = 194
    c.add(
        f'<circle cx="{cx}" cy="{cy}" r="{orbit_r}" fill="none" '
        f'stroke="{BORDER}" stroke-width="1.4" stroke-dasharray="5 7"/>'
    )
    orbit_items = PROFILE["header_orbit"]
    c.add('<g id="hdr-orbit">')
    if not STATIC_MODE:
        c.add(
            f'<animateTransform attributeName="transform" type="rotate" '
            f'from="0 {cx} {cy}" to="360 {cx} {cy}" dur="32s" repeatCount="indefinite"/>'
        )
    for idx, slug in enumerate(orbit_items):
        ang = math.radians(idx * (360.0 / len(orbit_items)) - 90)
        ix = cx + orbit_r * math.cos(ang)
        iy = cy + orbit_r * math.sin(ang)
        icon = icons[slug]
        fill_col = TANGERINE if icon["hex"].lower() in ("000000", "0a0a0a", "181717") else "#" + icon["hex"]
        c.add(f'<g transform="translate({ix:.1f}, {iy:.1f})">')
        counter = ""
        if not STATIC_MODE:
            counter = (
                f'<animateTransform attributeName="transform" type="rotate" '
                f'from="360 0 0" to="0 0 0" dur="32s" repeatCount="indefinite"/>'
            )
        c.add(
            f'<g>{counter}'
            f'<circle r="17" fill="{SURFACE}" stroke="{BORDER}" stroke-width="1.3"/>'
            f'<g transform="translate(-9, -9) scale(0.75)">'
            f'<path d="{icon["path"]}" fill="{fill_col}"/>'
            f'</g></g></g>'
        )
    c.add("</g>")

    # Spinning gradient ring around avatar
    c.add(
        f'<circle class="ring-spin" cx="{cx}" cy="{cy}" r="115" fill="none" '
        f'stroke="url(#hdr-ring-grad)" stroke-width="4" stroke-dasharray="580 142" stroke-linecap="round"/>'
    )

    # Avatar clipped group: ~450 tiles + real photo + scan sweep
    c.add(f'<g clip-path="url(#hdr-av-clip)">')
    c.add(f'<rect x="{cx - 108}" y="{cy - 108}" width="216" height="216" fill="{SURFACE}"/>')
    if not STATIC_MODE:
        tile_sz = 216 / 24.0
        x0, y0 = cx - 108, cy - 108
        for t in data["avatar_tiles"]:
            tx = x0 + t["gx"] * tile_sz
            ty = y0 + t["gy"] * tile_sz
            style = f'--dx:{t["dx"]}px;--dy:{t["dy"]}px;--r:{t["rot"]}deg;'
            c.add(
                f'<rect class="av-tile" x="{tx:.1f}" y="{ty:.1f}" '
                f'width="{tile_sz + 0.5:.1f}" height="{tile_sz + 0.5:.1f}" '
                f'rx="1.5" fill="{t["color"]}" style="{style}"/>'
            )
    photo_cls = "" if STATIC_MODE else 'class="av-photo" '
    c.add(
        f'<image {photo_cls}x="{cx - 108}" y="{cy - 108}" width="216" height="216" '
        f'preserveAspectRatio="xMidYMid slice" href="{data["avatar_b64"]}"/>'
    )
    if not STATIC_MODE:
        c.add(
            f'<rect class="av-scan" x="{cx - 140}" y="{cy - 140}" width="280" height="280" '
            f'fill="url(#hdr-scan-grad)"/>'
        )
    c.add("</g>")

    # Status bubble
    st_text = PROFILE["status"]
    st_w = fonts.measure("mono", 12, st_text) + 34
    st_x, st_y = cx + 52, cy + 88
    c.add(
        f'<g transform="translate({st_x}, {st_y})">'
        f'<rect width="{st_w:.1f}" height="28" rx="14" fill="{SURFACE}" stroke="{BORDER}" stroke-width="1.2"/>'
        f'<circle class="status-dot" cx="14" cy="14" r="4.5" fill="{SAGE}"/>'
        + c.text_el("mono", 25, 18.2, st_text, 12, fill=TEXT)
        + "</g>"
    )

    # Right column
    rx = 500
    c.add(
        c.text_el("mono", rx, 92, "~/github", 16, fill=SAGE)
        + c.text_el("mono", rx + fonts.measure("mono", 16, "~/github "), 92, "$", 16, fill=TANGERINE)
        + c.text_el("mono", rx + fonts.measure("mono", 16, "~/github $ "), 92, "whoami", 16, fill=MUTED)
    )
    c.add(c.text_el("bricolage_800", rx, 174, PROFILE["name"], 70, fill=TEXT))

    # Monospace typewriter cycling 4 roles with tangerine block cursor (SMIL discrete sync)
    roles = PROFILE["roles"]
    type_y = 218
    if STATIC_MODE:
        role0 = roles[0]
        rw = fonts.measure("mono", 22, role0)
        c.add(c.text_el("mono", rx, type_y, role0, 22, fill=BUTTER))
        c.add(f'<rect x="{rx + rw + 6:.1f}" y="{type_y - 19}" width="12" height="24" rx="2" fill="{TANGERINE}"/>')
    else:
        total_dur = 16.0
        for i, role in enumerate(roles):
            clip_id = f"type-clip-{i}"
            c.add_def(
                f'<clipPath id="{clip_id}">'
                f'<rect x="{rx}" y="{type_y - 26}" width="0" height="34">'
                f'<animate attributeName="width" calcMode="discrete" dur="{total_dur}s" repeatCount="indefinite" '
                + _typewriter_anim(fonts, "mono", 22, role, i, len(roles), offset=0.0, pad=3.0)
                + f'/></rect></clipPath>'
            )
            vis_vals = ["hidden"] * len(roles)
            vis_vals[i] = "visible"
            vis_kt = ";".join(f"{k / len(roles):.4f}" for k in range(len(roles)))
            vis_anim = (
                f'<animate attributeName="visibility" calcMode="discrete" '
                f'values="{";".join(vis_vals)}" keyTimes="{vis_kt}" '
                f'dur="{total_dur}s" repeatCount="indefinite"/>'
            )
            x_anim = (
                f'<animate attributeName="x" calcMode="discrete" dur="{total_dur}s" repeatCount="indefinite" '
                + _typewriter_anim(fonts, "mono", 22, role, i, len(roles), offset=rx + 4.0, pad=0.0)
                + '/>'
            )
            c.add(
                f'<g visibility="{"visible" if i == 0 else "hidden"}">{vis_anim}'
                f'<g clip-path="url(#{clip_id})">{c.text_el("mono", rx, type_y, role, 22, fill=BUTTER)}</g>'
                f'<rect class="cursor-blink" x="{rx}" y="{type_y - 19}" width="12" height="24" rx="2" fill="{TANGERINE}">{x_anim}</rect>'
                f'</g>'
            )

    # Location, College, Learning lines with small drawn icons
    info_lines = [
        ("pin", TANGERINE, PROFILE["location"], 270),
        ("cap", BUTTER, PROFILE["college"], 302),
        ("spark", SAGE, f"Learning: {PROFILE['learning']}", 334),
    ]
    for kind, col, label, iy in info_lines:
        if kind == "pin":
            glyph = f'<path d="M8 1.5a4.5 4.5 0 0 0-4.5 4.5c0 3.3 4.5 8.5 4.5 8.5s4.5-5.2 4.5-8.5A4.5 4.5 0 0 0 8 1.5zm0 6.2a1.7 1.7 0 1 1 0-3.4 1.7 1.7 0 0 1 0 3.4z" fill="{col}"/>'
        elif kind == "cap":
            glyph = f'<path d="M8 2.2L1 5.6l7 3.4 5.7-2.8V11h1.3V5.6L8 2.2zm-4.3 5.7v3.2c0 1.4 1.9 2.5 4.3 2.5s4.3-1.1 4.3-2.5V7.9L8 10 3.7 7.9z" fill="{col}"/>'
        else:
            glyph = f'<path d="M8 1l1.7 4.3L14 7l-4.3 1.7L8 13l-1.7-4.3L2 7l4.3-1.7L8 1z" fill="{col}"/>'
        c.add(f'<g transform="translate({rx}, {iy - 13})">{glyph}</g>')
        c.add(c.text_el("bricolage_500", rx + 26, iy, label, 17, fill=TEXT if kind != "pin" else MUTED))

    # 4 metric pills
    metrics = [
        ("FOLLOWERS", fmt_num(data["followers"]), TANGERINE),
        ("STARS", fmt_num(data["stars"]), BUTTER),
        ("REPOS", fmt_num(data["repos"]), SAGE),
        ("YEARLY CONTRIBS", fmt_num(data["yearly_contribs"]), BLUSH),
    ]
    pill_w, pill_h, gap = 170, 74, 14
    py = 374
    for idx, (lbl, val, acc) in enumerate(metrics):
        px = rx + idx * (pill_w + gap)
        c.add(
            f'<g transform="translate({px}, {py})">'
            f'<rect width="{pill_w}" height="{pill_h}" rx="12" fill="{SURFACE}" stroke="{BORDER}" stroke-width="1"/>'
            f'<rect x="14" y="0" width="38" height="3" rx="1.5" fill="{acc}"/>'
            + c.text_el("bricolage_800", 16, 38, val, 26, fill=TEXT)
            + c.text_el("mono", 16, 58, lbl, 10.5, fill=MUTED)
            + "</g>"
        )

    if data["is_sample"]:
        c.add_sample_pill(1258, 22)
    return c.render()


# ---------------------------------------------------------------------------
# Card 2: About Chat App (1280 x 610)
# ---------------------------------------------------------------------------

def render_about_chat(fonts: FontKit, data: dict[str, Any]) -> str:
    c = CardCanvas(fonts, 1280, 610)
    c.add_def('<clipPath id="chat-av"><circle cx="48" cy="36" r="18"/></clipPath>')

    # Chat top bar
    c.add(
        f'<path d="M18 0.5 H1262 A17.5 17.5 0 0 1 1279.5 18 V68 H0.5 V18 A17.5 17.5 0 0 1 18 0.5 Z" '
        f'fill="{SURFACE}" stroke="{BORDER}" stroke-width="1"/>'
        f'<image x="30" y="18" width="36" height="36" clip-path="url(#chat-av)" '
        f'preserveAspectRatio="xMidYMid slice" href="{data["avatar_b64"]}"/>'
        f'<circle cx="61" cy="49" r="5" fill="{SAGE}" stroke="{SURFACE}" stroke-width="2"/>'
    )
    c.add(c.text_el("bricolage_700", 80, 34, PROFILE["name"], 17, fill=TEXT))
    c.add(c.text_el("mono", 80, 52, "online · usually replies in a commit", 12, fill=SAGE))
    c.add(c.text_el("mono", 1246, 40, "ABOUT // CHAT", 12, fill=MUTED, anchor="end"))

    if not STATIC_MODE:
        c.add_style("""
        @keyframes dotBounce {
          0%, 80%, 100% { transform: translateY(0px); opacity: 0.45; }
          40% { transform: translateY(-4px); opacity: 1; }
        }
        .td1 { animation: dotBounce 0.9s infinite 0s; }
        .td2 { animation: dotBounce 0.9s infinite 0.15s; }
        .td3 { animation: dotBounce 0.9s infinite 0.30s; }
        """)

    # 8 alternating bubbles on a 22s loop
    msgs = PROFILE["chat"]
    start_y = 92
    row_h = 62
    loop_dur = 22.0
    for idx, (text, side) in enumerate(msgs):
        by = start_y + idx * row_h
        tw = fonts.measure("bricolage_500", 15.5, text)
        bw = tw + 36
        bh = 44
        is_q = side == "q"
        bx = 36 if is_q else 1244 - bw
        fill = SURFACE_ALT if is_q else TANGERINE
        fg = TEXT if is_q else BG
        border_attr = f'stroke="{BORDER}" stroke-width="1"' if is_q else ""

        # Timing within 22s loop
        t_type_start = idx * 2.0
        t_pop = t_type_start + 1.05
        p0 = (t_type_start / loop_dur) * 100
        p1 = ((t_type_start + 0.18) / loop_dur) * 100
        p2 = ((t_pop - 0.12) / loop_dur) * 100
        p3 = (t_pop / loop_dur) * 100
        p4 = ((t_pop + 0.35) / loop_dur) * 100

        if not STATIC_MODE:
            c.add_style(f"""
            .chat-tp-{idx} {{ animation: chatTp{idx} {loop_dur}s linear infinite; }}
            .chat-msg-{idx} {{
              transform-box: fill-box;
              transform-origin: {'left' if is_q else 'right'} center;
              animation: chatMsg{idx} {loop_dur}s ease-out infinite;
            }}
            @keyframes chatTp{idx} {{
              0%, {p0:.2f}% {{ opacity: 0; }}
              {p1:.2f}%, {p2:.2f}% {{ opacity: 1; }}
              {p3:.2f}%, 100% {{ opacity: 0; }}
            }}
            @keyframes chatMsg{idx} {{
              0%, {p2:.2f}% {{ opacity: 0; transform: translateY(6px) scale(0.96); }}
              {p4:.2f}%, 91% {{ opacity: 1; transform: translateY(0px) scale(1); }}
              96%, 100% {{ opacity: 0; transform: translateY(0px) scale(0.98); }}
            }}
            """)
            # Typing indicator bubble
            tx = 36 if is_q else 1244 - 64
            c.add(
                f'<g class="chat-tp-{idx}" transform="translate({tx}, {by + 4})">'
                f'<rect width="64" height="34" rx="17" fill="{SURFACE_ALT}" stroke="{BORDER}" stroke-width="1"/>'
                f'<circle class="td1" cx="20" cy="17" r="3.5" fill="{MUTED}"/>'
                f'<circle class="td2" cx="32" cy="17" r="3.5" fill="{MUTED}"/>'
                f'<circle class="td3" cx="44" cy="17" r="3.5" fill="{MUTED}"/>'
                f'</g>'
            )

        msg_cls = "" if STATIC_MODE else f'class="chat-msg-{idx}" '
        tail = (
            f'<path d="M {bx + 10} {by + bh - 4} L {bx - 6} {by + bh} L {bx + 18} {by + bh}" fill="{fill}"/>'
            if is_q
            else f'<path d="M {bx + bw - 10} {by + bh - 4} L {bx + bw + 6} {by + bh} L {bx + bw - 18} {by + bh}" fill="{fill}"/>'
        )
        c.add(
            f'<g {msg_cls}>'
            f'{tail}'
            f'<rect x="{bx:.1f}" y="{by}" width="{bw:.1f}" height="{bh}" rx="18" fill="{fill}" {border_attr}/>'
            + c.text_el("bricolage_500", bx + 18, by + 27.5, text, 15.5, fill=fg)
            + "</g>"
        )

    return c.render()


# ---------------------------------------------------------------------------
# Card 3: Tech Stack — 36 tools on 3 tilted 3D rings (1280 x 540)
# ---------------------------------------------------------------------------

def render_tech_stack(fonts: FontKit, icons: dict[str, Any]) -> str:
    c = CardCanvas(fonts, 1280, 540)
    c.add(c.text_el("bricolage_800", 36, 46, "Tech Stack", 28, fill=TEXT))
    c.add(c.text_el("mono", 36, 68, "36 tools orbiting 3 tilted 3D rings", 13, fill=MUTED))

    # Glossy cream 3D ball radial gradient
    c.add_def(
        '<radialGradient id="cream-ball" cx="34%" cy="28%" r="72%">'
        '<stop offset="0%" stop-color="#FFFFFF"/>'
        '<stop offset="55%" stop-color="#EFE9DF"/>'
        '<stop offset="100%" stop-color="#B7AD9E"/>'
        '</radialGradient>'
    )

    centers = [(232, 295), (640, 295), (1048, 295)]
    rx, ry = 172.0, 74.0
    steps = 32

    for r_idx, ring in enumerate(PROFILE["rings"]):
        rcx, rcy = centers[r_idx]
        tilt_rad = math.radians(ring["tilt"])
        cos_t, sin_t = math.cos(tilt_rad), math.sin(tilt_rad)
        accent = ring["color"]

        # Title above ring in coloured mono text
        c.add(c.text_el("mono", rcx, 122, ring["title"], 13, fill=accent, anchor="middle"))

        # Split tilted plane along major axis into back-half and front-half clipPaths
        def rot_pt(lx: float, ly: float) -> tuple[float, float]:
            return rcx + lx * cos_t - ly * sin_t, rcy + lx * sin_t + ly * cos_t

        back_poly = [rot_pt(-250, -200), rot_pt(250, -200), rot_pt(250, 0), rot_pt(-250, 0)]
        front_poly = [rot_pt(-250, 0), rot_pt(250, 0), rot_pt(250, 200), rot_pt(-250, 200)]
        c.add_def(
            f'<clipPath id="ring-back-{r_idx}"><polygon points="'
            + " ".join(f"{x:.1f},{y:.1f}" for x, y in back_poly)
            + '"/></clipPath>'
            f'<clipPath id="ring-front-{r_idx}"><polygon points="'
            + " ".join(f"{x:.1f},{y:.1f}" for x, y in front_poly)
            + '"/></clipPath>'
            f'<radialGradient id="core-glow-{r_idx}" cx="50%" cy="50%" r="50%">'
            f'<stop offset="0%" stop-color="{accent}" stop-opacity="0.28"/>'
            f'<stop offset="100%" stop-color="{accent}" stop-opacity="0"/>'
            f'</radialGradient>'
        )

        # Orbit guide ellipse (back arc)
        c.add(
            f'<ellipse cx="{rcx}" cy="{rcy}" rx="{rx}" ry="{ry}" '
            f'transform="rotate({ring["tilt"]} {rcx} {rcy})" '
            f'fill="none" stroke="{BORDER}" stroke-width="1.4" stroke-dasharray="4 6"/>'
        )

        # Build reusable ball layer generator (drawn in back-clip and front-clip)
        tools = ring["tools"]
        n_tools = len(tools)
        dur = ring["dur"]
        direction = ring["dir"]

        def build_balls_group(clip_id: str) -> str:
            out = [f'<g clip-path="url(#{clip_id})">']
            for t_idx, slug in enumerate(tools):
                icon = icons[slug]
                col = darken_for_cream(icon["hex"])
                base_phase = (2 * math.pi * t_idx) / n_tools

                pos_vals: list[str] = []
                scale_vals: list[str] = []
                op_vals: list[str] = []
                for s in range(steps + 1):
                    ang = base_phase + direction * (2 * math.pi * s / steps)
                    lx = rx * math.cos(ang)
                    ly = ry * math.sin(ang)
                    px, py = rot_pt(lx, ly)
                    depth = (math.sin(ang) + 1.0) / 2.0  # 0=back, 1=front
                    sc = 0.66 + 0.48 * depth
                    op = 0.36 + 0.64 * depth
                    pos_vals.append(f"{px:.1f} {py:.1f}")
                    scale_vals.append(f"{sc:.3f}")
                    op_vals.append(f"{op:.2f}")

                if STATIC_MODE:
                    px_s, py_s = pos_vals[0].split()
                    sc_s = scale_vals[0]
                    op_s = op_vals[0]
                    out.append(
                        f'<g transform="translate({px_s}, {py_s}) scale({sc_s})" opacity="{op_s}">'
                    )
                else:
                    out.append(
                        f'<g>'
                        f'<animateTransform attributeName="transform" type="translate" '
                        f'values="{";".join(pos_vals)}" dur="{dur}s" repeatCount="indefinite"/>'
                        f'<animateTransform attributeName="transform" type="scale" additive="sum" '
                        f'values="{";".join(scale_vals)}" dur="{dur}s" repeatCount="indefinite"/>'
                        f'<animate attributeName="opacity" values="{";".join(op_vals)}" dur="{dur}s" repeatCount="indefinite"/>'
                    )

                out.append(
                    f'<ellipse cx="1" cy="21" rx="14" ry="4" fill="#000000" opacity="0.45"/>'
                    f'<circle r="19.5" fill="url(#cream-ball)" stroke="#7F766B" stroke-opacity="0.55" stroke-width="1"/>'
                    f'<ellipse cx="-6" cy="-8" rx="6.5" ry="3.5" transform="rotate(-28 -6 -8)" fill="#FFFFFF" opacity="0.72"/>'
                    f'<g transform="translate(-10.5, -10.5) scale(0.875)">'
                    f'<path d="{icon["path"]}" fill="{col}"/>'
                    f'</g></g>'
                )
            out.append("</g>")
            return "\n".join(out)

        # 1) Back half balls behind hub
        c.add(build_balls_group(f"ring-back-{r_idx}"))

        # 2) Central core hub
        c.add(
            f'<circle cx="{rcx}" cy="{rcy}" r="58" fill="url(#core-glow-{r_idx})"/>'
            f'<circle cx="{rcx}" cy="{rcy}" r="34" fill="{SURFACE}" stroke="{accent}" stroke-opacity="0.65" stroke-width="1.5"/>'
            + c.text_el("bricolage_800", rcx, rcy + 5, "12", 18, fill=accent, anchor="middle")
            + c.text_el("mono", rcx, rcy + 19, "TOOLS", 8.5, fill=MUTED, anchor="middle")
        )

        # 3) Front half balls in front of hub
        c.add(build_balls_group(f"ring-front-{r_idx}"))

        # Compact tool list under each ring so every name is readable
        names = [icons[s]["title"] for s in tools]
        row1 = " · ".join(names[:6])
        row2 = " · ".join(names[6:])
        c.add(c.text_el("mono", rcx, 456, row1, 10, fill=MUTED, anchor="middle"))
        c.add(c.text_el("mono", rcx, 474, row2, 10, fill=MUTED, anchor="middle"))

    return c.render()


# ---------------------------------------------------------------------------
# Card 4a: GitHub Stats — Isometric 3D Bars + Flipping Gold Rank Coin (630x360)
# ---------------------------------------------------------------------------

def compute_rank(data: dict[str, Any]) -> tuple[str, float]:
    score = (
        data["commits"] * 0.45
        + data["prs"] * 4.5
        + data["issues"] * 2.5
        + data["stars"] * 5.0
        + data["repos"] * 3.0
        + data["followers"] * 4.0
    )
    if score >= 900:
        return "S", 0.96
    if score >= 550:
        return "A+", 0.86
    if score >= 320:
        return "A", 0.74
    if score >= 180:
        return "A-", 0.62
    if score >= 90:
        return "B+", 0.50
    return "B", 0.36


def render_stats_half(fonts: FontKit, data: dict[str, Any]) -> str:
    c = CardCanvas(fonts, 630, 360)
    c.add(c.text_el("bricolage_800", 28, 42, "GitHub Stats", 24, fill=TEXT))
    c.add(c.text_el("mono", 28, 62, "log-scaled isometric metrics", 11.5, fill=MUTED))
    if data["is_sample"]:
        c.add_sample_pill(606, 22)

    # Isometric 3D bars
    items = [
        ("Commits", data["commits"], TANGERINE),
        ("PRs", data["prs"], BUTTER),
        ("Issues", data["issues"], SAGE),
        ("Stars", data["stars"], BLUSH),
        ("Repos", data["repos"], TANGERINE),
        ("Contrib", data["contributed_to"], BUTTER),
    ]
    base_y = 282.0
    max_h = 158.0
    max_log = math.log10(max(v for _, v, _ in items) + 10)
    bar_w = 34.0
    dx_iso, dy_iso = 12.0, -9.0

    # Floor grid lines
    for frac in (0.25, 0.5, 0.75, 1.0):
        gy = base_y - frac * max_h
        c.add(f'<line x1="28" y1="{gy:.1f}" x2="404" y2="{gy:.1f}" stroke="{BORDER}" stroke-width="1" stroke-dasharray="3 5"/>')
    c.add(f'<line x1="28" y1="{base_y}" x2="404" y2="{base_y}" stroke="#353941" stroke-width="1.5"/>')

    for idx, (lbl, val, col) in enumerate(items):
        bx = 38.0 + idx * 60.0
        bh = max(14.0, (math.log10(val + 1.0) / max_log) * max_h)
        top_col = col
        front_col = shade_hex(col, 0.84)
        side_col = shade_hex(col, 0.60)
        delay = idx * 0.14

        if not STATIC_MODE:
            c.add_style(f"""
            .iso-bar-{idx} {{
              transform-origin: {bx + bar_w / 2:.1f}px {base_y:.1f}px;
              animation: barGrow{idx} 8s cubic-bezier(.2,.85,.3,1) infinite;
            }}
            .iso-val-{idx} {{
              animation: valPop{idx} 8s ease-out infinite;
            }}
            @keyframes barGrow{idx} {{
              0% {{ transform: scaleY(0.18); opacity: 0.7; }}
              {delay * 5 + 8:.1f}%, 88% {{ transform: scaleY(1); opacity: 1; }}
              96%, 100% {{ transform: scaleY(0.18); opacity: 0.7; }}
            }}
            @keyframes valPop{idx} {{
              0% {{ opacity: 0.35; transform: translateY(4px); }}
              {delay * 5 + 10:.1f}%, 88% {{ opacity: 1; transform: translateY(0px); }}
              95%, 100% {{ opacity: 0.35; }}
            }}
            """)

        top_y = base_y - bh
        front_pts = f"{bx},{top_y:.1f} {bx + bar_w},{top_y:.1f} {bx + bar_w},{base_y} {bx},{base_y}"
        side_pts = (
            f"{bx + bar_w},{top_y:.1f} {bx + bar_w + dx_iso},{top_y + dy_iso:.1f} "
            f"{bx + bar_w + dx_iso},{base_y + dy_iso} {bx + bar_w},{base_y}"
        )
        roof_pts = (
            f"{bx},{top_y:.1f} {bx + dx_iso},{top_y + dy_iso:.1f} "
            f"{bx + bar_w + dx_iso},{top_y + dy_iso:.1f} {bx + bar_w},{top_y:.1f}"
        )

        bar_cls = "" if STATIC_MODE else f'class="iso-bar-{idx}" '
        val_cls = "" if STATIC_MODE else f'class="iso-val-{idx}" '
        c.add(
            f'<g {bar_cls}>'
            f'<polygon points="{front_pts}" fill="{front_col}"/>'
            f'<polygon points="{side_pts}" fill="{side_col}"/>'
            f'<polygon points="{roof_pts}" fill="{top_col}"/>'
            f'</g>'
        )
        c.add(
            f'<g {val_cls}>'
            + c.text_el("mono", bx + bar_w / 2 + 4, top_y - 14, fmt_num(val), 11.5, fill=TEXT, anchor="middle")
            + "</g>"
        )
        c.add(c.text_el("mono", bx + bar_w / 2 + 2, base_y + 22, lbl, 10.5, fill=MUTED, anchor="middle"))

    # Gold 3D Rank Coin
    rank, progress = compute_rank(data)
    coin_x, coin_y = 518, 188
    c.add_def(
        '<linearGradient id="coin-gold" x1="0%" y1="0%" x2="100%" y2="100%">'
        '<stop offset="0%" stop-color="#FFF2B2"/>'
        '<stop offset="48%" stop-color="#FFD45C"/>'
        '<stop offset="100%" stop-color="#C98A1A"/>'
        '</linearGradient>'
        '<linearGradient id="coin-rim" x1="0%" y1="0%" x2="0%" y2="100%">'
        '<stop offset="0%" stop-color="#B07410"/>'
        '<stop offset="100%" stop-color="#6B4408"/>'
        '</linearGradient>'
    )
    if not STATIC_MODE:
        c.add_style(f"""
        .rank-coin {{
          transform-origin: {coin_x}px {coin_y}px;
          animation: coinFlip 6s ease-in-out infinite;
        }}
        @keyframes coinFlip {{
          0%, 72%, 100% {{ transform: scaleX(1); }}
          84% {{ transform: scaleX(0.07); }}
          96% {{ transform: scaleX(1); }}
        }}
        """)

    ring_r = 76
    circ = 2 * math.pi * ring_r
    dash_on = circ * progress
    c.add(
        f'<circle cx="{coin_x}" cy="{coin_y}" r="{ring_r}" fill="none" stroke="{BORDER}" stroke-width="5"/>'
        f'<circle cx="{coin_x}" cy="{coin_y}" r="{ring_r}" fill="none" stroke="{TANGERINE}" stroke-width="5" '
        f'stroke-dasharray="{dash_on:.1f} {circ:.1f}" stroke-linecap="round" transform="rotate(-90 {coin_x} {coin_y})"/>'
    )
    coin_cls = "" if STATIC_MODE else 'class="rank-coin" '
    c.add(
        f'<g {coin_cls}>'
        f'<circle cx="{coin_x}" cy="{coin_y + 4}" r="58" fill="url(#coin-rim)"/>'
        f'<circle cx="{coin_x}" cy="{coin_y}" r="58" fill="url(#coin-gold)" stroke="#FFF2B2" stroke-width="1.5"/>'
        f'<circle cx="{coin_x}" cy="{coin_y}" r="48" fill="none" stroke="#8C590A" stroke-opacity="0.45" stroke-width="1.5" stroke-dasharray="4 3"/>'
        + c.text_el("bricolage_800", coin_x, coin_y + 15, rank, 44, fill="#2A1A04", anchor="middle")
        + "</g>"
    )
    c.add(c.text_el("mono", coin_x, 294, "GITHUB RANK", 11, fill=MUTED, anchor="middle"))
    c.add(c.text_el("bricolage_700", coin_x, 316, f"Top {int((1 - progress) * 100 + 4)}%", 15, fill=BUTTER, anchor="middle"))

    return c.render()


# ---------------------------------------------------------------------------
# Card 4b: Most Used Languages — Tilted 3D Donut (630x360)
# ---------------------------------------------------------------------------

def render_languages_half(fonts: FontKit, data: dict[str, Any]) -> str:
    c = CardCanvas(fonts, 630, 360)
    c.add(c.text_el("bricolage_800", 28, 42, "Most Used Languages", 24, fill=TEXT))
    c.add(c.text_el("mono", 28, 62, "repository breakdown by bytes", 11.5, fill=MUTED))
    if data["is_sample"]:
        c.add_sample_pill(606, 22)

    langs = data["languages"]
    cx, cy = 196.0, 198.0
    rx, ry = 126.0, 68.0
    irx, iry = 66.0, 35.0
    depth = 26.0

    def pt(ang: float, a: float, b: float) -> tuple[float, float]:
        return cx + a * math.cos(ang), cy + b * math.sin(ang)

    # Start slightly angled so the top slice sits on the front-right and extrudes cleanly
    cur_ang = -0.35 * math.pi
    slices = []
    for idx, lang in enumerate(langs):
        span = max(0.06, (lang["pct"] / 100.0) * 2 * math.pi)
        a0, a1 = cur_ang, cur_ang + span
        cur_ang = a1
        col = WARM_CHART_PALETTE[idx % len(WARM_CHART_PALETTE)]
        slices.append({"lang": lang, "a0": a0, "a1": a1, "col": col, "idx": idx})

    if not STATIC_MODE:
        c.add_style("""
        @keyframes sliceDrop {
          0% { opacity: 0; transform: translateY(-22px); }
          14%, 88% { opacity: 1; transform: translateY(0px); }
          96%, 100% { opacity: 0; transform: translateY(-10px); }
        }
        @keyframes topLift {
          0%, 16% { transform: translateY(0px); }
          32%, 68% { transform: translateY(-13px); }
          82%, 100% { transform: translateY(0px); }
        }
        """)

    # Draw back-to-front by vertical midpoint for proper 3D painter's order
    ordered = sorted(slices, key=lambda s: math.sin((s["a0"] + s["a1"]) / 2))

    for sl in ordered:
        a0, a1, col, idx = sl["a0"], sl["a1"], sl["col"], sl["idx"]
        wall_col = shade_hex(col, 0.62)
        anim_parts = []
        if not STATIC_MODE:
            if idx == 0:
                anim_parts.append(f"animation: topLift 8s ease-in-out infinite;")
            else:
                anim_parts.append(f"animation: sliceDrop 8s ease-out {idx * 0.12:.2f}s infinite;")
        style_attr = f'style="{"".join(anim_parts)}" ' if anim_parts else ""

        c.add(f'<g {style_attr}>')
        # Extruded outer front wall for sub-arcs in [0, pi] (mod 2pi)
        segs = 28
        for k in range(segs):
            sa = a0 + (a1 - a0) * (k / segs)
            sb = a0 + (a1 - a0) * ((k + 1) / segs)
            mid = ((sa + sb) / 2) % (2 * math.pi)
            if 0.0 <= mid <= math.pi:
                x1, y1 = pt(sa, rx, ry)
                x2, y2 = pt(sb, rx, ry)
                c.add(
                    f'<polygon points="{x1:.1f},{y1:.1f} {x2:.1f},{y2:.1f} '
                    f'{x2:.1f},{y2 + depth:.1f} {x1:.1f},{y1 + depth:.1f}" '
                    f'fill="{wall_col}" stroke="{wall_col}" stroke-width="0.6"/>'
                )
            else:
                # Inner back wall visible when inner arc is in back half [pi, 2pi]
                ix1, iy1 = pt(sa, irx, iry)
                ix2, iy2 = pt(sb, irx, iry)
                c.add(
                    f'<polygon points="{ix1:.1f},{iy1:.1f} {ix2:.1f},{iy2:.1f} '
                    f'{ix2:.1f},{iy2 + depth:.1f} {ix1:.1f},{iy1 + depth:.1f}" '
                    f'fill="{shade_hex(col, 0.48)}" stroke="{shade_hex(col, 0.48)}" stroke-width="0.5"/>'
                )

        # Top face donut sector
        ox0, oy0 = pt(a0, rx, ry)
        ox1, oy1 = pt(a1, rx, ry)
        ix1, iy1 = pt(a1, irx, iry)
        ix0, iy0 = pt(a0, irx, iry)
        large = 1 if (a1 - a0) > math.pi else 0
        d = (
            f"M {ox0:.2f} {oy0:.2f} "
            f"A {rx} {ry} 0 {large} 1 {ox1:.2f} {oy1:.2f} "
            f"L {ix1:.2f} {iy1:.2f} "
            f"A {irx} {iry} 0 {large} 0 {ix0:.2f} {iy0:.2f} Z"
        )
        c.add(f'<path d="{d}" fill="{col}" stroke="{BG}" stroke-width="1.2"/>')
        c.add("</g>")

    # Center label inside donut
    c.add(c.text_el("bricolage_800", cx, cy + 4, f"{langs[0]['pct']:.0f}%", 24, fill=TEXT, anchor="middle"))
    c.add(c.text_el("mono", cx, cy + 20, langs[0]["name"].upper(), 10, fill=TANGERINE, anchor="middle"))

    # Percentage legend on the right
    lx = 376
    ly0 = 114
    for idx, sl in enumerate(slices):
        lang = sl["lang"]
        ly = ly0 + idx * 40
        c.add(
            f'<rect x="{lx}" y="{ly - 11}" width="12" height="12" rx="3.5" fill="{sl["col"]}"/>'
            + c.text_el("bricolage_700", lx + 22, ly, lang["name"], 15, fill=TEXT)
            + c.text_el("mono", 600, ly, f"{lang['pct']:.1f}%", 13.5, fill=MUTED, anchor="end")
            + f'<rect x="{lx + 22}" y="{ly + 8}" width="{202}" height="4" rx="2" fill="{SURFACE_ALT}"/>'
            + f'<rect x="{lx + 22}" y="{ly + 8}" width="{max(6, 202 * lang["pct"] / 100):.1f}" height="4" rx="2" fill="{sl["col"]}"/>'
        )

    return c.render()


# ---------------------------------------------------------------------------
# Card 5: Streak Card (1280 x 235)
# ---------------------------------------------------------------------------

def render_streak(fonts: FontKit, data: dict[str, Any]) -> str:
    c = CardCanvas(fonts, 1280, 235)
    st = data["streaks"]
    if data["is_sample"]:
        c.add_sample_pill(1258, 16)

    # Dividers
    c.add(
        f'<line x1="426" y1="34" x2="426" y2="201" stroke="{BORDER}" stroke-width="1.2"/>'
        f'<line x1="854" y1="34" x2="854" y2="201" stroke="{BORDER}" stroke-width="1.2"/>'
    )

    # Left: Total Contributions
    c.add(c.text_el("bricolage_800", 213, 108, fmt_num(st["total"]), 52, fill=TEXT, anchor="middle"))
    c.add(c.text_el("bricolage_700", 213, 142, "Total Contributions", 17, fill=BUTTER, anchor="middle"))
    c.add(c.text_el("mono", 213, 170, st["total_range"], 12, fill=MUTED, anchor="middle"))

    # Center: Current Streak with animated flame + progress ring
    cx, cy = 640, 104
    ring_r = 66
    circ = 2 * math.pi * ring_r
    pct = min(1.0, max(0.12, st["current"] / max(st["longest"], 14)))
    if not STATIC_MODE:
        c.add_style("""
        .flame-outer { transform-box: fill-box; transform-origin: center bottom; animation: flameBob 1.6s ease-in-out infinite; }
        .flame-inner { transform-box: fill-box; transform-origin: center bottom; animation: flameBob 1.1s ease-in-out infinite reverse; }
        @keyframes flameBob {
          0%, 100% { transform: scaleY(1) skewX(0deg); }
          50% { transform: scaleY(1.12) skewX(-3deg); }
        }
        """)

    c.add(
        f'<circle cx="{cx}" cy="{cy}" r="{ring_r}" fill="none" stroke="{SURFACE_ALT}" stroke-width="6"/>'
        f'<circle cx="{cx}" cy="{cy}" r="{ring_r}" fill="none" stroke="{TANGERINE}" stroke-width="6" '
        f'stroke-dasharray="{circ * pct:.1f} {circ:.1f}" stroke-linecap="round" transform="rotate(-90 {cx} {cy})"/>'
        f'<circle cx="{cx}" cy="{cy - 66}" r="18" fill="{BG}"/>'
    )
    # Animated flame at top of ring
    fl_x, fl_y = cx - 10, cy - 82
    c.add(
        f'<g transform="translate({fl_x}, {fl_y})">'
        f'<path class="flame-outer" d="M10 1c3.5 4.2 7 7.6 7 12.2a7 7 0 1 1-14 0c0-2.7 1.2-5 2.7-7.1.3 1.7 1.3 2.7 2.4 2.9-.8-2.9 0-5.7 1.9-8z" fill="{TANGERINE}"/>'
        f'<path class="flame-inner" d="M10 7.5c1.8 2.2 3.3 4 3.3 6.2a3.3 3.3 0 1 1-6.6 0c0-1.5.7-2.9 1.6-4.1.2.9.8 1.5 1.4 1.6-.4-1.4 0-2.6.3-3.7z" fill="{BUTTER}"/>'
        f'</g>'
    )
    c.add(c.text_el("bricolage_800", cx, cy + 16, str(st["current"]), 46, fill=TANGERINE, anchor="middle"))
    c.add(c.text_el("bricolage_700", cx, 188, "Current Streak", 16, fill=TEXT, anchor="middle"))
    c.add(c.text_el("mono", cx, 210, st["current_range"], 11.5, fill=MUTED, anchor="middle"))

    # Right: Longest Streak
    c.add(c.text_el("bricolage_800", 1067, 108, str(st["longest"]), 52, fill=SAGE, anchor="middle"))
    c.add(c.text_el("bricolage_700", 1067, 142, "Longest Streak", 17, fill=TEXT, anchor="middle"))
    c.add(c.text_el("mono", 1067, 170, st["longest_range"], 12, fill=MUTED, anchor="middle"))

    return c.render()


# ---------------------------------------------------------------------------
# Card 6: Contribution Tetris (1280 x 370)
# ---------------------------------------------------------------------------

def render_tetris(fonts: FontKit, data: dict[str, Any]) -> str:
    c = CardCanvas(fonts, 1280, 370)
    c.add(c.text_el("bricolage_800", 36, 44, "Contribution Tetris", 26, fill=TEXT))
    c.add(c.text_el("mono", 36, 65, f"{fmt_num(data['yearly_contribs'])} contributions in the last 53 weeks", 12.5, fill=MUTED))
    if data["is_sample"]:
        c.add_sample_pill(960, 26)

    # Legend on top right
    leg_x = 1044
    c.add(c.text_el("mono", leg_x - 10, 44, "Less", 11, fill=MUTED, anchor="end"))
    for i, col in enumerate(HEAT):
        c.add(f'<rect x="{leg_x + i * 20}" y="33" width="14" height="14" rx="3.5" fill="{col}"/>')
    c.add(c.text_el("mono", leg_x + len(HEAT) * 20 + 6, 44, "More", 11, fill=MUTED))

    cal = data["calendar"]
    max_cnt = max((d["count"] for d in cal), default=1) or 1
    busiest = max(cal, key=lambda d: d["count"]) if cal else {"date": "", "count": 0}
    today_iso = cal[-1]["date"] if cal else ""

    # Organize into 53 columns of 7 rows
    cols: list[list[dict[str, Any]]] = []
    for i in range(0, len(cal), 7):
        cols.append(cal[i : i + 7])
    cols = cols[-53:]
    n_cols = len(cols)

    gx0, gy0 = 94.0, 148.0
    cell, gap = 17.0, 4.0
    step = cell + gap
    rail_y = 92.0

    # Weekday labels
    for r_idx, wd in [(1, "Mon"), (3, "Wed"), (5, "Fri")]:
        c.add(c.text_el("mono", gx0 - 14, gy0 + r_idx * step + 13, wd, 11, fill=MUTED, anchor="end"))

    # Month labels (ensure at least 3 columns spacing so adjacent months never touch)
    last_month = ""
    last_lbl_col = -10
    for col_i, col_days in enumerate(cols):
        if not col_days:
            continue
        dt = datetime.fromisoformat(col_days[0]["date"])
        m_lbl = dt.strftime("%b")
        if m_lbl != last_month and col_i < n_cols - 1:
            last_month = m_lbl
            if col_i == 0 and n_cols > 1 and cols[1]:
                next_m = datetime.fromisoformat(cols[1][0]["date"]).strftime("%b")
                if next_m != m_lbl:
                    continue
            if col_i - last_lbl_col >= 3:
                last_lbl_col = col_i
                c.add(c.text_el("mono", gx0 + col_i * step, gy0 - 12, m_lbl, 11, fill=MUTED))

    # Gantry crane rail
    grid_w = n_cols * step - gap
    c.add(
        f'<line x1="{gx0 - 10}" y1="{rail_y}" x2="{gx0 + grid_w + 10}" y2="{rail_y}" stroke="#383C45" stroke-width="4" stroke-linecap="round"/>'
        f'<line x1="{gx0 - 10}" y1="{rail_y}" x2="{gx0 + grid_w + 10}" y2="{rail_y}" stroke="{BUTTER}" stroke-opacity="0.35" stroke-width="1.2"/>'
    )

    if not STATIC_MODE:
        c.add_style(f"""
        .crane-trolley {{
          animation: craneMove 16s linear infinite;
        }}
        @keyframes craneMove {{
          0% {{ transform: translateX({gx0:.1f}px); }}
          44% {{ transform: translateX({gx0 + (n_cols - 1) * step:.1f}px); }}
          78%, 100% {{ transform: translateX({gx0:.1f}px); }}
        }}
        .crane-drop {{
          animation: craneClaw 0.133s ease-in-out 53;
        }}
        @keyframes craneClaw {{
          0%, 100% {{ transform: translateY(0px); }}
          50% {{ transform: translateY(6px); }}
        }}
        .sweep-beam {{
          animation: beamPass 16s ease-in-out infinite;
        }}
        @keyframes beamPass {{
          0%, 46% {{ transform: translateX(-220px); opacity: 0; }}
          50% {{ opacity: 1; }}
          74% {{ transform: translateX(1340px); opacity: 1; }}
          78%, 100% {{ transform: translateX(1340px); opacity: 0; }}
        }}
        .today-pulse {{
          animation: todayRing 1.8s ease-in-out infinite;
        }}
        @keyframes todayRing {{
          0%, 100% {{ stroke-opacity: 1; stroke-width: 2; }}
          50% {{ stroke-opacity: 0.35; stroke-width: 3.2; }}
        }}
        """)

    # Collect grid cell mask for light sweep + render cells column by column
    mask_rects: list[str] = []
    busiest_pos: tuple[float, float] | None = None
    today_pos: tuple[float, float] | None = None

    c.add('<g id="tetris-grid">')
    for col_i, col_days in enumerate(cols):
        cx_cell = gx0 + col_i * step
        # Drop timing across 0%..44% of 16s loop
        p_start = 1.0 + (col_i / max(n_cols - 1, 1)) * 41.0
        p_land = p_start + 3.2
        p_bounce = p_land + 1.2
        p_clear = 81.0 + (col_i / max(n_cols - 1, 1)) * 6.0
        p_gone = p_clear + 4.5

        if not STATIC_MODE:
            c.add_style(f"""
            .tcol-{col_i} {{
              transform-box: fill-box;
              transform-origin: center;
              animation: tCol{col_i} 16s ease-out infinite;
            }}
            @keyframes tCol{col_i} {{
              0%, {p_start:.2f}% {{ opacity: 0; transform: translateY(-68px) scale(0.92); }}
              {p_land:.2f}% {{ opacity: 1; transform: translateY(4px) scale(1); }}
              {p_bounce:.2f}%, {p_clear:.2f}% {{ opacity: 1; transform: translateY(0px) scale(1); }}
              {p_clear + 2:.2f}% {{ opacity: 0.9; transform: translateY(0px) scale(1.22); }}
              {p_gone:.2f}%, 100% {{ opacity: 0; transform: translateY(0px) scale(0.1); }}
            }}
            """)

        col_cls = "" if STATIC_MODE else f'class="tcol-{col_i}" '
        c.add(f'<g {col_cls}>')
        for row_i, day in enumerate(col_days):
            cy_cell = gy0 + row_i * step
            col = heat_color(day["count"], max_cnt)
            c.add(f'<rect x="{cx_cell:.1f}" y="{cy_cell:.1f}" width="{cell}" height="{cell}" rx="3.5" fill="{col}"/>')
            mask_rects.append(f'<rect x="{cx_cell:.1f}" y="{cy_cell:.1f}" width="{cell}" height="{cell}" rx="3.5" fill="#FFFFFF"/>')
            if day["date"] == busiest["date"] and busiest["count"] > 0:
                busiest_pos = (cx_cell + cell / 2, cy_cell)
            if day["date"] == today_iso:
                today_pos = (cx_cell, cy_cell)
        c.add("</g>")
    c.add("</g>")

    # Today pulsing highlight
    if today_pos:
        tx, ty = today_pos
        cls = "" if STATIC_MODE else 'class="today-pulse" '
        c.add(f'<rect {cls}x="{tx - 1.5:.1f}" y="{ty - 1.5:.1f}" width="{cell + 3}" height="{cell + 3}" rx="4.5" fill="none" stroke="{TEXT}" stroke-width="2"/>')

    # Light sweep masked to grid squares
    if not STATIC_MODE:
        c.add_def(
            '<mask id="tetris-mask">' + "".join(mask_rects) + "</mask>"
            '<linearGradient id="sweep-grad" x1="0%" y1="0%" x2="100%" y2="0%">'
            '<stop offset="0%" stop-color="#FFFFFF" stop-opacity="0"/>'
            '<stop offset="50%" stop-color="#FFFFFF" stop-opacity="0.52"/>'
            '<stop offset="100%" stop-color="#FFFFFF" stop-opacity="0"/>'
            '</linearGradient>'
        )
        c.add(
            f'<g mask="url(#tetris-mask)">'
            f'<polygon class="sweep-beam" points="0,{gy0 - 10} 110,{gy0 - 10} 50,{gy0 + 160} -60,{gy0 + 160}" fill="url(#sweep-grad)"/>'
            f'</g>'
        )

    # Gantry crane (yellow trolley, cable, claw holding block)
    crane_x = gx0 + (n_cols - 1) * step if STATIC_MODE else 0
    crane_cls = "" if STATIC_MODE else 'class="crane-trolley" '
    c.add(
        f'<g {crane_cls}transform="translate({crane_x:.1f}, 0)">'
        f'<rect x="-10" y="{rail_y - 7}" width="37" height="14" rx="4" fill="{BUTTER}" stroke="{BG}" stroke-width="1.5"/>'
        f'<circle cx="-2" cy="{rail_y}" r="2.2" fill="{BG}"/>'
        f'<circle cx="19" cy="{rail_y}" r="2.2" fill="{BG}"/>'
        f'<g class="crane-drop">'
        f'<line x1="8.5" y1="{rail_y + 7}" x2="8.5" y2="{rail_y + 24}" stroke="{MUTED}" stroke-width="2"/>'
        f'<path d="M 1 116 L 8.5 110 L 16 116" fill="none" stroke="{BUTTER}" stroke-width="2" stroke-linecap="round"/>'
        f'<rect x="3" y="{rail_y + 24}" width="11" height="11" rx="2" fill="{TANGERINE}"/>'
        f'</g></g>'
    )

    # Busiest day tooltip placed cleanly below the grid (never overlaps month labels or crane)
    if busiest_pos:
        bx, by = busiest_pos
        b_dt = datetime.fromisoformat(busiest["date"]).strftime("%b %d")
        tip_txt = f"Peak: {busiest['count']} on {b_dt}"
        tw = fonts.measure("mono", 11, tip_txt) + 18
        tx = max(94.0, min(1244.0 - tw, bx - tw / 2))
        ty = gy0 + 7 * step + 12.0
        c.add(
            f'<g>'
            f'<line x1="{bx:.1f}" y1="{by + cell:.1f}" x2="{bx:.1f}" y2="{ty - 4:.1f}" stroke="{TANGERINE}" stroke-width="1.2" stroke-dasharray="2.5 2.5"/>'
            f'<polygon points="{bx - 4:.1f},{ty:.1f} {bx + 4:.1f},{ty:.1f} {bx:.1f},{ty - 5:.1f}" fill="{TANGERINE}"/>'
            f'<rect x="{tx:.1f}" y="{ty:.1f}" width="{tw:.1f}" height="22" rx="6" fill="{SURFACE}" stroke="{TANGERINE}" stroke-width="1.2"/>'
            + c.text_el("mono", tx + tw / 2, ty + 14.5, tip_txt, 11, fill=TEXT, anchor="middle")
            + "</g>"
        )

    c.add(c.text_el("mono", 94, 348, "Column-by-column Tetris drop · 16s loop · today pulsing", 11, fill=MUTED))
    return c.render()


# ---------------------------------------------------------------------------
# Card 7: Contribution Activity — 60-day 3D Extruded Ribbon (1280 x 350)
# ---------------------------------------------------------------------------

def render_activity_ribbon(fonts: FontKit, data: dict[str, Any]) -> str:
    c = CardCanvas(fonts, 1280, 350)
    c.add(c.text_el("bricolage_800", 36, 44, "Contribution Activity", 26, fill=TEXT))
    c.add(c.text_el("mono", 36, 65, "last 60 days · 3D extruded contribution ribbon", 12.5, fill=MUTED))
    if data["is_sample"]:
        c.add_sample_pill(1256, 26)

    last60 = data["calendar"][-60:]
    if not last60:
        last60 = [{"date": "", "count": 0}] * 60
    max_v = max((d["count"] for d in last60), default=1) or 1

    x0, x1 = 76.0, 1170.0
    base_y = 294.0
    max_h = 164.0
    dx_d, dy_d = 38.0, -28.0

    # Isometric floor grid
    for row in range(5):
        t = row / 4.0
        fy = base_y + dy_d * t
        fx0 = x0 + dx_d * t
        fx1 = x1 + dx_d * t
        c.add(f'<line x1="{fx0:.1f}" y1="{fy:.1f}" x2="{fx1:.1f}" y2="{fy:.1f}" stroke="{BORDER}" stroke-width="1"/>')
    for col in range(11):
        t = col / 10.0
        gx = x0 + (x1 - x0) * t
        c.add(f'<line x1="{gx:.1f}" y1="{base_y}" x2="{gx + dx_d:.1f}" y2="{base_y + dy_d:.1f}" stroke="{BORDER}" stroke-width="1"/>')

    pts_front: list[tuple[float, float, int]] = []
    for i, d in enumerate(last60):
        px = x0 + (x1 - x0) * (i / max(len(last60) - 1, 1))
        py = base_y - (d["count"] / max_v) * max_h
        pts_front.append((px, py, d["count"]))

    c.add_def(
        f'<linearGradient id="ribbon-front" x1="0%" y1="0%" x2="0%" y2="100%">'
        f'<stop offset="0%" stop-color="{TANGERINE}" stop-opacity="0.92"/>'
        f'<stop offset="65%" stop-color="{TANGERINE}" stop-opacity="0.28"/>'
        f'<stop offset="100%" stop-color="{BG}" stop-opacity="0.06"/>'
        f'</linearGradient>'
    )
    if not STATIC_MODE:
        c.add_style(f"""
        .ribbon-wrap {{
          transform-origin: 640px {base_y}px;
          animation: ribRise 10s cubic-bezier(.22,.85,.3,1) infinite;
        }}
        @keyframes ribRise {{
          0% {{ transform: scaleY(0.22); opacity: 0.55; }}
          10%, 88% {{ transform: scaleY(1); opacity: 1; }}
          96%, 100% {{ transform: scaleY(0.22); opacity: 0.55; }}
        }}
        """)

    ridge_d = "M " + " L ".join(f"{px:.1f} {py:.1f}" for px, py, _ in pts_front)
    front_area_d = ridge_d + f" L {x1:.1f} {base_y} L {x0:.1f} {base_y} Z"

    wrap_cls = "" if STATIC_MODE else 'class="ribbon-wrap" '
    c.add(f'<g {wrap_cls}>')
    # Front extruded face
    c.add(f'<path d="{front_area_d}" fill="url(#ribbon-front)"/>')
    # Roof quads shaded butter to tangerine by height
    for i in range(len(pts_front) - 1):
        px0, py0, v0 = pts_front[i]
        px1, py1, v1 = pts_front[i + 1]
        avg_h = ((v0 + v1) / 2.0) / max_v
        q_col = lerp_hex(BUTTER, TANGERINE, avg_h)
        quad = (
            f"{px0:.1f},{py0:.1f} {px1:.1f},{py1:.1f} "
            f"{px1 + dx_d:.1f},{py1 + dy_d:.1f} {px0 + dx_d:.1f},{py0 + dy_d:.1f}"
        )
        c.add(f'<polygon points="{quad}" fill="{q_col}" stroke="{shade_hex(q_col, 0.85)}" stroke-width="0.6"/>')
    # Ridge highlight stroke
    c.add(f'<path d="{ridge_d}" fill="none" stroke="{TEXT}" stroke-opacity="0.65" stroke-width="2"/>')

    # Moving dot along ridge via animateMotion
    if STATIC_MODE:
        lx, ly, _ = pts_front[-1]
        c.add(f'<circle cx="{lx:.1f}" cy="{ly:.1f}" r="6" fill="{BUTTER}" stroke="{BG}" stroke-width="2"/>')
    else:
        c.add(
            f'<circle r="6.5" fill="{BUTTER}" stroke="{BG}" stroke-width="2">'
            f'<animateMotion path="{ridge_d}" dur="7s" repeatCount="indefinite"/>'
            f'</circle>'
        )
    c.add("</g>")

    # Peak tag
    peak_i = max(range(len(pts_front)), key=lambda idx: pts_front[idx][2])
    pk_x, pk_y, pk_v = pts_front[peak_i]
    pk_dt = datetime.fromisoformat(last60[peak_i]["date"]).strftime("%b %d") if last60[peak_i]["date"] else ""
    pk_lbl = f"Peak: {pk_v} ({pk_dt})"
    pw = fonts.measure("mono", 11.5, pk_lbl) + 18
    tag_x = max(60.0, min(1210.0 - pw, pk_x - pw / 2))
    tag_y = max(78.0, pk_y - 48.0)
    c.add(
        f'<line x1="{pk_x:.1f}" y1="{pk_y:.1f}" x2="{pk_x:.1f}" y2="{tag_y + 24:.1f}" stroke="{BUTTER}" stroke-width="1.2" stroke-dasharray="3 3"/>'
        f'<rect x="{tag_x:.1f}" y="{tag_y:.1f}" width="{pw:.1f}" height="24" rx="7" fill="{SURFACE}" stroke="{BUTTER}" stroke-width="1.2"/>'
        + c.text_el("mono", tag_x + pw / 2, tag_y + 16, pk_lbl, 11.5, fill=BUTTER, anchor="middle")
    )

    # X axis start/mid/end dates
    for idx, anchor in [(0, "start"), (29, "middle"), (59, "end")]:
        dt_s = datetime.fromisoformat(last60[idx]["date"]).strftime("%b %d") if last60[idx]["date"] else ""
        px = pts_front[idx][0]
        c.add(c.text_el("mono", px, 326, dt_s, 11, fill=MUTED, anchor=anchor))

    return c.render()


# ---------------------------------------------------------------------------
# Card 8: Trophy Cabinet — 7 auto-ranked 3D metal trophies (1280 x 330)
# ---------------------------------------------------------------------------

def trophy_tier(val: float, silver_t: float, gold_t: float) -> tuple[str, str, float]:
    if val >= gold_t:
        return "GOLD", "S", 1.0
    if val >= silver_t:
        return "SILVER", "A", min(0.96, 0.5 + 0.5 * (val - silver_t) / max(gold_t - silver_t, 1))
    return "BRONZE", "B", min(0.92, max(0.15, val / max(silver_t, 1)))


def render_trophies(fonts: FontKit, data: dict[str, Any]) -> str:
    c = CardCanvas(fonts, 1280, 330)
    c.add(c.text_el("bricolage_800", 36, 44, "Trophy Cabinet", 26, fill=TEXT))
    c.add(c.text_el("mono", 36, 64, "auto-ranked 3D metal trophies by milestone thresholds", 12, fill=MUTED))
    if data["is_sample"]:
        c.add_sample_pill(1256, 26)

    palettes = {
        "GOLD": ("#FFF3B8", "#FFD45C", "#B87A14", "#2E1C03"),
        "SILVER": ("#FFFFFF", "#D8DCE3", "#798290", "#16191F"),
        "BRONZE": ("#FFD8BE", "#DF8E58", "#80401A", "#261105"),
    }
    for tier, (hi, mid, lo, _) in palettes.items():
        anim = "" if STATIC_MODE else '<animate attributeName="x1" values="-60%;40%;-60%" dur="4.8s" repeatCount="indefinite"/><animate attributeName="x2" values="40%;140%;40%" dur="4.8s" repeatCount="indefinite"/>'
        c.add_def(
            f'<linearGradient id="metal-{tier}" x1="0%" y1="0%" x2="100%" y2="0%">{anim}'
            f'<stop offset="0%" stop-color="{lo}"/>'
            f'<stop offset="35%" stop-color="{mid}"/>'
            f'<stop offset="50%" stop-color="{hi}"/>'
            f'<stop offset="68%" stop-color="{mid}"/>'
            f'<stop offset="100%" stop-color="{lo}"/>'
            f'</linearGradient>'
        )
    c.add_def(
        '<linearGradient id="spotlight" x1="0%" y1="0%" x2="0%" y2="100%">'
        '<stop offset="0%" stop-color="#FFD45C" stop-opacity="0.16"/>'
        '<stop offset="100%" stop-color="#FFD45C" stop-opacity="0"/>'
        '</linearGradient>'
    )

    if not STATIC_MODE:
        c.add_style("""
        @keyframes trophyFloat {
          0%, 100% { transform: translateY(0px); }
          50% { transform: translateY(-6px); }
        }
        """)

    specs = [
        ("Commits", data["commits"], 150, 500, fmt_num(data["commits"])),
        ("Stars", data["stars"], 25, 100, fmt_num(data["stars"])),
        ("PRs", data["prs"], 15, 50, fmt_num(data["prs"])),
        ("Repos", data["repos"], 8, 25, fmt_num(data["repos"])),
        ("Followers", data["followers"], 15, 75, fmt_num(data["followers"])),
        ("Issues", data["issues"], 10, 40, fmt_num(data["issues"])),
        ("Years", data["years"], 2, 4, f"{data['years']}y"),
    ]

    for idx, (label, val, s_t, g_t, disp) in enumerate(specs):
        tier, rank_ch, prog = trophy_tier(val, s_t, g_t)
        hi, mid, lo, ink = palettes[tier]
        tx = 112 + idx * 176
        # Spotlight
        c.add(f'<polygon points="{tx - 24},78 {tx + 24},78 {tx + 54},232 {tx - 54},232" fill="url(#spotlight)"/>')

        # 3D pedestal
        c.add(
            f'<ellipse cx="{tx}" cy="240" rx="44" ry="11" fill="#1C1F24" stroke="{BORDER}" stroke-width="1"/>'
            f'<rect x="{tx - 44}" y="228" width="88" height="12" fill="{SURFACE_ALT}"/>'
            f'<ellipse cx="{tx}" cy="228" rx="44" ry="11" fill="#272A31" stroke="#393E47" stroke-width="1"/>'
        )

        # Floating 3D trophy cup with sliding cylindrical metal gradient
        fl_style = "" if STATIC_MODE else f'style="animation: trophyFloat 3.6s ease-in-out {idx * 0.28:.2f}s infinite;" '
        c.add(
            f'<g {fl_style}>'
            # Handles
            f'<path d="M {tx - 26} 118 C {tx - 42} 118, {tx - 42} 148, {tx - 21} 150" fill="none" stroke="{mid}" stroke-width="4.5" stroke-linecap="round"/>'
            f'<path d="M {tx + 26} 118 C {tx + 42} 118, {tx + 42} 148, {tx + 21} 150" fill="none" stroke="{mid}" stroke-width="4.5" stroke-linecap="round"/>'
            # Stem & foot
            f'<rect x="{tx - 5}" y="168" width="10" height="24" fill="url(#metal-{tier})"/>'
            f'<ellipse cx="{tx}" cy="194" rx="22" ry="6" fill="url(#metal-{tier})" stroke="{lo}" stroke-width="1"/>'
            # Cup body
            f'<path d="M {tx - 27} 110 L {tx + 27} 110 L {tx + 20} 156 C {tx + 16} 170, {tx - 16} 170, {tx - 20} 156 Z" '
            f'fill="url(#metal-{tier})" stroke="{hi}" stroke-opacity="0.7" stroke-width="1"/>'
            f'<ellipse cx="{tx}" cy="110" rx="27" ry="6.5" fill="{lo}" stroke="{hi}" stroke-width="1"/>'
            + c.text_el("bricolage_800", tx, 148, rank_ch, 23, fill=ink, anchor="middle")
            + "</g>"
        )

        # Label, value, progress bar
        c.add(c.text_el("bricolage_700", tx, 270, label, 14, fill=TEXT, anchor="middle"))
        c.add(c.text_el("mono", tx, 288, f"{disp} · {tier}", 10.5, fill=mid, anchor="middle"))
        c.add(
            f'<rect x="{tx - 44}" y="298" width="88" height="5" rx="2.5" fill="{SURFACE_ALT}"/>'
            f'<rect x="{tx - 44}" y="298" width="{max(6, 88 * prog):.1f}" height="5" rx="2.5" fill="{mid}"/>'
        )

    return c.render()


# ---------------------------------------------------------------------------
# Card 9: GitHub Achievements — Hexagon Badges (1280 x 255)
# ---------------------------------------------------------------------------

def draw_achievement_glyph(glyph: str, col: str) -> str:
    if glyph == "shark":
        return f'<path d="M-12 10 Q-8 -6 8 -14 Q4 -2 12 10 Z" fill="{col}"/><path d="M-15 11 Q0 7 15 11" fill="none" stroke="{col}" stroke-width="2.5" stroke-linecap="round"/>'
    if glyph == "bolt":
        return f'<polygon points="2,-15 -10,2 -1,2 -4,15 10,-2 1,-2" fill="{col}"/>'
    if glyph == "spark":
        return f'<path d="M0 -15 L3.5 -3.5 L15 0 L3.5 3.5 L0 15 L-3.5 3.5 L-15 0 L-3.5 -3.5 Z" fill="{col}"/>'
    if glyph == "pair":
        return f'<circle cx="-6" cy="-5" r="5" fill="{col}"/><circle cx="6" cy="-5" r="5" fill="{col}" opacity="0.8"/><path d="M-14 12 C-14 4, 2 4, 2 12 M-2 12 C-2 4, 14 4, 14 12" fill="{col}"/>'
    if glyph == "brain":
        return f'<circle cx="0" cy="-2" r="10" fill="none" stroke="{col}" stroke-width="2.5"/><path d="M-4 10 H4 M-3 14 H3 M0 -8 V4 M-5 -3 H5" stroke="{col}" stroke-width="2" stroke-linecap="round"/>'
    return f'<polygon points="0,-15 4,-4 15,-4 6,3 9,14 0,7 -9,14 -6,3 -15,-4 -4,-4" fill="{col}"/>'


def render_achievements(fonts: FontKit, data: dict[str, Any]) -> str:
    c = CardCanvas(fonts, 1280, 255)
    c.add(c.text_el("bricolage_800", 36, 44, "GitHub Achievements", 26, fill=TEXT))
    sub = "scraped from github.com/code-extreme20?tab=achievements"
    if data["ach_is_sample"]:
        sub = "sample showcase (unlock badges on GitHub to sync live)"
    c.add(c.text_el("mono", 36, 64, sub, 12, fill=MUTED))
    if data["ach_is_sample"]:
        c.add_sample_pill(1256, 26)

    achs = data["achievements"]
    accents = [TANGERINE, BUTTER, SAGE, BLUSH, TANGERINE, BUTTER]
    n = len(achs)
    spacing = 196
    start_x = 640 - ((n - 1) * spacing) / 2.0

    for idx, ach in enumerate(achs):
        ax = start_x + idx * spacing
        ay = 148
        col = accents[idx % len(accents)]
        r_hex = 46

        if not STATIC_MODE:
            c.add_style(f"""
            .hex-badge-{idx} {{
              transform-origin: {ax:.1f}px {ay}px;
              animation: hexFlip{idx} 10s ease-in-out {idx * 0.5:.2f}s infinite;
            }}
            @keyframes hexFlip{idx} {{
              0% {{ transform: scaleX(0.35) rotate(-18deg); opacity: 0.65; }}
              8%, 68% {{ transform: scaleX(1) rotate(0deg); opacity: 1; }}
              76% {{ transform: scaleX(0.08) rotate(0deg); opacity: 0.9; }}
              84%, 100% {{ transform: scaleX(1) rotate(0deg); opacity: 1; }}
            }}
            """)

        pts = []
        for k in range(6):
            ang = math.radians(30 + k * 60)
            pts.append(f"{ax + r_hex * math.cos(ang):.1f},{ay + r_hex * math.sin(ang):.1f}")
        inner_pts = []
        for k in range(6):
            ang = math.radians(30 + k * 60)
            inner_pts.append(f"{ax + (r_hex - 7) * math.cos(ang):.1f},{ay + (r_hex - 7) * math.sin(ang):.1f}")

        cls = "" if STATIC_MODE else f'class="hex-badge-{idx}" '
        c.add(
            f'<g {cls}>'
            f'<polygon points="{" ".join(pts)}" fill="{SURFACE_ALT}" stroke="{col}" stroke-width="2"/>'
            f'<polygon points="{" ".join(inner_pts)}" fill="{SURFACE}" stroke="{BORDER}" stroke-width="1"/>'
            f'<g transform="translate({ax:.1f}, {ay})">{draw_achievement_glyph(ach["glyph"], col)}</g>'
        )
        if ach["tier"]:
            c.add(
                f'<rect x="{ax + 16:.1f}" y="{ay + 22}" width="28" height="18" rx="9" fill="{col}" stroke="{BG}" stroke-width="1.5"/>'
                + c.text_el("mono", ax + 30, ay + 34.5, ach["tier"], 10.5, fill=BG, anchor="middle")
            )
        c.add("</g>")
        c.add(c.text_el("bricolage_700", ax, 224, ach["name"], 13.5, fill=TEXT, anchor="middle"))

    return c.render()


# ---------------------------------------------------------------------------
# Card 10: Competitive Programming — 4 solid-colour cards (1280 x 255)
# ---------------------------------------------------------------------------

def render_competitive(fonts: FontKit, icons: dict[str, Any]) -> str:
    c = CardCanvas(fonts, 1280, 255)
    c.add(c.text_el("bricolage_800", 36, 44, "Competitive Programming", 26, fill=TEXT))
    c.add(c.text_el("mono", 36, 64, "algorithmic problem solving across 4 platforms", 12, fill=MUTED))
    if any(p["sample"] for p in PROFILE["cp"]):
        c.add_sample_pill(1256, 26)

    c.add_def(
        '<linearGradient id="cp-shine" x1="0%" y1="0%" x2="100%" y2="0%">'
        '<stop offset="0%" stop-color="#FFFFFF" stop-opacity="0"/>'
        '<stop offset="50%" stop-color="#FFFFFF" stop-opacity="0.32"/>'
        '<stop offset="100%" stop-color="#FFFFFF" stop-opacity="0"/>'
        '</linearGradient>'
    )
    if not STATIC_MODE:
        c.add_style("""
        @keyframes cpFloat {
          0%, 100% { transform: translateY(0px); }
          50% { transform: translateY(-4px); }
        }
        @keyframes cpShine {
          0%, 55% { transform: translateX(-340px); }
          85%, 100% { transform: translateX(360px); }
        }
        """)

    cw, ch, gap = 290, 146, 16
    x0, y0 = 36, 86
    for idx, plat in enumerate(PROFILE["cp"]):
        px = x0 + idx * (cw + gap)
        icon = icons[plat["slug"]]
        clip_id = f"cp-clip-{idx}"
        c.add_def(f'<clipPath id="{clip_id}"><rect width="{cw}" height="{ch}" rx="14"/></clipPath>')

        fl = "" if STATIC_MODE else f'style="animation: cpFloat 4s ease-in-out {idx * 0.35:.2f}s infinite;" '
        c.add(f'<g transform="translate({px}, {y0})"><g {fl}>')
        c.add(f'<rect width="{cw}" height="{ch}" rx="14" fill="{plat["color"]}"/>')
        c.add(f'<g clip-path="url(#{clip_id})">')
        # Big faded watermark
        c.add(
            f'<g transform="translate({cw - 92}, {ch - 92}) rotate(-14) scale(4.2)" opacity="0.14">'
            f'<path d="{icon["path"]}" fill="{BG}"/>'
            f'</g>'
        )
        # Shine sweep
        if not STATIC_MODE:
            c.add(
                f'<polygon points="0,0 70,0 20,{ch} -50,{ch}" fill="url(#cp-shine)" '
                f'style="animation: cpShine 7s ease-in-out {idx * 0.7:.2f}s infinite;"/>'
            )
        c.add("</g>")

        # Foreground text & progress bar (auto-fit metric via hmtx)
        m_sz = 24
        while m_sz > 18 and fonts.measure("bricolage_800", m_sz, plat["metric"]) > (cw - 36):
            m_sz -= 1
        c.add(
            f'<g transform="translate(18, 16) scale(0.85)"><path d="{icon["path"]}" fill="{BG}"/></g>'
            + c.text_el("bricolage_800", 46, 32, plat["name"], 17, fill=BG)
            + c.text_el("mono", 18, 56, plat["handle"], 11, fill="#2A2622")
            + c.text_el("bricolage_800", 18, 92, plat["metric"], m_sz, fill=BG)
            + c.text_el("mono", 18, 113, plat["sub"], 11, fill="#26231F")
            + f'<rect x="18" y="126" width="{cw - 36}" height="6" rx="3" fill="rgba(15,16,18,0.18)"/>'
            + f'<rect x="18" y="126" width="{(cw - 36) * plat["progress"]:.1f}" height="6" rx="3" fill="{BG}"/>'
        )
        c.add("</g></g>")

    return c.render()


# ---------------------------------------------------------------------------
# Card 11a-11d: Four Pinned-Repo Solid-Colour Project Cards (630 x 250)
# ---------------------------------------------------------------------------

def render_project_half(fonts: FontKit, icons: dict[str, Any], proj: dict[str, Any]) -> str:
    bg = proj["color"]
    c = CardCanvas(fonts, 630, 250, bg=bg, border=shade_hex(bg, 0.86))
    c.add_def(
        '<clipPath id="proj-clip"><rect width="630" height="250" rx="18"/></clipPath>'
        '<linearGradient id="proj-shine" x1="0%" y1="0%" x2="100%" y2="0%">'
        '<stop offset="0%" stop-color="#FFFFFF" stop-opacity="0"/>'
        '<stop offset="50%" stop-color="#FFFFFF" stop-opacity="0.26"/>'
        '<stop offset="100%" stop-color="#FFFFFF" stop-opacity="0"/>'
        '</linearGradient>'
    )
    if not STATIC_MODE:
        c.add_style("""
        .proj-shine { animation: pShine 8s ease-in-out infinite; }
        @keyframes pShine {
          0%, 58% { transform: translateX(-260px); }
          88%, 100% { transform: translateX(780px); }
        }
        """)

    # Subtle GitHub repo watermark + shine
    c.add('<g clip-path="url(#proj-clip)">')
    c.add(
        f'<g transform="translate(505, 130) rotate(-12) scale(5.4)" opacity="0.11">'
        f'<path d="{icons["github"]["path"]}" fill="{BG}"/>'
        f'</g>'
    )
    if not STATIC_MODE:
        c.add('<polygon class="proj-shine" points="0,0 110,0 30,250 -80,250" fill="url(#proj-shine)"/>')
    c.add("</g>")

    # Repo icon
    c.add(
        f'<g transform="translate(26, 26)">'
        f'<path d="M2 2.5A2.5 2.5 0 0 1 4.5 0h8.75a.75.75 0 0 1 .75.75v12.5a.75.75 0 0 1-.75.75h-2.5a.75.75 0 0 1 0-1.5h1.75v-2h-8a1 1 0 0 0-.714 1.7.75.75 0 1 1-1.072 1.05A2.495 2.495 0 0 1 2 11.5Zm10.5-1h-8a1 1 0 0 0-1 1v6.708A2.486 2.486 0 0 1 4.5 9h8Z" fill="{BG}" transform="scale(1.35)"/>'
        f'</g>'
    )

    # Repo name sized cleanly so it never collides with Public chip
    repo_name = proj["repo"]
    title_sz = 23
    while title_sz > 15 and fonts.measure("bricolage_800", title_sz, repo_name) > 445:
        title_sz -= 1
    c.add(c.text_el("bricolage_800", 58, 43, repo_name, title_sz, fill=BG))

    # Public chip
    pub_w = fonts.measure("mono", 11, "Public") + 18
    c.add(
        f'<rect x="{604 - pub_w:.1f}" y="24" width="{pub_w:.1f}" height="24" rx="12" fill="rgba(15,16,18,0.14)" stroke="rgba(15,16,18,0.36)" stroke-width="1"/>'
        + c.text_el("mono", 604 - pub_w / 2, 39.5, "Public", 11, fill=BG, anchor="middle")
    )

    # Subtitle
    c.add(c.text_el("mono", 28, 68, proj["subtitle"], 12, fill="#2A2622"))

    # Two-line wrapped description
    lines = fonts.wrap_lines("bricolage_500", 16, proj["desc"], 565, max_lines=2)
    for l_idx, line in enumerate(lines):
        c.add(c.text_el("bricolage_500", 28, 108 + l_idx * 24, line, 16, fill=BG))

    # Language pill + tech-logo chips at bottom
    lang_txt = proj["lang"]
    lw = fonts.measure("mono", 11.5, lang_txt) + 32
    c.add(
        f'<rect x="28" y="190" width="{lw:.1f}" height="30" rx="15" fill="{BG}"/>'
        f'<circle cx="43" cy="205" r="4.5" fill="{bg}"/>'
        + c.text_el("mono", 54, 209, lang_txt, 11.5, fill=TEXT)
    )

    cx_chip = 28 + lw + 12
    for slug, lbl in proj["tech"]:
        icon = icons[slug]
        tw = fonts.measure("mono", 11, lbl) + 34
        if cx_chip + tw > 606:
            break
        c.add(
            f'<rect x="{cx_chip:.1f}" y="190" width="{tw:.1f}" height="30" rx="15" fill="rgba(15,16,18,0.12)" stroke="rgba(15,16,18,0.28)" stroke-width="1"/>'
            f'<g transform="translate({cx_chip + 10:.1f}, 198) scale(0.58)"><path d="{icon["path"]}" fill="{BG}"/></g>'
            + c.text_el("mono", cx_chip + 27, 209, lbl, 11, fill=BG)
        )
        cx_chip += tw + 8

    return c.render()


# ---------------------------------------------------------------------------
# Card 12a-12g: Seven Link Buttons (172 x 58)
# ---------------------------------------------------------------------------

def render_link_button(fonts: FontKit, icons: dict[str, Any], link: dict[str, Any]) -> str:
    c = CardCanvas(fonts, 172, 58)
    icon = icons[link["slug"]]
    acc = link["accent"]

    if not STATIC_MODE:
        c.add_style("""
        .btn-glow { animation: btnPulse 3.2s ease-in-out infinite; }
        @keyframes btnPulse {
          0%, 100% { opacity: 0.65; transform: scaleX(0.88); }
          50% { opacity: 1; transform: scaleX(1); }
        }
        """)
    c.add_def(
        f'<linearGradient id="ul-grad" x1="0%" y1="0%" x2="100%" y2="0%">'
        f'<stop offset="0%" stop-color="{acc}" stop-opacity="0"/>'
        f'<stop offset="50%" stop-color="{acc}" stop-opacity="1"/>'
        f'<stop offset="100%" stop-color="{acc}" stop-opacity="0"/>'
        f'</linearGradient>'
    )

    # Center icon + label cleanly using hmtx width
    lbl = link["label"]
    lbl_w = fonts.measure("bricolage_700", 15, lbl)
    total_w = 20 + 9 + lbl_w
    sx = (172 - total_w) / 2.0
    c.add(
        f'<g transform="translate({sx:.1f}, 18) scale(0.82)"><path d="{icon["path"]}" fill="{acc}"/></g>'
        + c.text_el("bricolage_700", sx + 29, 33, lbl, 15, fill=TEXT)
    )
    glow_cls = "" if STATIC_MODE else 'class="btn-glow" '
    c.add(
        f'<rect {glow_cls}x="24" y="48" width="124" height="3" rx="1.5" '
        f'fill="url(#ul-grad)" style="transform-origin: 86px 49px;"/>'
    )
    return c.render()


# ---------------------------------------------------------------------------
# Card 13: Monospace Typing Footer (1280 x 84)
# ---------------------------------------------------------------------------

def render_footer(fonts: FontKit) -> str:
    c = CardCanvas(fonts, 1280, 84)
    prompt = f"~/{USERNAME} $"
    msg = PROFILE["footer"]
    pw = fonts.measure("mono", 16, prompt)
    mw = fonts.measure("mono", 16, msg)
    total_w = pw + 12 + mw + 16
    sx = (1280 - total_w) / 2.0
    y = 48

    c.add(c.text_el("mono", sx, y, prompt, 16, fill=SAGE))
    tx = sx + pw + 12

    if STATIC_MODE:
        c.add(c.text_el("mono", tx, y, msg, 16, fill=TEXT))
        c.add(f'<rect x="{tx + mw + 6:.1f}" y="{y - 14}" width="10" height="18" rx="2" fill="{TANGERINE}"/>')
    else:
        c.add_def(
            f'<clipPath id="ft-clip"><rect x="{tx:.1f}" y="{y - 20}" width="0" height="28">'
            f'<animate attributeName="width" calcMode="discrete" dur="10s" repeatCount="indefinite" '
            + _typewriter_anim(fonts, "mono", 16, msg, 0, 1, offset=0.0, pad=3.0)
            + f'/></rect></clipPath>'
        )
        c.add_style("""
        .ft-blink { animation: ftBlink 0.9s steps(1, end) infinite; }
        @keyframes ftBlink {
          0%, 50% { opacity: 1; }
          51%, 100% { opacity: 0; }
        }
        """)
        x_anim = (
            f'<animate attributeName="x" calcMode="discrete" dur="10s" repeatCount="indefinite" '
            + _typewriter_anim(fonts, "mono", 16, msg, 0, 1, offset=tx + 4.0, pad=0.0)
            + '/>'
        )
        c.add(f'<g clip-path="url(#ft-clip)">{c.text_el("mono", tx, y, msg, 16, fill=TEXT)}</g>')
        c.add(f'<rect class="ft-blink" x="{tx:.1f}" y="{y - 14}" width="10" height="18" rx="2" fill="{TANGERINE}">{x_anim}</rect>')

    return c.render()


# ---------------------------------------------------------------------------
# Main Runner + XML Validation
# ---------------------------------------------------------------------------

def main() -> None:
    CARDS_DIR.mkdir(parents=True, exist_ok=True)
    icons = json.loads(ICONS_PATH.read_text(encoding="utf-8"))
    fonts = FontKit()
    data = fetch_github_data(USERNAME)

    outputs: dict[str, str] = {
        "01-header.svg": render_header(fonts, icons, data),
        "02-about.svg": render_about_chat(fonts, data),
        "03-tech-stack.svg": render_tech_stack(fonts, icons),
        "04a-stats.svg": render_stats_half(fonts, data),
        "04b-languages.svg": render_languages_half(fonts, data),
        "05-streak.svg": render_streak(fonts, data),
        "06-tetris.svg": render_tetris(fonts, data),
        "07-activity.svg": render_activity_ribbon(fonts, data),
        "08-trophies.svg": render_trophies(fonts, data),
        "09-achievements.svg": render_achievements(fonts, data),
        "10-competitive.svg": render_competitive(fonts, icons),
        "13-footer.svg": render_footer(fonts),
    }

    for proj in PROFILE["projects"]:
        outputs[proj["file"]] = render_project_half(fonts, icons, proj)
    for link in PROFILE["links"]:
        outputs[link["file"]] = render_link_button(fonts, icons, link)

    for fname, svg_text in sorted(outputs.items()):
        ET.fromstring(svg_text)  # Strict XML validation
        out_path = CARDS_DIR / fname
        out_path.write_text(svg_text, encoding="utf-8")
        print(f"Wrote {fname} ({len(svg_text) // 1024} KB)")


if __name__ == "__main__":
    main()
