"""Generate a modern 3D-style tech stack card for the GitHub README.

Icons are fetched once at generation time and inlined into the SVG so the
final image has no external dependencies inside GitHub's image proxy.
"""

from __future__ import annotations

import re
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "assets" / "tech-stack.svg"

DEVICON = "https://cdn.jsdelivr.net/gh/devicons/devicon@latest/icons/{path}"
SIMPLE = "https://raw.githubusercontent.com/simple-icons/simple-icons/develop/icons/{name}.svg"

CATEGORIES = [
    {
        "title": "Languages",
        "accent": "#8B5CF6",
        "accent2": "#6D28D9",
        "cols": 6,
        "items": [
            ("Java", DEVICON.format(path="java/java-original.svg"), None),
            ("JavaScript", DEVICON.format(path="javascript/javascript-original.svg"), None),
            ("Python", DEVICON.format(path="python/python-original.svg"), None),
            ("HTML5", DEVICON.format(path="html5/html5-original.svg"), None),
            ("CSS3", DEVICON.format(path="css3/css3-original.svg"), None),
            ("PowerShell", DEVICON.format(path="powershell/powershell-original.svg"), None),
        ],
    },
    {
        "title": "Frameworks & Libraries",
        "accent": "#06B6D4",
        "accent2": "#0E7490",
        "cols": 4,
        "items": [
            ("React", DEVICON.format(path="react/react-original.svg"), None),
            ("Node.js", DEVICON.format(path="nodejs/nodejs-original.svg"), None),
            ("Firebase", DEVICON.format(path="firebase/firebase-plain.svg"), None),
            ("Sequelize", DEVICON.format(path="sequelize/sequelize-original.svg"), None),
        ],
    },
    {
        "title": "Databases",
        "accent": "#10B981",
        "accent2": "#047857",
        "cols": 4,
        "items": [
            ("MongoDB", DEVICON.format(path="mongodb/mongodb-original.svg"), None),
            ("MySQL", DEVICON.format(path="mysql/mysql-original.svg"), None),
            ("PostgreSQL", DEVICON.format(path="postgresql/postgresql-original.svg"), None),
            ("SQLite", DEVICON.format(path="sqlite/sqlite-original.svg"), None),
        ],
    },
    {
        "title": "Cloud & DevOps",
        "accent": "#F59E0B",
        "accent2": "#B45309",
        "cols": 5,
        "items": [
            ("Google Cloud", DEVICON.format(path="googlecloud/googlecloud-original.svg"), None),
            ("Alibaba Cloud", SIMPLE.format(name="alibabacloud"), "#FF6A00"),
            ("Cloudflare", DEVICON.format(path="cloudflare/cloudflare-original.svg"), None),
            ("Nginx", DEVICON.format(path="nginx/nginx-original.svg"), None),
            ("Docker", DEVICON.format(path="docker/docker-original.svg"), None),
        ],
    },
    {
        "title": "Design & Tools",
        "accent": "#EC4899",
        "accent2": "#BE185D",
        "cols": 5,
        "items": [
            ("Figma", DEVICON.format(path="figma/figma-original.svg"), None),
            ("Canva", DEVICON.format(path="canva/canva-original.svg"), None),
            ("VS Code", DEVICON.format(path="vscode/vscode-original.svg"), None),
            ("Git", DEVICON.format(path="git/git-original.svg"), None),
            ("GitHub", DEVICON.format(path="github/github-original.svg"), "#FFFFFF"),
        ],
    },
]

W, H = 1200, 860


def fetch(url: str) -> str:
    req = urllib.request.Request(url, headers={"User-Agent": "akaz-z24-readme-builder"})
    with urllib.request.urlopen(req, timeout=30) as res:
        return res.read().decode("utf-8")


def esc(text: str) -> str:
    return (
        text.replace("&", "&amp;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
        .replace('"', "&quot;")
    )


def icon_inner(url: str, color_override: str | None) -> tuple[str, float]:
    raw = fetch(url)
    root = ET.fromstring(raw)
    vb = root.attrib.get("viewBox", "0 0 128 128").replace(",", " ").split()
    size = max(float(vb[2]), float(vb[3]))

    match = re.search(r"<svg[^>]*>(.*)</svg>", raw, flags=re.S | re.I)
    inner = match.group(1) if match else raw

    # Drop non-rendering metadata blocks
    inner = re.sub(r"<(script|style|metadata|title|desc)\b.*?</\1>", "", inner, flags=re.S | re.I)

    if color_override:
        # Force a single-color icon (used for dark icons on a dark card).
        inner = re.sub(r'fill="[^"]*"', "", inner)
        inner = re.sub(r'stroke="[^"]*"', "", inner)
        inner = f'<g fill="{color_override}">{inner}</g>'

    return inner, size


def build() -> str:
    parts: list[str] = []
    defs: list[str] = []

    defs.append(
        """
  <linearGradient id="bg" x1="0" y1="0" x2="1" y2="1">
    <stop offset="0" stop-color="#070B18"/>
    <stop offset="0.55" stop-color="#0A1022"/>
    <stop offset="1" stop-color="#081826"/>
  </linearGradient>
  <radialGradient id="glowA" cx="0.5" cy="0.5" r="0.5">
    <stop offset="0" stop-color="#8B5CF6" stop-opacity="0.32"/>
    <stop offset="1" stop-color="#8B5CF6" stop-opacity="0"/>
  </radialGradient>
  <radialGradient id="glowB" cx="0.5" cy="0.5" r="0.5">
    <stop offset="0" stop-color="#06B6D4" stop-opacity="0.26"/>
    <stop offset="1" stop-color="#06B6D4" stop-opacity="0"/>
  </radialGradient>
  <radialGradient id="glowC" cx="0.5" cy="0.5" r="0.5">
    <stop offset="0" stop-color="#EC4899" stop-opacity="0.16"/>
    <stop offset="1" stop-color="#EC4899" stop-opacity="0"/>
  </radialGradient>
  <linearGradient id="titleGrad" x1="0" y1="0" x2="1" y2="0">
    <stop offset="0" stop-color="#FFFFFF"/>
    <stop offset="0.55" stop-color="#C4B5FD"/>
    <stop offset="1" stop-color="#67E8F9"/>
  </linearGradient>
  <linearGradient id="cardGrad" x1="0" y1="0" x2="1" y2="1">
    <stop offset="0" stop-color="#111A30" stop-opacity="0.94"/>
    <stop offset="1" stop-color="#0A1222" stop-opacity="0.94"/>
  </linearGradient>
  <linearGradient id="tileGrad" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="#1D2944"/>
    <stop offset="1" stop-color="#111B30"/>
  </linearGradient>
  <linearGradient id="shine" x1="0" y1="0" x2="1" y2="0">
    <stop offset="0" stop-color="#FFFFFF" stop-opacity="0"/>
    <stop offset="0.5" stop-color="#FFFFFF" stop-opacity="0.38"/>
    <stop offset="1" stop-color="#FFFFFF" stop-opacity="0"/>
  </linearGradient>
  <filter id="cardShadow" x="-10%" y="-20%" width="120%" height="150%">
    <feDropShadow dx="0" dy="12" stdDeviation="14" flood-color="#000000" flood-opacity="0.45"/>
  </filter>
  <filter id="tileShadow" x="-30%" y="-20%" width="160%" height="160%">
    <feDropShadow dx="0" dy="6" stdDeviation="7" flood-color="#000000" flood-opacity="0.45"/>
  </filter>
  <pattern id="grid" width="42" height="42" patternUnits="userSpaceOnUse">
    <path d="M42 0H0V42" fill="none" stroke="#334155" stroke-opacity="0.10" stroke-width="1"/>
  </pattern>
  <linearGradient id="borderGrad" x1="0" y1="0" x2="1" y2="1">
    <stop offset="0" stop-color="#94A3B8" stop-opacity="0.34"/>
    <stop offset="0.5" stop-color="#94A3B8" stop-opacity="0.08"/>
    <stop offset="1" stop-color="#94A3B8" stop-opacity="0.22"/>
  </linearGradient>
"""
    )

    for i, cat in enumerate(CATEGORIES):
        a1, a2 = cat["accent"], cat["accent2"]
        defs.append(
            f"""
  <linearGradient id="c{i}face" x1="0" y1="0" x2="1" y2="1">
    <stop offset="0" stop-color="{a1}" stop-opacity="0.20"/>
    <stop offset="0.55" stop-color="#111B30" stop-opacity="0.96"/>
    <stop offset="1" stop-color="#0B1324" stop-opacity="0.98"/>
  </linearGradient>
  <linearGradient id="c{i}side" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="{a2}" stop-opacity="0.55"/>
    <stop offset="1" stop-color="#070C18"/>
  </linearGradient>
  <radialGradient id="c{i}iconGlow" cx="0.5" cy="0.5" r="0.5">
    <stop offset="0" stop-color="{a1}" stop-opacity="0.35"/>
    <stop offset="1" stop-color="{a1}" stop-opacity="0"/>
  </radialGradient>
  <linearGradient id="c{i}card" x1="0" y1="0" x2="1" y2="1">
    <stop offset="0" stop-color="#121C33" stop-opacity="0.96"/>
    <stop offset="1" stop-color="#0A1120" stop-opacity="0.96"/>
  </linearGradient>
  <linearGradient id="c{i}pill" x1="0" y1="0" x2="1" y2="0">
    <stop offset="0" stop-color="{a1}"/>
    <stop offset="1" stop-color="{a2}"/>
  </linearGradient>
"""
        )

    parts.append(f'<rect width="{W}" height="{H}" fill="url(#bg)"/>')
    parts.append(f'<rect width="{W}" height="{H}" fill="url(#grid)"/>')
    parts.append('<ellipse cx="120" cy="40" rx="460" ry="330" fill="url(#glowA)"/>')
    parts.append('<ellipse cx="1090" cy="160" rx="420" ry="320" fill="url(#glowB)"/>')
    parts.append('<ellipse cx="880" cy="800" rx="450" ry="300" fill="url(#glowC)"/>')
    parts.append(
        f'<rect x="0.75" y="0.75" width="{W - 1.5}" height="{H - 1.5}" rx="28" fill="none" stroke="url(#borderGrad)" stroke-width="1.5"/>'
    )

    # Header
    parts.append(
        """
  <g font-family="'Segoe UI', 'Inter', system-ui, -apple-system, sans-serif">
    <rect x="40" y="30" width="132" height="30" rx="15" fill="#8B5CF6" fill-opacity="0.12" stroke="#8B5CF6" stroke-opacity="0.45"/>
    <circle cx="58" cy="45" r="4" fill="#A78BFA"/>
    <text x="70" y="50" font-size="11.5" font-weight="700" letter-spacing="1.6" fill="#C4B5FD">MY TOOLKIT</text>
    <text x="40" y="106" font-size="48" font-weight="800" letter-spacing="-1" fill="url(#titleGrad)">Tech Stack</text>
    <text x="42" y="132" font-size="14" fill="#94A3B8">Modern tools &amp; technologies I use to design, build &amp; ship</text>
    <rect x="978" y="34" width="182" height="34" rx="17" fill="#06B6D4" fill-opacity="0.10" stroke="#06B6D4" stroke-opacity="0.40"/>
    <circle cx="998" cy="51" r="4" fill="#22D3EE"/>
    <text x="1010" y="56" font-size="11.5" font-weight="700" letter-spacing="1.2" fill="#67E8F9">24 TECHNOLOGIES</text>
  </g>
"""
    )

    # Card layout
    layouts = [
        (40, 156, 1120, 204),
        (40, 382, 548, 204),
        (612, 382, 548, 204),
        (40, 608, 548, 204),
        (612, 608, 548, 204),
    ]

    for i, (cat, (cx, cy, cw, ch)) in enumerate(zip(CATEGORIES, layouts)):
        a1, a2 = cat["accent"], cat["accent2"]
        title = esc(cat["title"])
        items = cat["items"]
        cols = cat["cols"]
        pad = 22
        gap = 14 if cols <= 4 else 12
        tw = (cw - pad * 2 - gap * (cols - 1)) / cols
        th = 122
        icons_top = cy + 58
        fs = 12.5 if cols <= 4 else 11.2

        # Card 3D body
        parts.append(
            f"""
  <g filter="url(#cardShadow)">
    <rect x="{cx}" y="{cy + 8}" width="{cw}" height="{ch}" rx="26" fill="url(#c{i}side)" opacity="0.75"/>
    <rect x="{cx}" y="{cy}" width="{cw}" height="{ch}" rx="26" fill="url(#c{i}card)" stroke="{a1}" stroke-opacity="0.28" stroke-width="1.2"/>
    <path d="M {cx + 26} {cy + 1.5} H {cx + cw - 26}" stroke="{a1}" stroke-opacity="0.55" stroke-width="2" stroke-linecap="round"/>
  </g>
  <g font-family="'Segoe UI', 'Inter', system-ui, -apple-system, sans-serif">
    <rect x="{cx + pad}" y="{cy + 18}" width="8" height="20" rx="4" fill="url(#c{i}pill)"/>
    <text x="{cx + pad + 18}" y="{cy + 34}" font-size="17" font-weight="700" fill="#F8FAFC">{title}</text>
    <rect x="{cx + cw - pad - 36}" y="{cy + 20}" width="36" height="20" rx="10" fill="{a1}" fill-opacity="0.13" stroke="{a1}" stroke-opacity="0.35"/>
    <text x="{cx + cw - pad - 18}" y="{cy + 34}" font-size="11" font-weight="700" fill="{a1}" text-anchor="middle">{len(items)}</text>
</g>
"""
        )

        for j, (label, url, override) in enumerate(items):
            inner, vb_size = icon_inner(url, override)
            tx = cx + pad + j * (tw + gap)
            ty = icons_top
            icon_size = 44 if cols >= 5 else 46
            ix = tx + tw / 2 - icon_size / 2
            iy = ty + 18
            scale = icon_size / vb_size
            label_esc = esc(label)

            parts.append(
                f"""
  <g>
    <rect x="{tx:.1f}" y="{ty + 7:.1f}" width="{tw:.1f}" height="{th}" rx="18" fill="url(#c{i}side)" opacity="0.85"/>
    <rect x="{tx:.1f}" y="{ty:.1f}" width="{tw:.1f}" height="{th}" rx="18" fill="url(#tileGrad)" stroke="{a1}" stroke-opacity="0.30" stroke-width="1"/>
    <rect x="{tx + 1.5:.1f}" y="{ty + 1.5:.1f}" width="{tw - 3:.1f}" height="{th - 3}" rx="16.5" fill="url(#c{i}face)" stroke="#FFFFFF" stroke-opacity="0.05"/>
    <path d="M {tx + 16:.1f} {ty + 2:.1f} H {tx + tw - 16:.1f}" stroke="url(#shine)" stroke-width="1.6" stroke-linecap="round"/>
    <ellipse cx="{tx + tw / 2:.1f}" cy="{ty + 42:.1f}" rx="33" ry="28" fill="url(#c{i}iconGlow)"/>
    <g transform="translate({ix:.2f} {iy:.2f}) scale({scale:.5f})">{inner}</g>
    <text x="{tx + tw / 2:.1f}" y="{ty + 102:.1f}" font-family="'Segoe UI', 'Inter', system-ui, -apple-system, sans-serif" font-size="{fs}" font-weight="600" fill="#E2E8F0" text-anchor="middle">{label_esc}</text>
  </g>
"""
            )

    parts.append(
        f"""
  <g font-family="'Segoe UI', 'Inter', system-ui, -apple-system, sans-serif" text-anchor="middle">
    <text x="{W / 2}" y="{H - 18}" font-size="11.5" letter-spacing="2.2" fill="#64748B">ALWAYS LEARNING  •  ALWAYS BUILDING</text>
  </g>
"""
    )

    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="Tech Stack">\n'
        f"<defs>{''.join(defs)}\n</defs>\n"
        + "\n".join(parts)
        + "\n</svg>\n"
    )


if __name__ == "__main__":
    OUT.parent.mkdir(parents=True, exist_ok=True)
    svg = build()
    OUT.write_text(svg, encoding="utf-8")
    ET.fromstring(svg)
    print(f"Generated {OUT} ({len(svg.encode('utf-8')):,} bytes)")
