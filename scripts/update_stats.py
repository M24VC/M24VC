#!/usr/bin/env python3
"""Refresh the bilingual GitHub profile charts from one synced data snapshot."""

from __future__ import annotations

import argparse
import collections
import datetime as dt
import html
import json
import math
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "assets"
DATA = ROOT / "data"
README = ROOT / "README.md"

THEMES = {
    "dark": {
        "bg": "#0D1826",
        "border": "#294056",
        "panel": "#101E30",
        "panel_stroke": "#263A50",
        "text": "#F8FAFC",
        "muted": "#B7C3D2",
        "dim": "#7B8CA2",
        "teal": "#2DD4BF",
        "teal_bright": "#5EEAD4",
        "amber": "#F59E0B",
        "coral": "#FB7185",
        "grid": "#94A3B8",
        "grid_opacity": "0.12",
        "glow_opacity": "0.24",
        "bar_bg": "#1A2A3E",
        "heat": ["#152337", "#0B4F4A", "#0F766E", "#14B8A6", "#5EEAD4"],
    },
    "light": {
        "bg": "#F7F5EF",
        "border": "#DEDCD4",
        "panel": "#FFFFFF",
        "panel_stroke": "#D7D4CB",
        "text": "#0F172A",
        "muted": "#475569",
        "dim": "#64748B",
        "teal": "#0F766E",
        "teal_bright": "#0D9488",
        "amber": "#D97706",
        "coral": "#E11D48",
        "grid": "#0F172A",
        "grid_opacity": "0.06",
        "glow_opacity": "0.10",
        "bar_bg": "#E7E3D9",
        "heat": ["#E8E4DA", "#CCFBF1", "#5EEAD4", "#14B8A6", "#0F766E"],
    },
}

LANG_COLORS = {
    "HTML": {"dark": "#F97316", "light": "#E34C26"},
    "TeX": {"dark": "#84CC16", "light": "#3D6117"},
    "JavaScript": {"dark": "#F1E05A", "light": "#CA8A04"},
    "Go": {"dark": "#00ADD8", "light": "#00ADD8"},
    "Python": {"dark": "#60A5FA", "light": "#3572A5"},
    "CSS": {"dark": "#A78BFA", "light": "#663399"},
    "Other": {"dark": "#64748B", "light": "#94A3B8"},
}

FONT_SANS = "Inter, 'Noto Sans TC', 'Microsoft JhengHei', 'PingFang TC', 'Segoe UI', sans-serif"
FONT_MONO = "'Cascadia Code', 'SFMono-Regular', Consolas, monospace"


def esc(value: object) -> str:
    return html.escape(str(value), quote=True)


def run_gh_json(*args: str):
    output = subprocess.check_output(["gh", *args], text=True, encoding="utf-8")
    return json.loads(output)


def fetch_snapshot(snapshot_date: str) -> dict:
    user = run_gh_json("api", "users/M24VC")
    repos = run_gh_json("api", "users/M24VC/repos?per_page=100&sort=updated")
    originals = [repo for repo in repos if not repo.get("fork")]

    language_bytes: collections.Counter[str] = collections.Counter()
    for repo in originals:
        langs = run_gh_json("api", f"repos/M24VC/{repo['name']}/languages")
        for name, size in langs.items():
            language_bytes[name] += int(size)

    query = """query {
      user(login: \"M24VC\") {
        contributionsCollection {
          contributionCalendar {
            totalContributions
            weeks { contributionDays { contributionCount date } }
          }
          totalCommitContributions
          totalRepositoriesWithContributedCommits
        }
      }
    }"""
    graph = run_gh_json("api", "graphql", "-f", f"query={query}")
    collection = graph["data"]["user"]["contributionsCollection"]
    calendar = collection["contributionCalendar"]
    days = sorted(
        (
            {"date": day["date"], "count": int(day["contributionCount"])}
            for week in calendar["weeks"]
            for day in week["contributionDays"]
        ),
        key=lambda day: day["date"],
    )

    longest = 0
    running = 0
    previous: dt.date | None = None
    for day in days:
        current_date = dt.date.fromisoformat(day["date"])
        if day["count"] > 0:
            if previous is not None and (current_date - previous).days == 1:
                running += 1
            else:
                running = 1
            longest = max(longest, running)
            previous = current_date
        else:
            running = 0
            previous = current_date

    last_active_index = max(i for i, day in enumerate(days) if day["count"] > 0)
    recent_streak = 0
    for i in range(last_active_index, -1, -1):
        if days[i]["count"] > 0:
            recent_streak += 1
        else:
            break

    total_bytes = sum(language_bytes.values()) or 1
    languages = [
        {
            "name": name,
            "bytes": size,
            "percent": round(size / total_bytes * 100, 2),
        }
        for name, size in language_bytes.most_common()
    ]

    return {
        "generated_at": snapshot_date,
        "user": {
            "login": user["login"],
            "name": user.get("name") or user["login"],
            "public_repos": int(user["public_repos"]),
            "followers": int(user.get("followers", 0)),
        },
        "stats": {
            "public_repos": int(user["public_repos"]),
            "original_repos": len(originals),
            "stars": sum(int(repo.get("stargazers_count", 0)) for repo in originals),
            "commits_1y": int(collection["totalCommitContributions"]),
            "contributions_1y": int(calendar["totalContributions"]),
            "contributed_repos_1y": int(collection["totalRepositoriesWithContributedCommits"]),
        },
        "languages": languages,
        "language_total_bytes": total_bytes,
        "contribution": {
            "total_1y": int(calendar["totalContributions"]),
            "commits_1y": int(collection["totalCommitContributions"]),
            "recent_streak": recent_streak,
            "longest_streak": longest,
            "active_days": sum(1 for day in days if day["count"] > 0),
            "max_day": max((day["count"] for day in days), default=0),
            "last_active": days[last_active_index]["date"],
            "days": days,
        },
    }


def svg_shell(uid: str, title: str, desc: str, width: int, height: int, theme: dict, body: str) -> str:
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" width="{width}" height="{height}" role="img" aria-labelledby="{uid}-title {uid}-desc">
  <title id="{uid}-title">{esc(title)}</title>
  <desc id="{uid}-desc">{esc(desc)}</desc>
  <defs>
    <clipPath id="{uid}-clip"><rect width="{width}" height="{height}" rx="20"/></clipPath>
    <pattern id="{uid}-grid" width="32" height="32" patternUnits="userSpaceOnUse">
      <circle cx="2" cy="2" r="1.1" fill="{theme['grid']}" opacity="{theme['grid_opacity']}"/>
    </pattern>
    <radialGradient id="{uid}-glow" cx="0" cy="0" r="1" gradientUnits="userSpaceOnUse" gradientTransform="translate(720 0) rotate(135) scale(360 260)">
      <stop offset="0" stop-color="{theme['teal_bright']}" stop-opacity="{theme['glow_opacity']}"/>
      <stop offset="0.6" stop-color="{theme['teal_bright']}" stop-opacity="0.03"/>
      <stop offset="1" stop-color="{theme['teal_bright']}" stop-opacity="0"/>
    </radialGradient>
    <linearGradient id="{uid}-accent" x1="0" y1="0" x2="{width}" y2="0" gradientUnits="userSpaceOnUse">
      <stop offset="0" stop-color="{theme['teal']}"/>
      <stop offset="0.42" stop-color="{theme['teal_bright']}"/>
      <stop offset="0.72" stop-color="{theme['amber']}"/>
      <stop offset="1" stop-color="{theme['coral']}"/>
    </linearGradient>
  </defs>
  <g clip-path="url(#{uid}-clip)">
    <rect width="{width}" height="{height}" fill="{theme['bg']}"/>
    <rect width="{width}" height="{height}" fill="url(#{uid}-grid)"/>
    <rect width="{width}" height="{height}" fill="url(#{uid}-glow)"/>
    <rect x="0" y="0" width="{width}" height="4" fill="url(#{uid}-accent)"/>
    {body}
    <rect x="0.75" y="0.75" width="{width - 1.5}" height="{height - 1.5}" rx="19.25" fill="none" stroke="{theme['border']}" stroke-width="1.5"/>
  </g>
</svg>
'''


def header(title: str, subtitle: str, snapshot_date: str, theme: dict, width: int) -> str:
    pill_w = 154
    pill_x = width - 32 - pill_w
    return f'''<g font-family="{FONT_SANS}">
      <rect x="32" y="24" width="28" height="3" rx="1.5" fill="{theme['teal']}"/>
      <text x="70" y="34" fill="{theme['text']}" font-size="21" font-weight="700">{esc(title)}</text>
      <text x="32" y="58" fill="{theme['muted']}" font-size="12.5" font-weight="500">{esc(subtitle)}</text>
    </g>
    <rect x="{pill_x}" y="22" width="{pill_w}" height="26" rx="13" fill="{theme['panel']}" stroke="{theme['border']}" stroke-width="1"/>
    <text x="{pill_x + pill_w / 2:.1f}" y="39" text-anchor="middle" fill="{theme['teal_bright']}" font-size="10.5" font-weight="700" letter-spacing="0.6" font-family="{FONT_MONO}">SYNCED · {esc(snapshot_date)}</text>'''


def render_stats(snapshot: dict, mode: str) -> str:
    theme = THEMES[mode]
    stats = snapshot["stats"]
    uid = f"stats-{mode}"
    metrics = [
        (stats["public_repos"], "公開專案", "Public repositories"),
        (stats["original_repos"], "原創專案", "Original repositories"),
        (stats["stars"], "獲得星數", "Stars earned"),
        (stats["commits_1y"], "近一年提交", "Commits · 1Y"),
        (stats["contributions_1y"], "近一年貢獻", "Contributions · 1Y"),
        (stats["contributed_repos_1y"], "參與專案", "Repos contributed · 1Y"),
    ]
    cols = [32, 270, 508]
    rows = [(110, 132, 148), (188, 210, 226)]
    parts = []
    for idx, (value, zh, en) in enumerate(metrics):
        col = cols[idx % 3]
        value_y, zh_y, en_y = rows[idx // 3]
        parts.append(
            f'<text x="{col}" y="{value_y}" fill="{theme["text"]}" font-size="32" font-weight="800" font-family="{FONT_SANS}">{esc(value)}</text>'
            f'<text x="{col}" y="{zh_y}" fill="{theme["muted"]}" font-size="13.5" font-weight="600" font-family="{FONT_SANS}">{esc(zh)}</text>'
            f'<text x="{col}" y="{en_y}" fill="{theme["dim"]}" font-size="11" font-weight="500" font-family="{FONT_SANS}">{esc(en)}</text>'
        )
    body = f'''{header('GitHub 數據 · GitHub Stats', '公開專案、貢獻與社群訊號 / Public repositories, contributions, and community signals', snapshot['generated_at'], theme, 760)}
    <line x1="246" y1="78" x2="246" y2="230" stroke="{theme['border']}" stroke-width="1"/>
    <line x1="484" y1="78" x2="484" y2="230" stroke="{theme['border']}" stroke-width="1"/>
    <line x1="32" y1="158" x2="728" y2="158" stroke="{theme['border']}" stroke-width="1"/>
    {''.join(parts)}'''
    desc = (
        f"GitHub stats / GitHub 統計資料: {stats['public_repos']} public repositories, "
        f"{stats['original_repos']} original repositories, {stats['stars']} stars, "
        f"{stats['commits_1y']} commits and {stats['contributions_1y']} contributions in the last year, "
        f"{stats['contributed_repos_1y']} contributed repositories."
    )
    return svg_shell(uid, "GitHub 數據 · GitHub Stats", desc, 760, 248, theme, body)


def language_rows(snapshot: dict) -> list[dict]:
    languages = snapshot["languages"]
    top = [dict(item) for item in languages[:6]]
    rest = languages[6:]
    other_bytes = sum(item["bytes"] for item in rest)
    if rest:
        other_pct = round(100 - sum(item["percent"] for item in top), 2)
        top.append({"name": "Other", "label": "其他 · Other", "bytes": other_bytes, "percent": max(other_pct, 0.0)})
    else:
        for item in top:
            item["label"] = item["name"]
    for item in top:
        item.setdefault("label", item["name"])
    return top


def render_languages(snapshot: dict, mode: str) -> str:
    theme = THEMES[mode]
    uid = f"languages-{mode}"
    rows = language_rows(snapshot)
    max_pct = max((row["percent"] for row in rows), default=1.0)
    cx, cy, radius, stroke = 170, 190, 68, 26
    circumference = 2 * math.pi * radius
    offset = 0.0
    arcs = [f'<circle cx="{cx}" cy="{cy}" r="{radius}" fill="none" stroke="{theme["bar_bg"]}" stroke-width="{stroke}"/>']
    for row in rows:
        color = LANG_COLORS.get(row["name"], LANG_COLORS["Other"])[mode]
        seg = circumference * row["percent"] / 100.0
        gap = 2.0 if seg > 7 else 0.0
        dash = max(seg - gap, 0.45)
        arcs.append(
            f'<circle cx="{cx}" cy="{cy}" r="{radius}" fill="none" stroke="{color}" stroke-width="{stroke}" '
            f'stroke-dasharray="{dash:.2f} {circumference - dash:.2f}" stroke-dashoffset="{-offset:.2f}" transform="rotate(-90 {cx} {cy})"/>'
        )
        offset += seg

    list_parts = []
    start_y = 108
    step = 25.5
    for idx, row in enumerate(rows):
        y = start_y + idx * step
        color = LANG_COLORS.get(row["name"], LANG_COLORS["Other"])[mode]
        bar_w = 162
        fill_w = max(2.0, bar_w * row["percent"] / max_pct) if row["percent"] > 0 else 0
        list_parts.append(
            f'<circle cx="356" cy="{y - 4}" r="5.2" fill="{color}"/>'
            f'<text x="370" y="{y}" fill="{theme["text"]}" font-size="13.5" font-weight="600" font-family="{FONT_SANS}">{esc(row["label"])}</text>'
            f'<rect x="480" y="{y - 9}" width="{bar_w}" height="7" rx="3.5" fill="{theme["bar_bg"]}"/>'
            f'<rect x="480" y="{y - 9}" width="{fill_w:.1f}" height="7" rx="3.5" fill="{color}"/>'
            f'<text x="728" y="{y}" text-anchor="end" fill="{theme["text"]}" font-size="13" font-weight="700" font-family="{FONT_SANS}">{row["percent"]:.2f}%</text>'
        )

    lang_count = len(snapshot["languages"])
    original_count = snapshot["stats"]["original_repos"]
    body = f'''{header('最常用的語言 · Top Languages', '依公開原創專案的程式碼位元組計算 / By code bytes across public original repositories', snapshot['generated_at'], theme, 760)}
    {''.join(arcs)}
    <text x="{cx}" y="{cy + 4}" text-anchor="middle" fill="{theme['text']}" font-size="30" font-weight="800" font-family="{FONT_SANS}">{lang_count}</text>
    <text x="{cx}" y="{cy + 24}" text-anchor="middle" fill="{theme['dim']}" font-size="10.5" font-weight="600" letter-spacing="1.2" font-family="{FONT_SANS}">語言 · LANGS</text>
    {''.join(list_parts)}
    <line x1="32" y1="286" x2="728" y2="286" stroke="{theme['border']}" stroke-width="1"/>
    <text x="32" y="306" fill="{theme['dim']}" font-size="11" font-weight="500" font-family="{FONT_SANS}">{original_count} 個公開原創專案</text>
    <text x="728" y="306" text-anchor="end" fill="{theme['dim']}" font-size="11" font-weight="500" font-family="{FONT_SANS}">{original_count} public original repositories</text>'''
    top_desc = ", ".join(f"{row['label']} {row['percent']:.2f}%" for row in rows)
    return svg_shell(uid, "最常用的語言 · Top Languages", f"Top languages by code bytes: {top_desc}", 760, 320, theme, body)


def render_contributions(snapshot: dict, mode: str) -> str:
    theme = THEMES[mode]
    uid = f"contrib-{mode}"
    contrib = snapshot["contribution"]
    days = contrib["days"]
    snapshot_date = dt.date.fromisoformat(snapshot["generated_at"])
    date_to_count = {dt.date.fromisoformat(day["date"]): day["count"] for day in days}
    first_day = min(date_to_count)
    last_day = max(date_to_count)

    # Build Sunday-aligned week columns.
    first_sunday = first_day - dt.timedelta(days=(first_day.weekday() + 1) % 7)
    last_saturday = last_day + dt.timedelta(days=(5 - (last_day.weekday() + 1) % 7 + 7) % 7)
    week_count = ((last_saturday - first_sunday).days // 7) + 1
    # The GitHub calendar already has 53 columns; use actual weeks where possible.
    weeks: list[list[dict]] = []
    for week_index in range(week_count):
        week_days = []
        for weekday in range(7):
            current = first_sunday + dt.timedelta(days=week_index * 7 + weekday)
            if current in date_to_count:
                week_days.append({"date": current, "count": date_to_count[current]})
        weeks.append(week_days)

    heat = theme["heat"]
    max_day = max(contrib["max_day"], 1)

    def level(count: int) -> int:
        if count <= 0:
            return 0
        if count <= max(2, max_day * 0.1):
            return 1
        if count <= max(4, max_day * 0.25):
            return 2
        if count <= max(8, max_day * 0.5):
            return 3
        return 4

    cell = 8.0
    step = 10.5
    x0, y0 = 48.0, 190.0
    cells = []
    for col, week_days in enumerate(weeks):
        for day in week_days:
            if day["date"] > snapshot_date:
                continue
            row = (day["date"].weekday() + 1) % 7
            x = x0 + col * step
            y = y0 + row * step
            color = heat[level(day["count"])]
            title = f"{day['date'].isoformat()} · {day['count']} contributions / 次貢獻" if day["count"] else f"{day['date'].isoformat()} · 0 contributions / 次貢獻"
            cells.append(
                f'<rect x="{x:.1f}" y="{y:.1f}" width="{cell}" height="{cell}" rx="2" fill="{color}"><title>{esc(title)}</title></rect>'
            )

    # Month labels from the first day of each month, skipping labels that would crowd the previous one.
    month_labels = []
    seen_months = set()
    last_label_x = -999.0
    for col, week_days in enumerate(weeks):
        for day in week_days:
            if day["date"].day == 1:
                key = (day["date"].year, day["date"].month)
                if key in seen_months:
                    continue
                seen_months.add(key)
                x = x0 + col * step
                if x - last_label_x >= 30:
                    month_labels.append(f'<text x="{x:.1f}" y="180" fill="{theme["dim"]}" font-size="10" font-weight="600" font-family="{FONT_SANS}">{day["date"].month}月</text>')
                    last_label_x = x

    tiles = [
        (contrib["total_1y"], "近一年貢獻", "Contributions · 1Y"),
        (contrib["commits_1y"], "近一年提交", "Commits · 1Y"),
        (contrib["longest_streak"], "最長連續", "Longest streak · days"),
    ]
    tile_parts = []
    for idx, (value, zh, en) in enumerate(tiles):
        tx = [32, 268, 504][idx]
        center = tx + 112
        tile_parts.append(
            f'<rect x="{tx}" y="76" width="224" height="82" rx="14" fill="{theme["panel"]}" stroke="{theme["panel_stroke"]}" stroke-width="1"/>'
            f'<text x="{center}" y="110" text-anchor="middle" fill="{theme["text"]}" font-size="29" font-weight="800" font-family="{FONT_SANS}">{esc(value)}</text>'
            f'<text x="{center}" y="132" text-anchor="middle" fill="{theme["muted"]}" font-size="12.5" font-weight="600" font-family="{FONT_SANS}">{esc(zh)}</text>'
            f'<text x="{center}" y="147" text-anchor="middle" fill="{theme["dim"]}" font-size="10.8" font-weight="500" font-family="{FONT_SANS}">{esc(en)}</text>'
        )

    legend_squares = "".join(
        f'<rect x="{632 + i * 13}" y="212" width="9" height="9" rx="2" fill="{heat[i]}"/>' for i in range(5)
    )
    body = f'''{header('貢獻活動 · Contribution Activity', '近 12 個月的公開貢獻 / Public contributions over the last 12 months', snapshot['generated_at'], theme, 760)}
    {''.join(tile_parts)}
    {''.join(month_labels)}
    {''.join(cells)}
    <text x="632" y="202" fill="{theme['dim']}" font-size="11" font-weight="600" font-family="{FONT_SANS}">少 / Less</text>
    {legend_squares}
    <text x="632" y="246" fill="{theme['dim']}" font-size="11" font-weight="600" font-family="{FONT_SANS}">多 / More</text>
    <text x="632" y="270" fill="{theme['muted']}" font-size="11.5" font-weight="600" font-family="{FONT_SANS}">{contrib['active_days']} 活躍日</text>
    <text x="632" y="285" fill="{theme['dim']}" font-size="10.5" font-weight="500" font-family="{FONT_SANS}">{contrib['active_days']} active days</text>
    <line x1="32" y1="296" x2="728" y2="296" stroke="{theme['border']}" stroke-width="1"/>
    <text x="32" y="320" fill="{theme['dim']}" font-size="11.5" font-weight="500" font-family="{FONT_SANS}">最近連續 {contrib['recent_streak']} 天 · {snapshot['stats']['contributed_repos_1y']} 個參與專案</text>
    <text x="728" y="320" text-anchor="end" fill="{theme['dim']}" font-size="11.5" font-weight="500" font-family="{FONT_SANS}">{contrib['recent_streak']}-day recent streak · {snapshot['stats']['contributed_repos_1y']} repos contributed</text>'''
    desc = (
        f"Contribution activity: {contrib['total_1y']} contributions and {contrib['commits_1y']} commits in the last year, "
        f"{contrib['recent_streak']}-day recent streak, {contrib['longest_streak']}-day longest streak, "
        f"with a 12-month contribution heatmap."
    )
    return svg_shell(uid, "貢獻活動 · Contribution Activity", desc, 760, 344, theme, body)


def update_readme_version(snapshot_date: str) -> None:
    if not README.exists():
        return
    compact = snapshot_date.replace("-", "")
    content = README.read_text(encoding="utf-8")
    updated = re.sub(
        r"(assets/chart-(?:stats|languages|contributions)-(?:dark|light)\.svg)\?v=\d{8}",
        rf"\1?v={compact}",
        content,
    )
    if updated != content:
        README.write_text(updated, encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--date", default=dt.date.today().isoformat(), help="Snapshot date (YYYY-MM-DD)")
    args = parser.parse_args()
    snapshot_date = dt.date.fromisoformat(args.date).isoformat()

    snapshot = fetch_snapshot(snapshot_date)
    ASSETS.mkdir(parents=True, exist_ok=True)
    DATA.mkdir(parents=True, exist_ok=True)
    (DATA / "github-stats.json").write_text(json.dumps(snapshot, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    renderers = {
        "stats": render_stats,
        "languages": render_languages,
        "contributions": render_contributions,
    }
    for name, renderer in renderers.items():
        for mode in ("dark", "light"):
            output = ASSETS / f"chart-{name}-{mode}.svg"
            output.write_text(renderer(snapshot, mode), encoding="utf-8")
            print(f"wrote {output.relative_to(ROOT)}")

    update_readme_version(snapshot_date)
    stats = snapshot["stats"]
    contrib = snapshot["contribution"]
    print(
        "snapshot:",
        json.dumps(
            {
                "date": snapshot_date,
                "public_repos": stats["public_repos"],
                "original_repos": stats["original_repos"],
                "stars": stats["stars"],
                "commits_1y": stats["commits_1y"],
                "contributions_1y": stats["contributions_1y"],
                "contributed_repos_1y": stats["contributed_repos_1y"],
                "recent_streak": contrib["recent_streak"],
                "longest_streak": contrib["longest_streak"],
                "top_languages": snapshot["languages"][:7],
            },
            ensure_ascii=False,
        ),
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
