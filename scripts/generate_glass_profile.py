#!/usr/bin/env python3
"""
Liquid Glass Profile SVG Generator for AbhinavGiri45.
Generates animated frosted-glassmorphism SVGs powered by live GitHub GraphQL metrics.
"""

import json
import math
import os
import sys
import urllib.request
from datetime import datetime, timezone
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ASSETS_DIR = ROOT / "assets"
USERNAME = "abhinavgiri45"

GRAPHQL_QUERY = """
query($login: String!) {
  user(login: $login) {
    name
    login
    followers { totalCount }
    following { totalCount }
    repositories(first: 100, ownerAffiliations: OWNER, isFork: false) {
      totalCount
      nodes {
        name
        stargazerCount
        forkCount
        languages(first: 10, orderBy: {field: SIZE, direction: DESC}) {
          edges {
            size
            node { name color }
          }
        }
      }
    }
    contributionsCollection {
      totalCommitContributions
      totalIssueContributions
      totalPullRequestContributions
      totalPullRequestReviewContributions
      restrictedContributionsCount
      contributionCalendar {
        totalContributions
        weeks {
          contributionDays {
            contributionCount
            date
          }
        }
      }
    }
  }
}
"""


def fetch_github_stats(stats_file: Path | None = None) -> dict:
    """Load stats from a local JSON file if provided, else query GitHub GraphQL API."""
    if stats_file and stats_file.exists():
        return json.loads(stats_file.read_text(encoding="utf-8-sig"))

    token = os.environ.get("GH_TOKEN") or os.environ.get("GITHUB_TOKEN")
    if not token:
        raise RuntimeError("No stats file provided and GH_TOKEN/GITHUB_TOKEN not set.")

    payload = json.dumps({"query": GRAPHQL_QUERY, "variables": {"login": USERNAME}}).encode("utf-8")
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=payload,
        headers={
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json",
            "User-Agent": "AbhinavGiri45-Glass-Profile",
        },
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode("utf-8"))


def compute_metrics(raw: dict) -> dict:
    """Compute streaks, language percentages, and contribution series from GraphQL data."""
    user = raw["data"]["user"]
    repos = user["repositories"]["nodes"]
    contrib = user["contributionsCollection"]
    cal = contrib["contributionCalendar"]

    total_stars = sum(r["stargazerCount"] for r in repos)
    total_forks = sum(r["forkCount"] for r in repos)
    total_repos = user["repositories"]["totalCount"]
    followers = user["followers"]["totalCount"]

    total_contributions = cal["totalContributions"]
    public_commits = contrib["totalCommitContributions"]
    private_contribs = contrib["restrictedContributionsCount"]
    total_commits = public_commits + private_contribs
    total_prs = contrib["totalPullRequestContributions"]
    total_issues = contrib["totalIssueContributions"]

    days = []
    for week in cal["weeks"]:
        for d in week["contributionDays"]:
            days.append((d["date"], d["contributionCount"]))
    days.sort(key=lambda x: x[0])

    longest_streak = 0
    running = 0
    active_days = 0
    peak_count = 0
    peak_date = ""

    for dt_str, cnt in days:
        if cnt > 0:
            running += 1
            active_days += 1
            if running > longest_streak:
                longest_streak = running
        else:
            running = 0
        if cnt > peak_count:
            peak_count = cnt
            peak_date = dt_str

    current_streak = 0
    for i in range(len(days) - 1, -1, -1):
        cnt = days[i][1]
        if i == len(days) - 1 and cnt == 0:
            continue
        if cnt > 0:
            current_streak += 1
        else:
            break

    lang_bytes: dict[str, int] = {}
    lang_colors: dict[str, str] = {}
    excluded = {"Batchfile", "PowerShell"}
    for r in repos:
        for edge in r["languages"]["edges"]:
            name = edge["node"]["name"]
            if name in excluded:
                continue
            size = edge["size"]
            color = edge["node"]["color"] or "#38BDF8"
            lang_bytes[name] = lang_bytes.get(name, 0) + size
            lang_colors[name] = color

    total_bytes = max(1, sum(lang_bytes.values()))
    top_langs = sorted(lang_bytes.items(), key=lambda x: x[1], reverse=True)[:6]
    languages = [
        {
            "name": name,
            "pct": round(size * 100.0 / total_bytes, 1),
            "color": lang_colors.get(name, "#38BDF8"),
        }
        for name, size in top_langs
    ]

    score = total_contributions * 0.5 + total_stars * 15 + total_repos * 8 + followers * 10
    if score >= 1000:
        rank = "S+"
        rank_pct = 94
    elif score >= 600:
        rank = "S"
        rank_pct = 88
    elif score >= 300:
        rank = "A+"
        rank_pct = 80
    else:
        rank = "A"
        rank_pct = 70

    return {
        "name": user.get("name") or "Abhinav Giri",
        "login": user.get("login") or USERNAME,
        "total_repos": total_repos,
        "total_stars": total_stars,
        "total_forks": total_forks,
        "followers": followers,
        "total_contributions": total_contributions,
        "total_commits": total_commits,
        "total_prs": total_prs,
        "total_issues": total_issues,
        "current_streak": current_streak,
        "longest_streak": longest_streak,
        "active_days": active_days,
        "peak_count": peak_count,
        "peak_date": peak_date,
        "languages": languages,
        "recent_days": days[-42:],
        "rank": rank,
        "rank_pct": rank_pct,
        "updated_at": datetime.now(timezone.utc).strftime("%b %d, %Y · %H:%M UTC"),
    }


SHARED_DEFS = """
    <linearGradient id="obsidianBg" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#040712"/>
      <stop offset="50%" stop-color="#090F24"/>
      <stop offset="100%" stop-color="#040712"/>
    </linearGradient>

    <linearGradient id="glassSurface" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#FFFFFF" stop-opacity="0.12"/>
      <stop offset="45%" stop-color="#FFFFFF" stop-opacity="0.05"/>
      <stop offset="100%" stop-color="#FFFFFF" stop-opacity="0.02"/>
    </linearGradient>

    <linearGradient id="glassSurfaceInner" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#FFFFFF" stop-opacity="0.14"/>
      <stop offset="100%" stop-color="#FFFFFF" stop-opacity="0.03"/>
    </linearGradient>

    <linearGradient id="glassBorder" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#FFFFFF" stop-opacity="0.48"/>
      <stop offset="35%" stop-color="#38BDF8" stop-opacity="0.28"/>
      <stop offset="70%" stop-color="#A855F7" stop-opacity="0.25"/>
      <stop offset="100%" stop-color="#FFFFFF" stop-opacity="0.10"/>
    </linearGradient>

    <linearGradient id="glassBorderSubtle" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#FFFFFF" stop-opacity="0.30"/>
      <stop offset="100%" stop-color="#FFFFFF" stop-opacity="0.06"/>
    </linearGradient>

    <linearGradient id="auroraText" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#E0F2FE"/>
      <stop offset="32%" stop-color="#38BDF8"/>
      <stop offset="68%" stop-color="#C084FC"/>
      <stop offset="100%" stop-color="#F472B6"/>
    </linearGradient>

    <linearGradient id="cyanViolet" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#38BDF8"/>
      <stop offset="50%" stop-color="#818CF8"/>
      <stop offset="100%" stop-color="#C084FC"/>
    </linearGradient>

    <linearGradient id="shimmerBeam" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#FFFFFF" stop-opacity="0"/>
      <stop offset="50%" stop-color="#FFFFFF" stop-opacity="0.11"/>
      <stop offset="100%" stop-color="#FFFFFF" stop-opacity="0"/>
    </linearGradient>

    <radialGradient id="orbCyan" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="#38BDF8" stop-opacity="0.58"/>
      <stop offset="60%" stop-color="#0284C7" stop-opacity="0.20"/>
      <stop offset="100%" stop-color="#0284C7" stop-opacity="0"/>
    </radialGradient>

    <radialGradient id="orbViolet" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="#A855F7" stop-opacity="0.58"/>
      <stop offset="60%" stop-color="#6D28D9" stop-opacity="0.20"/>
      <stop offset="100%" stop-color="#6D28D9" stop-opacity="0"/>
    </radialGradient>

    <radialGradient id="orbEmerald" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="#34D399" stop-opacity="0.48"/>
      <stop offset="60%" stop-color="#059669" stop-opacity="0.16"/>
      <stop offset="100%" stop-color="#059669" stop-opacity="0"/>
    </radialGradient>

    <radialGradient id="orbPink" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="#F472B6" stop-opacity="0.50"/>
      <stop offset="60%" stop-color="#DB2777" stop-opacity="0.16"/>
      <stop offset="100%" stop-color="#DB2777" stop-opacity="0"/>
    </radialGradient>

    <filter id="softGlow" x="-40%" y="-40%" width="180%" height="180%">
      <feGaussianBlur stdDeviation="7" result="blur"/>
      <feMerge>
        <feMergeNode in="blur"/>
        <feMergeNode in="SourceGraphic"/>
      </feMerge>
    </filter>
"""

SHARED_STYLES = """
    .font-sans { font-family: 'Inter', 'Segoe UI', -apple-system, BlinkMacSystemFont, sans-serif; }
    .font-mono { font-family: 'JetBrains Mono', 'Fira Code', 'Cascadia Code', monospace; }

    @keyframes floatSlow {
      0%, 100% { transform: translate(0px, 0px) scale(1); }
      33% { transform: translate(24px, -18px) scale(1.06); }
      66% { transform: translate(-20px, 16px) scale(0.95); }
    }
    @keyframes floatReverse {
      0%, 100% { transform: translate(0px, 0px) scale(1); }
      50% { transform: translate(-28px, 20px) scale(1.08); }
    }
    @keyframes bob {
      0%, 100% { transform: translateY(0px); }
      50% { transform: translateY(-6px); }
    }
    @keyframes bobAlt {
      0%, 100% { transform: translateY(-4px); }
      50% { transform: translateY(5px); }
    }
    @keyframes eqBar1 {
      0%, 100% { transform: scaleY(0.45); }
      50% { transform: scaleY(1.15); }
    }
    @keyframes eqBar2 {
      0%, 100% { transform: scaleY(1.1); }
      50% { transform: scaleY(0.4); }
    }
    @keyframes shimmerSweep {
      0% { transform: translateX(-480px) skewX(-20deg); }
      45%, 100% { transform: translateX(1550px) skewX(-20deg); }
    }
    @keyframes borderComet {
      0% { stroke-dashoffset: 3200; }
      100% { stroke-dashoffset: 0; }
    }
    @keyframes pulseGlow {
      0%, 100% { opacity: 0.35; transform: scale(0.95); }
      50% { opacity: 1; transform: scale(1.1); }
    }
    @keyframes twinkle {
      0%, 100% { opacity: 0.2; }
      50% { opacity: 0.95; }
    }
    @keyframes spinSlow {
      from { transform: rotate(0deg); }
      to { transform: rotate(360deg); }
    }
    @keyframes spinReverse {
      from { transform: rotate(360deg); }
      to { transform: rotate(0deg); }
    }
    @keyframes drawLine {
      0% { stroke-dashoffset: 1800; }
      100% { stroke-dashoffset: 0; }
    }
    @keyframes flowDash {
      0% { stroke-dashoffset: 240; }
      100% { stroke-dashoffset: 0; }
    }
    @keyframes barGrow {
      0% { transform: scaleX(0); }
      100% { transform: scaleX(1); }
    }
    @keyframes shardDrift {
      0%, 100% { transform: translate(0px, 0px) rotate(0deg); }
      50% { transform: translate(14px, -18px) rotate(12deg); }
    }
    @keyframes roleFade1 {
      0%, 28% { opacity: 1; transform: translateY(0px); }
      33%, 95% { opacity: 0; transform: translateY(-8px); }
      100% { opacity: 1; transform: translateY(0px); }
    }
    @keyframes roleFade2 {
      0%, 30% { opacity: 0; transform: translateY(8px); }
      35%, 61% { opacity: 1; transform: translateY(0px); }
      66%, 100% { opacity: 0; transform: translateY(-8px); }
    }
    @keyframes roleFade3 {
      0%, 63% { opacity: 0; transform: translateY(8px); }
      68%, 94% { opacity: 1; transform: translateY(0px); }
      100% { opacity: 0; transform: translateY(-8px); }
    }
    .orb-1 { animation: floatSlow 12s ease-in-out infinite; }
    .orb-2 { animation: floatReverse 15s ease-in-out infinite; }
    .orb-3 { animation: floatSlow 18s ease-in-out infinite 2s; }
    .shimmer { animation: shimmerSweep 5.8s ease-in-out infinite; }
    .comet { stroke-dasharray: 160 3040; animation: borderComet 7s linear infinite; }
    .pulse { animation: pulseGlow 2.4s ease-in-out infinite; transform-box: fill-box; transform-origin: center; }
    .twinkle-1 { animation: twinkle 2.8s ease-in-out infinite; }
    .twinkle-2 { animation: twinkle 3.6s ease-in-out infinite 1.1s; }
    .twinkle-3 { animation: twinkle 4.2s ease-in-out infinite 2.0s; }
    .bob-1 { animation: bob 4.0s ease-in-out infinite; }
    .bob-2 { animation: bobAlt 4.5s ease-in-out infinite; }
    .bob-3 { animation: bob 4.8s ease-in-out infinite 0.7s; }
    .bob-4 { animation: bobAlt 5.2s ease-in-out infinite 1.2s; }
    .shard { animation: shardDrift 8s ease-in-out infinite; transform-box: fill-box; transform-origin: center; }
    .spin-cw { animation: spinSlow 22s linear infinite; transform-box: fill-box; transform-origin: center; }
    .spin-ccw { animation: spinReverse 16s linear infinite; transform-box: fill-box; transform-origin: center; }
    .role-1 { animation: roleFade1 9s ease-in-out infinite; }
    .role-2 { animation: roleFade2 9s ease-in-out infinite; }
    .role-3 { animation: roleFade3 9s ease-in-out infinite; }
    .eq-1 { animation: eqBar1 1.4s ease-in-out infinite; transform-box: fill-box; transform-origin: bottom; }
    .eq-2 { animation: eqBar2 1.7s ease-in-out infinite; transform-box: fill-box; transform-origin: bottom; }
    .eq-3 { animation: eqBar1 1.3s ease-in-out infinite 0.4s; transform-box: fill-box; transform-origin: bottom; }
    .eq-4 { animation: eqBar2 1.6s ease-in-out infinite 0.2s; transform-box: fill-box; transform-origin: bottom; }
    .eq-5 { animation: eqBar1 1.5s ease-in-out infinite 0.7s; transform-box: fill-box; transform-origin: bottom; }
"""


def build_hero_svg(m: dict) -> str:
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="400" viewBox="0 0 1200 400" fill="none">
  <defs>
    {SHARED_DEFS}
    <clipPath id="heroClip"><rect x="20" y="20" width="1160" height="360" rx="28"/></clipPath>
    <clipPath id="outerClip"><rect x="0" y="0" width="1200" height="400" rx="32"/></clipPath>
  </defs>
  <style>{SHARED_STYLES}</style>

  <g clip-path="url(#outerClip)">
    <rect width="1200" height="400" rx="32" fill="url(#obsidianBg)"/>

    <!-- Ambient Aurora Orbs -->
    <circle class="orb-1" cx="190" cy="110" r="230" fill="url(#orbCyan)"/>
    <circle class="orb-2" cx="980" cy="270" r="260" fill="url(#orbViolet)"/>
    <circle class="orb-3" cx="620" cy="350" r="200" fill="url(#orbPink)"/>
    <circle class="orb-1" cx="1050" cy="70" r="160" fill="url(#orbEmerald)"/>

    <!-- Floating Glass Prisms -->
    <rect class="shard" x="780" y="45" width="44" height="44" rx="10" fill="url(#glassSurfaceInner)" stroke="url(#glassBorderSubtle)" stroke-width="1" transform="rotate(18 802 67)"/>
    <rect class="shard" x="835" y="295" width="32" height="32" rx="8" fill="url(#glassSurfaceInner)" stroke="url(#glassBorderSubtle)" stroke-width="1" transform="rotate(-22 851 311)"/>

    <!-- Subtle perspective grid -->
    <g opacity="0.06" stroke="#E2E8F0" stroke-width="1">
      <line x1="0" y1="80" x2="1200" y2="80"/>
      <line x1="0" y1="160" x2="1200" y2="160"/>
      <line x1="0" y1="240" x2="1200" y2="240"/>
      <line x1="0" y1="320" x2="1200" y2="320"/>
      <line x1="200" y1="0" x2="200" y2="400"/>
      <line x1="400" y1="0" x2="400" y2="400"/>
      <line x1="600" y1="0" x2="600" y2="400"/>
      <line x1="800" y1="0" x2="800" y2="400"/>
      <line x1="1000" y1="0" x2="1000" y2="400"/>
    </g>

    <!-- Main Frosted Glass Container -->
    <g clip-path="url(#heroClip)">
      <rect x="20" y="20" width="1160" height="360" rx="28" fill="url(#glassSurface)"/>
      <path d="M48 21 H1152" stroke="#FFFFFF" stroke-opacity="0.45" stroke-width="1.5"/>
      <rect class="shimmer" x="0" y="0" width="240" height="430" fill="url(#shimmerBeam)"/>
    </g>
    <rect x="20" y="20" width="1160" height="360" rx="28" stroke="url(#glassBorder)" stroke-width="1.5"/>
    <!-- Animated Border Comet -->
    <rect class="comet" x="20" y="20" width="1160" height="360" rx="28" stroke="#38BDF8" stroke-width="2.2" filter="url(#softGlow)"/>

    <!-- Live Status Glass Pill -->
    <g transform="translate(64, 58)">
      <rect width="330" height="34" rx="17" fill="url(#glassSurfaceInner)" stroke="url(#glassBorderSubtle)" stroke-width="1"/>
      <circle class="pulse" cx="20" cy="17" r="5.5" fill="#34D399" filter="url(#softGlow)"/>
      <circle cx="20" cy="17" r="3" fill="#A7F3D0"/>
      <text x="36" y="21.5" fill="#E2E8F0" font-size="11.5" font-weight="600" letter-spacing="1.4" class="font-mono">BUILDING SYSTEMS · AI · PRODUCTS</text>
    </g>

    <!-- Main Hero Name -->
    <text x="64" y="168" fill="url(#auroraText)" font-size="68" font-weight="800" letter-spacing="-1.5" class="font-sans">Abhinav Giri</text>

    <!-- Animated Cycling Role Subtitle -->
    <g transform="translate(64, 186)">
      <text x="0" y="24" fill="#38BDF8" font-size="20" font-weight="700" class="font-mono">❯</text>
      <text x="26" y="24" fill="#CBD5E1" font-size="21" font-weight="500" class="font-sans role-1">Full-Stack Engineer &amp; Product Architect</text>
      <text x="26" y="24" fill="#CBD5E1" font-size="21" font-weight="500" class="font-sans role-2">Creator of Giri OS, Giri Orbit &amp; PustakVerse</text>
      <text x="26" y="24" fill="#CBD5E1" font-size="21" font-weight="500" class="font-sans role-3">GitHub Developer Program · Open-Source Builder</text>
    </g>

    <!-- Floating Glass Metric Pills -->
    <g transform="translate(64, 264)">
      <g class="bob-1">
        <rect x="0" y="0" width="178" height="70" rx="16" fill="url(#glassSurfaceInner)" stroke="url(#glassBorderSubtle)" stroke-width="1.1"/>
        <rect x="18" y="0" width="60" height="2.5" rx="1.25" fill="#38BDF8"/>
        <text x="18" y="27" fill="#94A3B8" font-size="11" font-weight="600" letter-spacing="1" class="font-mono">CONTRIBUTIONS</text>
        <text x="18" y="54" fill="#38BDF8" font-size="23" font-weight="800" class="font-sans">{m['total_contributions']:,}+</text>
      </g>
      <g class="bob-2" transform="translate(194, 0)">
        <rect x="0" y="0" width="166" height="70" rx="16" fill="url(#glassSurfaceInner)" stroke="url(#glassBorderSubtle)" stroke-width="1.1"/>
        <rect x="18" y="0" width="60" height="2.5" rx="1.25" fill="#C084FC"/>
        <text x="18" y="27" fill="#94A3B8" font-size="11" font-weight="600" letter-spacing="1" class="font-mono">REPOSITORIES</text>
        <text x="18" y="54" fill="#C084FC" font-size="23" font-weight="800" class="font-sans">{m['total_repos']} Public</text>
      </g>
      <g class="bob-3" transform="translate(376, 0)">
        <rect x="0" y="0" width="174" height="70" rx="16" fill="url(#glassSurfaceInner)" stroke="url(#glassBorderSubtle)" stroke-width="1.1"/>
        <rect x="18" y="0" width="60" height="2.5" rx="1.25" fill="#34D399"/>
        <text x="18" y="27" fill="#94A3B8" font-size="11" font-weight="600" letter-spacing="1" class="font-mono">PEAK VELOCITY</text>
        <text x="18" y="54" fill="#34D399" font-size="23" font-weight="800" class="font-sans">{m['peak_count']} / day</text>
      </g>
      <g class="bob-4" transform="translate(566, 0)">
        <rect x="0" y="0" width="166" height="70" rx="16" fill="url(#glassSurfaceInner)" stroke="url(#glassBorderSubtle)" stroke-width="1.1"/>
        <rect x="18" y="0" width="60" height="2.5" rx="1.25" fill="#F472B6"/>
        <text x="18" y="27" fill="#94A3B8" font-size="11" font-weight="600" letter-spacing="1" class="font-mono">DEV RANK</text>
        <text x="18" y="54" fill="#F472B6" font-size="23" font-weight="800" class="font-sans">Tier {m['rank']}</text>
      </g>
    </g>

    <!-- Right Orbital Glass Prism Emblem -->
    <g transform="translate(995, 200)">
      <circle cx="0" cy="0" r="116" fill="url(#glassSurfaceInner)" stroke="url(#glassBorderSubtle)" stroke-width="1"/>
      <g class="spin-cw">
        <circle cx="0" cy="0" r="95" stroke="url(#cyanViolet)" stroke-width="1.8" stroke-dasharray="16 10" opacity="0.85"/>
        <circle cx="95" cy="0" r="5.5" fill="#38BDF8" filter="url(#softGlow)"/>
        <circle cx="-95" cy="0" r="4.5" fill="#F472B6" filter="url(#softGlow)"/>
      </g>
      <g class="spin-ccw">
        <circle cx="0" cy="0" r="68" stroke="#FFFFFF" stroke-opacity="0.32" stroke-width="1.2" stroke-dasharray="6 8"/>
        <circle cx="0" cy="-68" r="4.5" fill="#34D399" filter="url(#softGlow)"/>
      </g>
      <rect x="-38" y="-38" width="76" height="76" rx="22" fill="url(#glassSurface)" stroke="url(#glassBorder)" stroke-width="1.5"/>
      <text x="0" y="11" text-anchor="middle" fill="url(#auroraText)" font-size="32" font-weight="800" class="font-sans">AG</text>
    </g>

    <!-- Twinkling Stars -->
    <circle class="twinkle-1" cx="850" cy="64" r="2.5" fill="#38BDF8"/>
    <circle class="twinkle-2" cx="1136" cy="135" r="2.2" fill="#F472B6"/>
    <circle class="twinkle-3" cx="885" cy="342" r="2.5" fill="#34D399"/>
    <circle class="twinkle-1" cx="760" cy="180" r="2" fill="#C084FC"/>
  </g>
</svg>"""


def build_pill_svg(label: str, dot_color: str, width: int = 186) -> str:
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="46" viewBox="0 0 {width} 46" fill="none">
  <defs>
    {SHARED_DEFS}
    <clipPath id="pillClip"><rect x="2" y="2" width="{width - 4}" height="42" rx="21"/></clipPath>
  </defs>
  <style>{SHARED_STYLES}</style>
  <rect width="{width}" height="46" rx="23" fill="url(#obsidianBg)"/>
  <g clip-path="url(#pillClip)">
    <rect x="2" y="2" width="{width - 4}" height="42" rx="21" fill="url(#glassSurface)"/>
    <rect class="shimmer" x="0" y="0" width="80" height="50" fill="url(#shimmerBeam)"/>
  </g>
  <rect x="2" y="2" width="{width - 4}" height="42" rx="21" stroke="url(#glassBorder)" stroke-width="1.3"/>
  <circle class="pulse" cx="24" cy="23" r="5" fill="{dot_color}" filter="url(#softGlow)"/>
  <circle cx="24" cy="23" r="2.5" fill="#FFFFFF" opacity="0.9"/>
  <text x="{(width + 18) / 2:.1f}" y="27.5" text-anchor="middle" fill="#F1F5F9" font-size="13.5" font-weight="700" letter-spacing="0.4" class="font-sans">{escape(label)}</text>
</svg>"""


def build_about_svg() -> str:
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="170" viewBox="0 0 1200 170" fill="none">
  <defs>
    {SHARED_DEFS}
    <clipPath id="aboutClip"><rect x="12" y="10" width="1176" height="150" rx="24"/></clipPath>
  </defs>
  <style>{SHARED_STYLES}</style>
  <rect width="1200" height="170" rx="26" fill="url(#obsidianBg)"/>
  <circle class="orb-1" cx="240" cy="85" r="150" fill="url(#orbViolet)"/>
  <circle class="orb-2" cx="980" cy="85" r="150" fill="url(#orbCyan)"/>

  <g clip-path="url(#aboutClip)">
    <rect x="12" y="10" width="1176" height="150" rx="24" fill="url(#glassSurface)"/>
    <rect class="shimmer" x="0" y="0" width="220" height="180" fill="url(#shimmerBeam)"/>
  </g>
  <rect x="12" y="10" width="1176" height="150" rx="24" stroke="url(#glassBorder)" stroke-width="1.4"/>
  <rect class="comet" x="12" y="10" width="1176" height="150" rx="24" stroke="#C084FC" stroke-width="2" filter="url(#softGlow)"/>

  <text x="48" y="48" fill="#38BDF8" font-size="12" font-weight="700" letter-spacing="2" class="font-mono">ABOUT // PHILOSOPHY</text>
  <text x="48" y="86" fill="#F8FAFC" font-size="22.5" font-weight="700" class="font-sans">I build independent systems, cloud-free workspaces &amp; human-centric AI.</text>
  <text x="48" y="118" fill="#94A3B8" font-size="15.5" font-weight="400" class="font-sans">From custom Linux-based OS architecture and native Win32 C++ suites to modern web &amp; Android experiences.</text>

  <!-- Animated Equalizer Bars -->
  <g transform="translate(1068, 52)">
    <rect class="eq-1" x="0" y="10" width="9" height="44" rx="4.5" fill="#38BDF8" opacity="0.9"/>
    <rect class="eq-2" x="15" y="10" width="9" height="44" rx="4.5" fill="#818CF8" opacity="0.95"/>
    <rect class="eq-3" x="30" y="10" width="9" height="44" rx="4.5" fill="#C084FC" opacity="0.9"/>
    <rect class="eq-4" x="45" y="10" width="9" height="44" rx="4.5" fill="#34D399" opacity="0.95"/>
    <rect class="eq-5" x="60" y="10" width="9" height="44" rx="4.5" fill="#F472B6" opacity="0.9"/>
  </g>
</svg>"""


def build_project_card_svg(
    title: str,
    tag: str,
    desc1: str,
    desc2: str,
    chips: list[str],
    accent: str,
    orb_id: str,
    width: int = 585,
    height: int = 216,
) -> str:
    chip_svg = []
    cx = 36
    chip_y = height - 54
    for idx, ch in enumerate(chips):
        w = len(ch) * 8.2 + 26
        chip_svg.append(
            f'<g class="bob-{(idx % 2) + 1}">'
            f'<rect x="{cx}" y="{chip_y}" width="{w:.0f}" height="28" rx="14" fill="url(#glassSurfaceInner)" stroke="url(#glassBorderSubtle)" stroke-width="1"/>'
            f'<text x="{cx + w/2:.1f}" y="{chip_y + 18.5}" text-anchor="middle" fill="#E2E8F0" font-size="11.5" font-weight="600" class="font-mono">{escape(ch)}</text>'
            f'</g>'
        )
        cx += w + 10

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" fill="none">
  <defs>
    {SHARED_DEFS}
    <clipPath id="cardClip"><rect x="6" y="6" width="{width - 12}" height="{height - 12}" rx="22"/></clipPath>
  </defs>
  <style>{SHARED_STYLES}</style>
  <rect width="{width}" height="{height}" rx="24" fill="url(#obsidianBg)"/>
  <circle class="orb-1" cx="{width - 90}" cy="48" r="135" fill="url(#{orb_id})"/>
  <circle class="orb-2" cx="80" cy="{height - 20}" r="115" fill="url(#{orb_id})"/>

  <g clip-path="url(#cardClip)">
    <rect x="6" y="6" width="{width - 12}" height="{height - 12}" rx="22" fill="url(#glassSurface)"/>
    <path d="M28 7 H{width - 28}" stroke="#FFFFFF" stroke-opacity="0.38" stroke-width="1.2"/>
    <rect class="shimmer" x="0" y="0" width="180" height="{height + 40}" fill="url(#shimmerBeam)"/>
  </g>
  <rect x="6" y="6" width="{width - 12}" height="{height - 12}" rx="22" stroke="url(#glassBorder)" stroke-width="1.4"/>
  <rect class="comet" x="6" y="6" width="{width - 12}" height="{height - 12}" rx="22" stroke="{accent}" stroke-width="1.8" filter="url(#softGlow)"/>

  <!-- Status Pill -->
  <circle class="pulse" cx="42" cy="38" r="4.5" fill="{accent}" filter="url(#softGlow)"/>
  <text x="56" y="42" fill="{accent}" font-size="11.5" font-weight="700" letter-spacing="1.5" class="font-mono">{escape(tag)}</text>

  <!-- Arrow Indicator -->
  <g transform="translate({width - 56}, 26)" opacity="0.9">
    <rect width="30" height="30" rx="10" fill="url(#glassSurfaceInner)" stroke="url(#glassBorderSubtle)" stroke-width="1"/>
    <text x="15" y="20" text-anchor="middle" fill="#F8FAFC" font-size="14" font-weight="700" class="font-sans">↗</text>
  </g>

  <text x="36" y="84" fill="#FFFFFF" font-size="27" font-weight="800" class="font-sans">{escape(title)}</text>
  <text x="36" y="114" fill="#CBD5E1" font-size="14.5" font-weight="400" class="font-sans">{escape(desc1)}</text>
  <text x="36" y="137" fill="#94A3B8" font-size="13.5" font-weight="400" class="font-sans">{escape(desc2)}</text>

  {''.join(chip_svg)}
</svg>"""


def build_tech_stack_svg() -> str:
    items = [
        ("Python", "#38BDF8", "Systems &amp; AI"),
        ("TypeScript", "#60A5FA", "Web &amp; Apps"),
        ("JavaScript", "#FBBF24", "Full-Stack"),
        ("C++", "#F472B6", "Native Win32"),
        ("Kotlin", "#A855F7", "Android APK"),
        ("HTML / CSS", "#FB7185", "Glass UI"),
        ("Shell / Linux", "#34D399", "OS &amp; Infra"),
        ("QML / CMake", "#2DD4BF", "Cross-Plat"),
    ]
    tiles = []
    for idx, (name, color, sub) in enumerate(items):
        col = idx % 4
        row = idx // 4
        x = 36 + col * 284
        y = 74 + row * 84
        bob_cls = f"bob-{(idx % 4) + 1}"
        tiles.append(
            f'<g transform="translate({x}, {y})"><g class="{bob_cls}">'
            f'<rect width="268" height="68" rx="16" fill="url(#glassSurfaceInner)" stroke="url(#glassBorderSubtle)" stroke-width="1.1"/>'
            f'<circle class="spin-cw" cx="28" cy="34" r="13" stroke="{color}" stroke-opacity="0.5" stroke-width="1.2" stroke-dasharray="4 4"/>'
            f'<circle class="pulse" cx="28" cy="34" r="7.5" fill="{color}" opacity="0.9" filter="url(#softGlow)"/>'
            f'<circle cx="28" cy="34" r="3.5" fill="#FFFFFF" opacity="0.9"/>'
            f'<text x="52" y="31" fill="#F8FAFC" font-size="16" font-weight="700" class="font-sans">{name}</text>'
            f'<text x="52" y="50" fill="#94A3B8" font-size="11.5" font-weight="500" class="font-mono">{sub}</text>'
            f'</g></g>'
        )

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="264" viewBox="0 0 1200 264" fill="none">
  <defs>
    {SHARED_DEFS}
    <clipPath id="techClip"><rect x="12" y="10" width="1176" height="244" rx="24"/></clipPath>
  </defs>
  <style>{SHARED_STYLES}</style>
  <rect width="1200" height="264" rx="26" fill="url(#obsidianBg)"/>
  <circle class="orb-1" cx="180" cy="130" r="180" fill="url(#orbCyan)"/>
  <circle class="orb-2" cx="1020" cy="120" r="190" fill="url(#orbEmerald)"/>

  <g clip-path="url(#techClip)">
    <rect x="12" y="10" width="1176" height="244" rx="24" fill="url(#glassSurface)"/>
    <rect class="shimmer" x="0" y="0" width="220" height="280" fill="url(#shimmerBeam)"/>
  </g>
  <rect x="12" y="10" width="1176" height="244" rx="24" stroke="url(#glassBorder)" stroke-width="1.4"/>

  <text x="36" y="48" fill="#C084FC" font-size="12" font-weight="700" letter-spacing="2" class="font-mono">GLASS DOCK // CORE STACK &amp; TOOLING</text>
  {''.join(tiles)}
</svg>"""


def build_github_stats_svg(m: dict) -> str:
    radius = 52
    circ = 2 * math.pi * radius
    offset = circ * (1 - m["rank_pct"] / 100.0)

    lang_rows = []
    for idx, lang in enumerate(m["languages"][:6]):
        y = 78 + idx * 38
        bar_w = max(24.0, (lang["pct"] / 100.0) * 502.0)
        delay = idx * 0.14
        lang_rows.append(
            f'<text x="640" y="{y + 13}" fill="#E2E8F0" font-size="13.5" font-weight="600" class="font-sans">{escape(lang["name"])}</text>'
            f'<text x="1142" y="{y + 13}" text-anchor="end" fill="#94A3B8" font-size="12.5" font-weight="600" class="font-mono">{lang["pct"]}%</text>'
            f'<rect x="640" y="{y + 20}" width="502" height="9" rx="4.5" fill="#FFFFFF" fill-opacity="0.08"/>'
            f'<g style="transform-origin: 640px {y + 24.5}px; animation: barGrow 1.2s ease-out {delay:.2f}s both;">'
            f'<rect x="640" y="{y + 20}" width="{bar_w:.1f}" height="9" rx="4.5" fill="{lang["color"]}" opacity="0.95"/>'
            f'<circle class="pulse" cx="{640 + bar_w:.1f}" cy="{y + 24.5}" r="4.5" fill="{lang["color"]}" filter="url(#softGlow)"/>'
            f'</g>'
        )

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="334" viewBox="0 0 1200 334" fill="none">
  <defs>
    {SHARED_DEFS}
    <clipPath id="statsLeft"><rect x="12" y="10" width="578" height="314" rx="24"/></clipPath>
    <clipPath id="statsRight"><rect x="610" y="10" width="578" height="314" rx="24"/></clipPath>
  </defs>
  <style>
    {SHARED_STYLES}
    @keyframes ringFill {{
      0% {{ stroke-dashoffset: {circ:.1f}; }}
      100% {{ stroke-dashoffset: {offset:.1f}; }}
    }}
    .rank-ring {{ animation: ringFill 1.8s ease-out forwards; }}
  </style>
  <rect width="1200" height="334" rx="26" fill="url(#obsidianBg)"/>
  <circle class="orb-1" cx="220" cy="170" r="190" fill="url(#orbCyan)"/>
  <circle class="orb-2" cx="950" cy="140" r="200" fill="url(#orbViolet)"/>

  <!-- Left Glass Panel: Telemetry -->
  <g clip-path="url(#statsLeft)">
    <rect x="12" y="10" width="578" height="314" rx="24" fill="url(#glassSurface)"/>
    <rect class="shimmer" x="0" y="0" width="200" height="340" fill="url(#shimmerBeam)"/>
  </g>
  <rect x="12" y="10" width="578" height="314" rx="24" stroke="url(#glassBorder)" stroke-width="1.4"/>

  <text x="42" y="46" fill="#38BDF8" font-size="12" font-weight="700" letter-spacing="2" class="font-mono">LIVE TELEMETRY // @{escape(m['login'].upper())}</text>

  <g transform="translate(42, 74)">
    <rect width="318" height="46" rx="12" fill="url(#glassSurfaceInner)" stroke="url(#glassBorderSubtle)" stroke-width="1"/>
    <text x="16" y="28" fill="#CBD5E1" font-size="13.5" font-weight="500" class="font-sans">Total Contributions (12m)</text>
    <text x="302" y="28" text-anchor="end" fill="#38BDF8" font-size="16" font-weight="700" class="font-mono">{m['total_contributions']:,}</text>

    <rect y="56" width="318" height="46" rx="12" fill="url(#glassSurfaceInner)" stroke="url(#glassBorderSubtle)" stroke-width="1"/>
    <text x="16" y="84" fill="#CBD5E1" font-size="13.5" font-weight="500" class="font-sans">Total Commits</text>
    <text x="302" y="84" text-anchor="end" fill="#C084FC" font-size="16" font-weight="700" class="font-mono">{m['total_commits']:,}</text>

    <rect y="112" width="318" height="46" rx="12" fill="url(#glassSurfaceInner)" stroke="url(#glassBorderSubtle)" stroke-width="1"/>
    <text x="16" y="140" fill="#CBD5E1" font-size="13.5" font-weight="500" class="font-sans">Public Repositories</text>
    <text x="302" y="140" text-anchor="end" fill="#34D399" font-size="16" font-weight="700" class="font-mono">{m['total_repos']}</text>

    <rect y="168" width="318" height="46" rx="12" fill="url(#glassSurfaceInner)" stroke="url(#glassBorderSubtle)" stroke-width="1"/>
    <text x="16" y="196" fill="#CBD5E1" font-size="13.5" font-weight="500" class="font-sans">Stars Earned · Followers</text>
    <text x="302" y="196" text-anchor="end" fill="#F472B6" font-size="16" font-weight="700" class="font-mono">{m['total_stars']} ★ · {m['followers']}</text>
  </g>

  <!-- Animated Rank Ring -->
  <g transform="translate(476, 178)">
    <circle cx="0" cy="0" r="80" fill="url(#glassSurfaceInner)" stroke="url(#glassBorderSubtle)" stroke-width="1"/>
    <circle class="spin-cw" cx="0" cy="0" r="68" stroke="#38BDF8" stroke-opacity="0.35" stroke-width="1.2" stroke-dasharray="6 8"/>
    <circle cx="0" cy="0" r="{radius}" stroke="#FFFFFF" stroke-opacity="0.1" stroke-width="10"/>
    <circle class="rank-ring" cx="0" cy="0" r="{radius}" stroke="url(#cyanViolet)" stroke-width="10" stroke-linecap="round"
            stroke-dasharray="{circ:.1f}" stroke-dashoffset="{offset:.1f}" transform="rotate(-90)"/>
    <text x="0" y="7" text-anchor="middle" fill="#FFFFFF" font-size="28" font-weight="800" class="font-sans">{escape(m['rank'])}</text>
    <text x="0" y="27" text-anchor="middle" fill="#94A3B8" font-size="10.5" font-weight="600" letter-spacing="1.2" class="font-mono">RANK</text>
  </g>

  <!-- Right Glass Panel: Top Languages -->
  <g clip-path="url(#statsRight)">
    <rect x="610" y="10" width="578" height="314" rx="24" fill="url(#glassSurface)"/>
    <rect class="shimmer" x="450" y="0" width="200" height="340" fill="url(#shimmerBeam)"/>
  </g>
  <rect x="610" y="10" width="578" height="314" rx="24" stroke="url(#glassBorder)" stroke-width="1.4"/>

  <text x="640" y="46" fill="#C084FC" font-size="12" font-weight="700" letter-spacing="2" class="font-mono">LANGUAGE MATRIX // BY CODEBASE</text>
  {''.join(lang_rows)}
</svg>"""


def build_activity_svg(m: dict) -> str:
    recent = m["recent_days"]
    scaled = [math.sqrt(c) for _, c in recent]
    max_s = max(scaled) if max(scaled) > 0 else 1.0

    gx0, gy0 = 56, 286
    gw, gh = 1088, 114
    pts = []
    for i, s in enumerate(scaled):
        x = gx0 + (i / max(1, len(scaled) - 1)) * gw
        y = gy0 - (s / max_s) * gh
        pts.append((x, y))

    line_d = "M " + " L ".join(f"{x:.1f},{y:.1f}" for x, y in pts)
    area_d = f"{line_d} L {pts[-1][0]:.1f},{gy0} L {pts[0][0]:.1f},{gy0} Z"

    dots = []
    for i, ((x, y), (dt, cnt)) in enumerate(zip(pts, recent)):
        if cnt > 0 and (i % 2 == 0 or cnt >= 15):
            r = 4.8 if cnt >= 20 else 3.4
            cls = f"twinkle-{(i % 3) + 1}"
            dots.append(f'<circle class="{cls}" cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="#38BDF8" filter="url(#softGlow)"/>')

    cards = [
        ("CURRENT STREAK", f"{m['current_streak']} Days", "#38BDF8", "Active rhythm"),
        ("LONGEST STREAK", f"{m['longest_streak']} Days", "#C084FC", "Consecutive days"),
        ("ACTIVE DAYS", f"{m['active_days']} Days", "#34D399", "Past 12 months"),
        ("PEAK OUTPUT", f"{m['peak_count']} Contribs", "#F472B6", m["peak_date"] or "Single day"),
    ]
    card_svgs = []
    for idx, (label, val, col, sub) in enumerate(cards):
        cx = 36 + idx * 284
        card_svgs.append(
            f'<g transform="translate({cx}, 56)" class="bob-{(idx % 2) + 1}">'
            f'<rect width="268" height="86" rx="16" fill="url(#glassSurfaceInner)" stroke="url(#glassBorderSubtle)" stroke-width="1.1"/>'
            f'<rect x="18" y="0" width="54" height="2.5" rx="1.25" fill="{col}"/>'
            f'<text x="18" y="25" fill="#94A3B8" font-size="11" font-weight="600" letter-spacing="1.2" class="font-mono">{label}</text>'
            f'<text x="18" y="54" fill="{col}" font-size="24" font-weight="800" class="font-sans">{escape(val)}</text>'
            f'<text x="18" y="74" fill="#64748B" font-size="11.5" font-weight="500" class="font-sans">{escape(sub)}</text>'
            f'</g>'
        )

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="334" viewBox="0 0 1200 334" fill="none">
  <defs>
    {SHARED_DEFS}
    <linearGradient id="waveArea" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="#38BDF8" stop-opacity="0.40"/>
      <stop offset="60%" stop-color="#8B5CF6" stop-opacity="0.15"/>
      <stop offset="100%" stop-color="#8B5CF6" stop-opacity="0.0"/>
    </linearGradient>
    <clipPath id="actClip"><rect x="12" y="10" width="1176" height="314" rx="24"/></clipPath>
  </defs>
  <style>
    {SHARED_STYLES}
    .wave-line {{
      stroke-dasharray: 1800;
      animation: drawLine 2.4s ease-out forwards;
    }}
    .wave-flow {{
      stroke-dasharray: 28 212;
      animation: flowDash 4s linear infinite;
    }}
  </style>
  <rect width="1200" height="334" rx="26" fill="url(#obsidianBg)"/>
  <circle class="orb-1" cx="300" cy="210" r="190" fill="url(#orbEmerald)"/>
  <circle class="orb-2" cx="920" cy="200" r="200" fill="url(#orbPink)"/>

  <g clip-path="url(#actClip)">
    <rect x="12" y="10" width="1176" height="314" rx="24" fill="url(#glassSurface)"/>
    <rect class="shimmer" x="0" y="0" width="220" height="340" fill="url(#shimmerBeam)"/>
  </g>
  <rect x="12" y="10" width="1176" height="314" rx="24" stroke="url(#glassBorder)" stroke-width="1.4"/>

  <text x="36" y="40" fill="#34D399" font-size="12" font-weight="700" letter-spacing="2" class="font-mono">ACTIVITY WAVE &amp; STREAK TELEMETRY // LAST 42 DAYS</text>
  <text x="1164" y="40" text-anchor="end" fill="#64748B" font-size="11" font-weight="500" class="font-mono">UPDATED {escape(m['updated_at'])}</text>

  {''.join(card_svgs)}

  <!-- Graph Container -->
  <rect x="36" y="156" width="1128" height="146" rx="16" fill="url(#glassSurfaceInner)" stroke="url(#glassBorderSubtle)" stroke-width="1"/>
  <path d="{area_d}" fill="url(#waveArea)"/>
  <path class="wave-line" d="{line_d}" stroke="url(#cyanViolet)" stroke-width="2.8" stroke-linecap="round" stroke-linejoin="round" fill="none"/>
  <path class="wave-flow" d="{line_d}" stroke="#FFFFFF" stroke-width="3.2" stroke-linecap="round" stroke-linejoin="round" fill="none" opacity="0.85" filter="url(#softGlow)"/>
  {''.join(dots)}
</svg>"""


def build_footer_svg() -> str:
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="128" viewBox="0 0 1200 128" fill="none">
  <defs>
    {SHARED_DEFS}
    <clipPath id="footClip"><rect x="12" y="8" width="1176" height="112" rx="24"/></clipPath>
  </defs>
  <style>{SHARED_STYLES}</style>
  <rect width="1200" height="128" rx="26" fill="url(#obsidianBg)"/>
  <circle class="orb-1" cx="250" cy="64" r="145" fill="url(#orbCyan)"/>
  <circle class="orb-2" cx="950" cy="64" r="145" fill="url(#orbViolet)"/>

  <g clip-path="url(#footClip)">
    <rect x="12" y="8" width="1176" height="112" rx="24" fill="url(#glassSurface)"/>
    <path d="M12 94 Q 300 66, 600 94 T 1188 94 L 1188 120 L 12 120 Z" fill="#38BDF8" fill-opacity="0.06"/>
    <path d="M12 100 Q 320 122, 620 96 T 1188 100 L 1188 120 L 12 120 Z" fill="#C084FC" fill-opacity="0.06"/>
    <rect class="shimmer" x="0" y="0" width="220" height="140" fill="url(#shimmerBeam)"/>
  </g>
  <rect x="12" y="8" width="1176" height="112" rx="24" stroke="url(#glassBorder)" stroke-width="1.4"/>

  <text x="600" y="54" text-anchor="middle" fill="url(#auroraText)" font-size="21" font-weight="700" class="font-sans">Crafted in Liquid Glass · Let's build something extraordinary.</text>
  <text x="600" y="84" text-anchor="middle" fill="#94A3B8" font-size="12.5" font-weight="500" letter-spacing="1.4" class="font-mono">ABHINAV GIRI · @ABHINAVGIRI45 · INDIA</text>
</svg>"""


def main() -> None:
    stats_arg = Path(sys.argv[1]) if len(sys.argv) > 1 else None
    raw = fetch_github_stats(stats_arg)
    m = compute_metrics(raw)

    ASSETS_DIR.mkdir(parents=True, exist_ok=True)

    outputs = {
        "hero-glass.svg": build_hero_svg(m),
        "pill-github.svg": build_pill_svg("GitHub Dev", "#38BDF8", 174),
        "pill-web.svg": build_pill_svg("giri-os.pages.dev", "#C084FC", 206),
        "pill-x.svg": build_pill_svg("X · @AbhinavGiri45", "#E2E8F0", 206),
        "pill-ig.svg": build_pill_svg("Instagram", "#F472B6", 168),
        "pill-mail.svg": build_pill_svg("Say Hello", "#34D399", 164),
        "about-connect-glass.svg": build_about_svg(),
        "project-giri-os.svg": build_project_card_svg(
            "Giri OS",
            "OPERATING SYSTEM",
            "Independent Linux-based operating system.",
            "One System. Infinite Possibilities.",
            ["Python", "Shell", "Linux", "TypeScript"],
            "#38BDF8",
            "orbCyan",
        ),
        "project-giri-orbit.svg": build_project_card_svg(
            "Giri Orbit",
            "CLOUD-FREE SUITE",
            "Complete offline office suite &amp; native Win32 C++ apps.",
            "Drift Docs · Axis Sheets · Kinetic · Aegis PDF",
            ["C++", "JavaScript", "HTML/CSS", "Android"],
            "#C084FC",
            "orbViolet",
        ),
        "project-pustakverse.svg": build_project_card_svg(
            "PustakVerse",
            "OPEN KNOWLEDGE",
            "Books, discovery &amp; a calmer place to learn.",
            "Curated reading &amp; knowledge platform.",
            ["HTML", "JavaScript", "Python", "CSS"],
            "#34D399",
            "orbEmerald",
        ),
        "project-jatayu.svg": build_project_card_svg(
            "JATAYU",
            "NAVIGATION TECH",
            "Open-source Indian navigation &amp; mapping initiative.",
            "Independent positioning using Indian infrastructure.",
            ["TypeScript", "C++", "QML", "CMake"],
            "#F472B6",
            "orbPink",
        ),
        "project-girionix.svg": build_project_card_svg(
            "Abyntra / Girionix AI",
            "MULTIMODAL AI WORKSPACE",
            "Next-generation multimodal AI assistant, workspace &amp; native Android companion.",
            "Built for fast local &amp; cloud AI workflows.",
            ["Shell", "JavaScript", "Kotlin", "AI"],
            "#38BDF8",
            "orbCyan",
            width=1180,
            height=208,
        ),
        "tech-stack-glass.svg": build_tech_stack_svg(),
        "github-stats-glass.svg": build_github_stats_svg(m),
        "github-activity-glass.svg": build_activity_svg(m),
        "footer-glass.svg": build_footer_svg(),
    }

    for fname, content in outputs.items():
        (ASSETS_DIR / fname).write_text(content, encoding="utf-8")
        print(f"Generated {fname}")


if __name__ == "__main__":
    main()
