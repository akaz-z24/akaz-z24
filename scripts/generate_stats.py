#!/usr/bin/env python3
"""Generate a modern 3D-styled GitHub analytics card for the profile README."""

import html
import json
import os
import re
import sys
import urllib.request
from datetime import datetime
from pathlib import Path

USERNAME = os.environ.get("PROFILE_USERNAME", "akaz-z24")
TOKEN = os.environ.get("GITHUB_TOKEN")
OUT_PATH = Path(__file__).resolve().parent.parent / "assets" / "stats-3d.svg"

API = "https://api.github.com"
UA = "akaz-z24-profile-card"


def fetch(url: str, accept: str = "application/vnd.github+json") -> str:
    headers = {"User-Agent": UA, "Accept": accept}
    if TOKEN:
        headers["Authorization"] = f"Bearer {TOKEN}"
        headers["X-GitHub-Api-Version"] = "2022-11-28"
    req = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(req, timeout=30) as resp:
        return resp.read().decode("utf-8", errors="replace")


def get_json(url: str):
    return json.loads(fetch(url))


def collect_stats():
    user = get_json(f"{API}/users/{USERNAME}")
    repos = get_json(f"{API}/users/{USERNAME}/repos?per_page=100&type=owner")

    lang_bytes = {}
    for repo in repos:
        if repo.get("fork"):
            continue
        try:
            langs = get_json(repo["languages_url"])
        except Exception:
            continue
        for name, size in langs.items():
            lang_bytes[name] = lang_bytes.get(name, 0) + int(size)
    total_bytes = sum(lang_bytes.values()) or 1
    top_langs = sorted(lang_bytes.items(), key=lambda x: x[1], reverse=True)[:5]
    top_langs = [(n, b, b / total_bytes * 100) for n, b in top_langs]
    if not top_langs:
        top_langs = [("Code", 1, 100.0)]

    # Contribution calendar (public HTML fragment)
    cal_html = fetch(f"https://github.com/users/{USERNAME}/contributions", accept="text/html")
    tooltips = {}
    for m in re.finditer(r"<tool-tip\b([^>]*)>([^<]*)</tool-tip>", cal_html):
        attrs, text = m.group(1), m.group(2)
        fm = re.search(r'for="([^"]+)"', attrs)
        if fm:
            tooltips[fm.group(1)] = html.unescape(text).strip()

    days = {}
    for tag in re.findall(r"<td\b[^>]*>", cal_html):
        dm = re.search(r'data-date="([0-9]{4}-[0-9]{2}-[0-9]{2})"', tag)
        im = re.search(r'id="([^"]+)"', tag)
        if not dm or not im:
            continue
        tip = tooltips.get(im.group(1), "")
        cm = re.match(r"^([\d,]+)\s+contribution", tip)
        count = int(cm.group(1).replace(",", "")) if cm else 0
        days[dm.group(1)] = count

    dates = sorted(days)
    total_contrib = sum(days.values())
    active_days = sum(1 for d in dates if days[d] > 0)

    # Current streak
    current = 0
    for d in reversed(dates):
        if days[d] > 0:
            current += 1
        else:
            break
    # Longest streak
    longest = 0
    run = 0
    for d in dates:
        if days[d] > 0:
            run += 1
            longest = max(longest, run)
        else:
            run = 0
    best_day = max(dates, key=lambda d: days[d]) if dates else ""
    best_count = days.get(best_day, 0)

    # Monthly buckets (last 12)
    monthly = {}
    for d in dates:
        monthly[d[:7]] = monthly.get(d[:7], 0) + days[d]
    months = sorted(monthly)[-12:]
    month_labels = [datetime.strptime(m, "%Y-%m").strftime("%b") for m in months]
    month_values = [monthly[m] for m in months]

    # Trim leading empty months so the chart focuses on active months
    first_active = next((i for i, v in enumerate(month_values) if v > 0), 0)
    if len(month_values) - first_active >= 6:
        month_values = month_values[first_active:]
        month_labels = month_labels[first_active:]

    joined = datetime.strptime(user["created_at"][:10], "%Y-%m-%d").strftime("%b %Y")
    location = user.get("location") or "—"

    return {
        "login": user.get("login", USERNAME),
        "contrib": total_contrib,
        "streak": current,
        "longest": longest,
        "repos": user.get("public_repos", len(repos)),
        "followers": user.get("followers", 0),
        "active_days": active_days,
        "best_count": best_count,
        "joined": joined,
        "location": location,
        "langs": top_langs,
        "months": month_labels,
        "values": month_values,
    }


def esc(value) -> str:
    return html.escape(str(value), quote=True)


def cube(x, y, s, c_top, c_left, c_right):
    """Small isometric 3D cube."""
    return (
        f'<g>'
        f'<polygon points="{x},{y} {x+s},{y-s*0.55} {x+2*s},{y} {x+s},{y+s*0.55}" fill="{c_top}"/>'
        f'<polygon points="{x},{y} {x+s},{y+s*0.55} {x+s},{y+s*0.55+s} {x},{y+s}" fill="{c_left}"/>'
        f'<polygon points="{x+s},{y+s*0.55} {x+2*s},{y} {x+2*s},{y+s} {x+s},{y+s*0.55+s}" fill="{c_right}"/>'
        f'</g>'
    )


def build_svg(d: dict) -> str:
    W, H = 1200, 760
    values = d["values"]
    max_val = max(values) or 1

    # ---- header
    parts = []
    parts.append(f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-labelledby="title desc">
<title id="title">{esc(d["login"])} GitHub Analytics</title>
<desc id="desc">Modern 3D style GitHub analytics dashboard showing contributions, streaks, repositories, followers and top languages.</desc>
<defs>
  <linearGradient id="bg" x1="0" y1="0" x2="1" y2="1">
    <stop offset="0" stop-color="#050816"/>
    <stop offset="0.55" stop-color="#0a1024"/>
    <stop offset="1" stop-color="#0b1622"/>
  </linearGradient>
  <radialGradient id="glowPurple" cx="50%" cy="50%" r="50%">
    <stop offset="0" stop-color="#8B5CF6" stop-opacity="0.38"/>
    <stop offset="1" stop-color="#8B5CF6" stop-opacity="0"/>
  </radialGradient>
  <radialGradient id="glowCyan" cx="50%" cy="50%" r="50%">
    <stop offset="0" stop-color="#06B6D4" stop-opacity="0.30"/>
    <stop offset="1" stop-color="#06B6D4" stop-opacity="0"/>
  </radialGradient>
  <linearGradient id="panel" x1="0" y1="0" x2="1" y2="1">
    <stop offset="0" stop-color="#111a33" stop-opacity="0.96"/>
    <stop offset="1" stop-color="#0a1122" stop-opacity="0.96"/>
  </linearGradient>
  <linearGradient id="tile" x1="0" y1="0" x2="1" y2="1">
    <stop offset="0" stop-color="#16213e"/>
    <stop offset="1" stop-color="#0c1428"/>
  </linearGradient>
  <linearGradient id="tileGloss" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="#ffffff" stop-opacity="0.10"/>
    <stop offset="0.45" stop-color="#ffffff" stop-opacity="0"/>
  </linearGradient>
  <linearGradient id="textGrad" x1="0" y1="0" x2="1" y2="0">
    <stop offset="0" stop-color="#C4B5FD"/>
    <stop offset="0.5" stop-color="#A78BFA"/>
    <stop offset="1" stop-color="#22D3EE"/>
  </linearGradient>
  <linearGradient id="barFront" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="#C4B5FD"/>
    <stop offset="0.45" stop-color="#8B5CF6"/>
    <stop offset="1" stop-color="#5B21B6"/>
  </linearGradient>
  <linearGradient id="barFrontHot" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="#A5F3FC"/>
    <stop offset="0.45" stop-color="#22D3EE"/>
    <stop offset="1" stop-color="#0E7490"/>
  </linearGradient>
  <linearGradient id="barTop" x1="0" y1="0" x2="1" y2="1">
    <stop offset="0" stop-color="#EDE9FE"/>
    <stop offset="1" stop-color="#A78BFA"/>
  </linearGradient>
  <linearGradient id="borderGrad" x1="0" y1="0" x2="1" y2="1">
    <stop offset="0" stop-color="#8B5CF6" stop-opacity="0.65"/>
    <stop offset="0.5" stop-color="#ffffff" stop-opacity="0.08"/>
    <stop offset="1" stop-color="#06B6D4" stop-opacity="0.55"/>
  </linearGradient>
  <pattern id="grid" width="42" height="42" patternUnits="userSpaceOnUse">
    <path d="M 42 0 L 0 0 0 42" fill="none" stroke="#ffffff" stroke-opacity="0.035" stroke-width="1"/>
  </pattern>
  <filter id="shadow" x="-20%" y="-20%" width="140%" height="160%">
    <feDropShadow dx="0" dy="16" stdDeviation="16" flood-color="#000000" flood-opacity="0.55"/>
  </filter>
  <filter id="softShadow" x="-30%" y="-30%" width="160%" height="170%">
    <feDropShadow dx="0" dy="8" stdDeviation="8" flood-color="#000000" flood-opacity="0.45"/>
  </filter>
  <filter id="glow" x="-60%" y="-60%" width="220%" height="220%">
    <feGaussianBlur stdDeviation="7" result="b"/>
    <feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge>
  </filter>
  <filter id="blurXL" x="-60%" y="-60%" width="220%" height="220%">
    <feGaussianBlur stdDeviation="55"/>
  </filter>
  <clipPath id="cardClip"><rect x="56" y="170" width="620" height="330" rx="24"/></clipPath>
</defs>
<rect width="{W}" height="{H}" rx="32" fill="url(#bg)"/>
<rect width="{W}" height="{H}" rx="32" fill="url(#grid)"/>
<circle cx="140" cy="60" r="300" fill="url(#glowPurple)" filter="url(#blurXL)"/>
<circle cx="1080" cy="700" r="320" fill="url(#glowCyan)" filter="url(#blurXL)"/>
<rect x="1" y="1" width="{W-2}" height="{H-2}" rx="31" fill="none" stroke="url(#borderGrad)" stroke-width="1.5"/>
''')

    # header
    parts.append('''<g font-family="'Segoe UI', 'Inter', 'Helvetica Neue', Arial, sans-serif">
<rect x="56" y="42" width="218" height="30" rx="15" fill="#8B5CF6" fill-opacity="0.14" stroke="#8B5CF6" stroke-opacity="0.45"/>
<circle cx="74" cy="57" r="4" fill="#22D3EE"/>
<text x="88" y="61" font-size="11" font-weight="700" letter-spacing="2" fill="#C4B5FD">PROFILE METRICS</text>
<text x="56" y="116" font-size="36" font-weight="800" fill="url(#textGrad)">AkazZ <tspan fill="#F8FAFC" font-weight="700">• GitHub Analytics</tspan></text>
<text x="56" y="142" font-size="13" fill="#94A3B8">A modern 3D snapshot of contributions, streaks, repositories &amp; languages</text>
<rect x="952" y="72" width="192" height="34" rx="17" fill="#06B6D4" fill-opacity="0.12" stroke="#22D3EE" stroke-opacity="0.4"/>
<circle cx="972" cy="89" r="4" fill="#34D399"/>
<text x="984" y="93" font-size="11" font-weight="700" letter-spacing="1.5" fill="#A5F3FC">UPDATED DAILY</text>
</g>
''')

    # ---------- contribution momentum card
    cx, cy, cw, ch = 56, 170, 620, 330
    parts.append(f'''<g font-family="'Segoe UI', 'Inter', 'Helvetica Neue', Arial, sans-serif">
<rect x="{cx}" y="{cy+8}" width="{cw}" height="{ch}" rx="24" fill="#030712"/>
<rect x="{cx}" y="{cy}" width="{cw}" height="{ch}" rx="24" fill="url(#panel)" stroke="#ffffff" stroke-opacity="0.09" filter="url(#shadow)"/>
<path d="M {cx+24} {cy+1} H {cx+cw-24}" stroke="#ffffff" stroke-opacity="0.22" stroke-width="1"/>
<text x="{cx+30}" y="{cy+36}" font-size="16" font-weight="700" fill="#F1F5F9">Contribution Momentum</text>
<text x="{cx+30}" y="{cy+56}" font-size="11" fill="#64748B">Monthly contributions rhythm • recent activity</text>
<text x="{cx+cw-30}" y="{cy+36}" font-size="12" font-weight="600" fill="#A78BFA" text-anchor="end">Total {d["contrib"]:,}</text>
''')
    base_y = cy + 266
    top_y = cy + 92
    plot_x0 = cx + 34
    plot_w = cw - 68
    plot_h = base_y - top_y
    # grid lines
    for i in range(5):
        gy = base_y - plot_h * i / 4
        op = "0.10" if i == 0 else "0.06"
        parts.append(f'<line x1="{plot_x0}" y1="{gy:.1f}" x2="{plot_x0+plot_w}" y2="{gy:.1f}" stroke="#ffffff" stroke-opacity="{op}" stroke-width="1" stroke-dasharray="4 6"/>')
    # bars
    n = len(values)
    slot = plot_w / n
    bw = min(42, slot * 0.5)
    depth = 8
    for i, v in enumerate(values):
        h = (v / max_val) * (plot_h - 22) if v else 0
        bx = plot_x0 + i * slot + (slot - bw) / 2
        by = base_y - h
        is_peak = v == max_val and v > 0
        front = "url(#barFrontHot)" if is_peak else "url(#barFront)"
        side = "#155E75" if is_peak else "#3B0F8C"
        topf = "#CFFAFE" if is_peak else "#EDE9FE"
        glow_attr = ' filter="url(#glow)"' if is_peak else ''
        if h > 0:
            lx, rx_ = bx + bw, bx + bw + depth
            parts.append(f'''<g>
<polygon points="{bx:.1f},{by:.1f} {bx+depth:.1f},{by-depth*0.75:.1f} {rx_:.1f},{by-depth*0.75:.1f} {rx_:.1f},{base_y-depth*0.75:.1f} {bx+bw:.1f},{base_y:.1f}" fill="{side}" fill-opacity="0.92"/>
<rect x="{bx:.1f}" y="{by:.1f}" width="{bw:.1f}" height="{h:.1f}" rx="4" fill="{front}"{glow_attr}/>
<polygon points="{bx:.1f},{by:.1f} {bx+depth:.1f},{by-depth*0.75:.1f} {bx+bw+depth:.1f},{by-depth*0.75:.1f} {bx+bw:.1f},{by:.1f}" fill="{topf}" fill-opacity="0.95"/>
<rect x="{bx+2:.1f}" y="{by+2:.1f}" width="4" height="{max(h-6,0):.1f}" rx="2" fill="#ffffff" fill-opacity="0.18"/>
<text x="{bx+bw/2:.1f}" y="{by-9:.1f}" font-size="9.5" font-weight="600" fill="#CBD5E1" text-anchor="middle">{v}</text>
</g>''')
        label = d["months"][i] if i < len(d["months"]) else ""
        parts.append(f'<text x="{bx+bw/2:.1f}" y="{base_y+22:.1f}" font-size="10" fill="#64748B" text-anchor="middle">{esc(label)}</text>')
    # soft floor reflection under chart
    parts.append(f'<rect x="{plot_x0}" y="{base_y+2}" width="{plot_w}" height="1.5" fill="url(#textGrad)" opacity="0.55"/></g>')

    # ---------- 6 stat tiles
    tiles = [
        ("Total Contributions", f'{d["contrib"]:,}', "last 12 months", ("#C4B5FD", "#8B5CF6", "#4C1D95")),
        ("Current Streak", f'{d["streak"]}', "days in a row", ("#A5F3FC", "#22D3EE", "#0E7490")),
        ("Longest Streak", f'{d["longest"]}', "personal best", ("#F9A8D4", "#EC4899", "#831843")),
        ("Public Repos", f'{d["repos"]}', "shipped & shared", ("#FDE68A", "#F59E0B", "#78350F")),
        ("Followers", f'{d["followers"]}', "awesome people", ("#86EFAC", "#22C55E", "#14532D")),
        ("Active Days", f'{d["active_days"]}', "days with commits", ("#C4B5FD", "#818CF8", "#312E81")),
    ]
    col_x = [700, 934]
    row_y = [170, 288, 406]
    tw, th, gap = 210, 94, 24
    parts.append(f'''<g font-family="'Segoe UI', 'Inter', 'Helvetica Neue', Arial, sans-serif">''')
    for idx, (label, value, sub, cols) in enumerate(tiles):
        col, row = idx % 2, idx // 2
        x = col_x[col]
        y = row_y[row]
        parts.append(f'''<g>
<rect x="{x}" y="{y+5}" width="{tw}" height="{th}" rx="20" fill="#030712"/>
<rect x="{x}" y="{y}" width="{tw}" height="{th}" rx="20" fill="url(#tile)" stroke="#ffffff" stroke-opacity="0.10" filter="url(#softShadow)"/>
<rect x="{x+1}" y="{y+1}" width="{tw-2}" height="{th-2}" rx="19" fill="url(#tileGloss)"/>
<text x="{x+20}" y="{y+25}" font-size="10" font-weight="700" letter-spacing="1.3" fill="#94A3B8">{esc(label.upper())}</text>
<text x="{x+20}" y="{y+63}" font-size="32" font-weight="800" fill="url(#textGrad)">{esc(value)}</text>
<text x="{x+20}" y="{y+81}" font-size="10" fill="#64748B">{esc(sub)}</text>
{cube(x + tw - 46, y + 36, 15, cols[0], cols[1], cols[2])}
<circle cx="{x+tw-31}" cy="{y+20}" r="26" fill="{cols[1]}" fill-opacity="0.14" filter="url(#blurXL)"/>
</g>''')
    parts.append('</g>')

    # ---------- languages card
    lx, ly, lw, lh = 56, 530, 620, 198
    parts.append(f'''<g font-family="'Segoe UI', 'Inter', 'Helvetica Neue', Arial, sans-serif">
<rect x="{lx}" y="{ly+6}" width="{lw}" height="{lh}" rx="24" fill="#030712"/>
<rect x="{lx}" y="{ly}" width="{lw}" height="{lh}" rx="24" fill="url(#panel)" stroke="#ffffff" stroke-opacity="0.09" filter="url(#shadow)"/>
<path d="M {lx+24} {ly+1} H {lx+lw-24}" stroke="#ffffff" stroke-opacity="0.20" stroke-width="1"/>
<text x="{lx+30}" y="{ly+34}" font-size="16" font-weight="700" fill="#F1F5F9">Top Languages</text>
<text x="{lx+30}" y="{ly+53}" font-size="11" fill="#64748B">By bytes of code across public repositories</text>
''')
    palette = [("#C4B5FD", "#8B5CF6", "#5B21B6"), ("#A5F3FC", "#22D3EE", "#0E7490"),
               ("#F9A8D4", "#EC4899", "#831843"), ("#FDE68A", "#F59E0B", "#92400E"),
               ("#86EFAC", "#22C55E", "#166534")]
    bar_x = lx + 150
    bar_max_w = 330
    pct_x = lx + lw - 30
    row_start = ly + 86
    row_gap = 29
    for i, (name, _bytes, pct) in enumerate(d["langs"][:5]):
        ry = row_start + i * row_gap
        light, mid, dark = palette[i % len(palette)]
        w = max(8, min(1.0, pct / 100.0) * bar_max_w)
        parts.append(f'''<g>
<text x="{lx+30}" y="{ry+4}" font-size="11.5" font-weight="600" fill="#CBD5E1">{esc(name)}</text>
<rect x="{bar_x}" y="{ry-5}" width="{bar_max_w}" height="10" rx="5" fill="#0B1222" stroke="#ffffff" stroke-opacity="0.06"/>
<rect x="{bar_x}" y="{ry-3}" width="{w:.1f}" height="10" rx="5" fill="{dark}" fill-opacity="0.85"/>
<rect x="{bar_x}" y="{ry-5}" width="{w:.1f}" height="9" rx="4.5" fill="{mid}"/>
<rect x="{bar_x+1.5}" y="{ry-4.5}" width="{max(w-3,0):.1f}" height="2.2" rx="1.1" fill="{light}" fill-opacity="0.75"/>
<text x="{pct_x}" y="{ry+4}" font-size="11" font-weight="700" fill="{light}" text-anchor="end">{pct:.1f}%</text>
</g>''')
    parts.append('</g>')

    # ---------- profile pulse card
    rx0, ry0, rw, rh = 700, 530, 444, 198
    parts.append(f'''<g font-family="'Segoe UI', 'Inter', 'Helvetica Neue', Arial, sans-serif">
<rect x="{rx0}" y="{ry0+6}" width="{rw}" height="{rh}" rx="24" fill="#030712"/>
<rect x="{rx0}" y="{ry0}" width="{rw}" height="{rh}" rx="24" fill="url(#panel)" stroke="#ffffff" stroke-opacity="0.09" filter="url(#shadow)"/>
<path d="M {rx0+24} {ry0+1} H {rx0+rw-24}" stroke="#ffffff" stroke-opacity="0.20" stroke-width="1"/>
<text x="{rx0+30}" y="{ry0+34}" font-size="16" font-weight="700" fill="#F1F5F9">Profile Pulse</text>
<text x="{rx0+30}" y="{ry0+53}" font-size="11" fill="#64748B">A few extras beyond the numbers</text>
''')
    top_lang_name, _tb, top_lang_pct = d["langs"][0]
    pulse = [
        ("LOCATION", d["location"]),
        ("JOINED GITHUB", d["joined"]),
        ("BEST DAY", f'{d["best_count"]} contributions'),
        ("TOP LANGUAGE", f"{top_lang_name} • {top_lang_pct:.1f}%"),
    ]
    chip_w, chip_h = 185, 49
    chip_gap = 14
    for i, (lab, val) in enumerate(pulse):
        col, row = i % 2, i // 2
        px = rx0 + 30 + col * (chip_w + chip_gap)
        py = ry0 + 76 + row * (chip_h + 12)
        parts.append(f'''<g>
<rect x="{px}" y="{py}" width="{chip_w}" height="{chip_h}" rx="14" fill="#0B1428" stroke="#ffffff" stroke-opacity="0.08"/>
<rect x="{px+1}" y="{py+1}" width="{chip_w-2}" height="{chip_h-2}" rx="13" fill="url(#tileGloss)"/>
<text x="{px+14}" y="{py+19}" font-size="8.5" font-weight="700" letter-spacing="1.2" fill="#64748B">{esc(lab)}</text>
<text x="{px+14}" y="{py+38}" font-size="13" font-weight="700" fill="#E2E8F0">{esc(val)}</text>
</g>''')
    parts.append('</g>')

    parts.append('</svg>\n')
    return "".join(parts)


def main():
    try:
        data = collect_stats()
    except Exception as exc:
        print(f"Failed to collect stats: {exc}", file=sys.stderr)
        sys.exit(1)
    svg = build_svg(data)
    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUT_PATH.write_text(svg, encoding="utf-8", newline="\n")
    print(f"Generated {OUT_PATH} ({len(svg):,} bytes)")
    print("Stats:", {k: v for k, v in data.items() if k not in ("months", "values")})


if __name__ == "__main__":
    main()
