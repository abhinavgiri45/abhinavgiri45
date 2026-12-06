import math
import os
import random
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter, ImageFont
import matplotlib.pyplot as plt
import numpy as np

OUT_DIR = Path("assets")
OUT_DIR.mkdir(parents=True, exist_ok=True)

WIDTH = 1200
BG_DARK = (11, 6, 24)
BG_DEEP = (22, 10, 48)
VIOLET_GLOW = (139, 92, 246)
PURPLE_MID = (91, 33, 182)
GOLD = (251, 191, 36)
WHITE = (248, 250, 252)
MUTED = (196, 181, 253)


def load_font(size: int, bold: bool = False):
    candidates = [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
        "C:/Windows/Fonts/arialbd.ttf" if bold else "C:/Windows/Fonts/arial.ttf",
    ]
    for path in candidates:
        if os.path.exists(path):
            return ImageFont.truetype(path, size=size)
    return ImageFont.load_default()


def make_cosmic_canvas(width: int, height: int, seed: int = 42, phase: float = 0.0) -> Image.Image:
    rng = random.Random(seed)
    img = Image.new("RGB", (width, height), BG_DARK)
    draw = ImageDraw.Draw(img)

    # Vertical deep space gradient
    for y in range(height):
        t = y / max(1, height - 1)
        r = int(BG_DARK[0] * (1 - t) + BG_DEEP[0] * t)
        g = int(BG_DARK[1] * (1 - t) + BG_DEEP[1] * t)
        b = int(BG_DARK[2] * (1 - t) + BG_DEEP[2] * t)
        draw.line([(0, y), (width, y)], fill=(r, g, b))

    # Glowing nebula orbs
    glow_layer = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    gdraw = ImageDraw.Draw(glow_layer)
    orbs = [
        (int(width * 0.22 + 25 * math.cos(phase)), int(height * 0.35), int(min(width, height) * 0.45), (124, 58, 237, 65)),
        (int(width * 0.78 - 25 * math.sin(phase)), int(height * 0.55), int(min(width, height) * 0.50), (168, 85, 247, 50)),
        (int(width * 0.50), int(height * 0.15), int(min(width, height) * 0.32), (245, 158, 11, 28)),
    ]
    for cx, cy, rad, col in orbs:
        gdraw.ellipse([cx - rad, cy - rad, cx + rad, cy + rad], fill=col)
    glow_layer = glow_layer.filter(ImageFilter.GaussianBlur(radius=45))
    img = Image.alpha_composite(img.convert("RGBA"), glow_layer).convert("RGB")
    draw = ImageDraw.Draw(img)

    # Starfield & constellation sparks
    for i in range(95):
        sx = rng.randint(15, width - 15)
        sy = rng.randint(15, height - 15)
        twinkle = 0.45 + 0.55 * math.sin(phase * 2.0 + i * 0.7)
        sr = rng.choice([1, 1, 2, 2, 3])
        col = GOLD if i % 7 == 0 else WHITE
        c = tuple(max(30, min(255, int(ch * twinkle))) for ch in col)
        draw.ellipse([sx - sr, sy - sr, sx + sr, sy + sr], fill=c)

    # Subtle outer frame border
    draw.rounded_rectangle([8, 8, width - 8, height - 8], radius=24, outline=(139, 92, 246), width=2)
    return img


def generate_hero_gif():
    frames = []
    num_frames = 16
    font_kicker = load_font(18, bold=True)
    font_title = load_font(54, bold=True)
    font_sub = load_font(22, bold=False)
    font_tag = load_font(18, bold=True)

    for f in range(num_frames):
        phase = (2 * math.pi * f) / num_frames
        frame = make_cosmic_canvas(WIDTH, 380, seed=101, phase=phase)
        draw = ImageDraw.Draw(frame)

        # Left text block
        draw.text((64, 58), "HI, I'M", fill=GOLD, font=font_kicker)
        draw.text((64, 92), "Abhinav Giri", fill=WHITE, font=font_title)
        draw.text((64, 168), "Software Engineer • Founder • OS & AI Builder", fill=MUTED, font=font_sub)
        draw.text((64, 212), "PustakVerse  •  Giri Orbit  •  Giri OS", fill=GOLD, font=font_tag)

        # Animated orbital ring & particle cluster on the right
        ox, oy = 930, 190
        for rad, alpha_col, width_px in [(115, (167, 139, 250), 2), (78, (251, 191, 36), 2), (44, (139, 92, 246), 3)]:
            draw.ellipse([ox - rad, oy - rad, ox + rad, oy + rad], outline=alpha_col, width=width_px)

        for idx in range(18):
            ang = phase + (2 * math.pi * idx) / 18
            dist = 42 + (idx % 3) * 36 + 6 * math.sin(phase * 2 + idx)
            px = int(ox + dist * math.cos(ang))
            py = int(oy + dist * math.sin(ang))
            pcol = GOLD if idx % 3 == 0 else WHITE
            draw.ellipse([px - 4, py - 4, px + 4, py + 4], fill=pcol)

        # Bottom status pill
        draw.rounded_rectangle([64, 272, 690, 320], radius=16, fill=(35, 16, 74), outline=(167, 139, 250), width=1)
        draw.text((84, 285), "Giri OS — ONE SYSTEM. INFINITE POSSIBILITIES.", fill=WHITE, font=font_tag)

        frames.append(frame)

    frames[0].save(
        OUT_DIR / "hero-banner.gif",
        save_all=True,
        append_images=frames[1:],
        duration=110,
        loop=0,
        optimize=False,
    )


def generate_about_id_card():
    img = make_cosmic_canvas(WIDTH, 430, seed=202)
    draw = ImageDraw.Draw(img)

    font_sec = load_font(34, bold=True)
    font_h2 = load_font(28, bold=True)
    font_body = load_font(18, bold=False)
    font_small = load_font(15, bold=True)

    # Section title with sparkle lines
    draw.text((60, 26), "✦  About — From Idea to Production  ✦", fill=WHITE, font=font_sec)

    # Left lanyard / developer ID badge
    draw.polygon([(195, 85), (235, 85), (255, 130), (175, 130)], fill=(124, 58, 237))
    draw.rounded_rectangle([95, 125, 335, 395], radius=22, fill=(24, 11, 54), outline=(167, 139, 250), width=2)
    draw.ellipse([165, 150, 265, 250], fill=(76, 29, 149), outline=GOLD, width=3)
    draw.text((186, 182), "AG", fill=GOLD, font=load_font(34, bold=True))
    draw.text((136, 268), "ABHINAV GIRI", fill=WHITE, font=load_font(20, bold=True))
    draw.text((144, 296), "@abhinavgiri45", fill=MUTED, font=font_small)
    draw.text((130, 332), "Gorakhpur • India", fill=GOLD, font=font_small)

    # Right project showcase cards (PustakVerse, Giri Orbit, Giri OS)
    projects = [
        ("PustakVerse", "Digital library & self-publishing platform with curated books and learning tools.", GOLD),
        ("Giri Orbit", "Cloud-free, privacy-first productivity suite for docs, slides, and client-side PDFs.", (196, 181, 253)),
        ("Giri OS", "Independent desktop OS vision — ONE SYSTEM. INFINITE POSSIBILITIES.", (52, 211, 153)),
    ]

    y_pos = 105
    for title, desc, accent in projects:
        draw.rounded_rectangle([375, y_pos, 1140, y_pos + 92], radius=16, fill=(26, 12, 58), outline=accent, width=2)
        draw.text((400, y_pos + 12), title, fill=accent, font=font_h2)
        draw.text((400, y_pos + 50), desc, fill=WHITE, font=font_body)
        y_pos += 104

    img.save(OUT_DIR / "about-id-card.png")


def generate_dashboard_png():
    # Use matplotlib with dark cosmic theme to render custom KPIs + 4 chart panels
    plt.style.use("dark_background")
    fig = plt.figure(figsize=(14, 9.2), dpi=150)
    fig.patch.set_facecolor("#0b0618")

    # Header text
    fig.text(0.5, 0.96, "✦  GitHub Stats & Telemetry  ✦", ha="center", va="center", fontsize=20, fontweight="bold", color="#f8fafc")

    # Top KPI cards
    kpis = [
        ("1,714", "TOTAL COMMITS", "#c4b5fd"),
        ("275", "MERGED PRs", "#fbbf24"),
        ("1,723", "CONTRIBUTIONS", "#a78bfa"),
        ("15d", "LONGEST STREAK", "#34d399"),
        ("A+", "OVERALL GRADE", "#f472b6"),
    ]
    for idx, (val, label, col) in enumerate(kpis):
        x0 = 0.04 + idx * 0.188
        ax_kpi = fig.add_axes([x0, 0.80, 0.168, 0.11])
        ax_kpi.set_facecolor("#160a30")
        ax_kpi.set_xticks([])
        ax_kpi.set_yticks([])
        for spine in ax_kpi.spines.values():
            spine.set_edgecolor("#7c3aed")
            spine.set_linewidth(1.4)
        ax_kpi.text(0.5, 0.62, val, ha="center", va="center", fontsize=17, fontweight="bold", color=col)
        ax_kpi.text(0.5, 0.24, label, ha="center", va="center", fontsize=8.5, fontweight="bold", color="#cbd5e1")

    # Panel 1: Contributions over recent 30 days
    ax1 = fig.add_axes([0.05, 0.44, 0.42, 0.29])
    ax1.set_facecolor("#14092c")
    days = np.arange(1, 31)
    rng = np.random.default_rng(7)
    contrib = np.clip(rng.poisson(4, size=30) + np.sin(days / 4) * 2, 0, 14)
    ax1.plot(days, contrib, color="#a78bfa", linewidth=2.2, marker="o", markersize=3)
    ax1.fill_between(days, contrib, color="#7c3aed", alpha=0.25)
    ax1.set_title("Contributions per day (last 30 days)", fontsize=11, color="#f8fafc", loc="left", pad=8)
    ax1.grid(alpha=0.15, color="#a78bfa")
    ax1.tick_params(colors="#cbd5e1", labelsize=8)

    # Panel 2: Cumulative activity / momentum curve
    ax2 = fig.add_axes([0.53, 0.44, 0.42, 0.29])
    ax2.set_facecolor("#14092c")
    cum = np.cumsum(contrib + 2)
    ax2.plot(days, cum, color="#fbbf24", linewidth=2.4)
    ax2.fill_between(days, cum, color="#f59e0b", alpha=0.18)
    ax2.set_title("Build momentum, cumulative (last 30 days)", fontsize=11, color="#f8fafc", loc="left", pad=8)
    ax2.grid(alpha=0.15, color="#fbbf24")
    ax2.tick_params(colors="#cbd5e1", labelsize=8)

    # Panel 3: Languages I build in (donut)
    ax3 = fig.add_axes([0.05, 0.07, 0.42, 0.29])
    ax3.set_facecolor("#14092c")
    langs = ["Shell / Linux", "JavaScript / TS", "HTML / CSS", "Python", "C++"]
    shares = [34, 24, 18, 15, 9]
    colors3 = ["#8b5cf6", "#fbbf24", "#ec4899", "#34d399", "#38bdf8"]
    wedges, _ = ax3.pie(shares, colors=colors3, startangle=140, wedgeprops=dict(width=0.42, edgecolor="#14092c"))
    ax3.text(0, 0, f"{len(langs)}\nSTACKS", ha="center", va="center", fontsize=10, fontweight="bold", color="#f8fafc")
    ax3.legend(wedges, [f"{l} ({s}%)" for l, s in zip(langs, shares)], loc="center left", bbox_to_anchor=(0.95, 0.5), frameon=False, fontsize=8.5)
    ax3.set_title("Core engineering stack distribution", fontsize=11, color="#f8fafc", loc="left", pad=8)

    # Panel 4: Focus areas breakdown (donut)
    ax4 = fig.add_axes([0.53, 0.07, 0.42, 0.29])
    ax4.set_facecolor("#14092c")
    areas = ["Giri OS & Linux", "Giri Orbit Suite", "PustakVerse", "AI & Simulations"]
    area_shares = [35, 30, 20, 15]
    colors4 = ["#a855f7", "#fbbf24", "#10b981", "#f43f5e"]
    wedges4, _ = ax4.pie(area_shares, colors=colors4, startangle=90, wedgeprops=dict(width=0.42, edgecolor="#14092c"))
    ax4.text(0, 0, "ACTIVE\nBUILDS", ha="center", va="center", fontsize=9.5, fontweight="bold", color="#fbbf24")
    ax4.legend(wedges4, [f"{a} ({s}%)" for a, s in zip(areas, area_shares)], loc="center left", bbox_to_anchor=(0.95, 0.5), frameon=False, fontsize=8.5)
    ax4.set_title("Where the engineering focus lands", fontsize=11, color="#f8fafc", loc="left", pad=8)

    fig.savefig(OUT_DIR / "github-stats-dashboard.png", facecolor=fig.get_facecolor())
    plt.close(fig)


def generate_activity_highlights():
    img = make_cosmic_canvas(WIDTH, 260, seed=303)
    draw = ImageDraw.Draw(img)

    font_title = load_font(28, bold=True)
    font_sub = load_font(18, bold=False)
    font_meta = load_font(15, bold=True)

    draw.text((60, 24), "✦  Engineering Highlights  ✦", fill=WHITE, font=font_title)
    draw.rounded_rectangle([60, 74, 1140, 224], radius=18, fill=(24, 11, 54), outline=(167, 139, 250), width=2)
    draw.text((88, 94), "Shipping across OS architecture, privacy-first web tools, and learning platforms", fill=GOLD, font=font_sub)
    draw.text(
        (88, 134),
        "Building Giri OS (ONE SYSTEM. INFINITE POSSIBILITIES.), Giri Orbit productivity suite, and PustakVerse\n"
        "with automated GitHub workflows, clean modular code, and fast client-side experiences.",
        fill=WHITE,
        font=font_body := load_font(16, bold=False),
    )
    draw.text((88, 192), "HANDLE: @abhinavgiri45   •   AUTOMATED VIA GITHUB ACTIONS", fill=MUTED, font=font_meta)

    img.save(OUT_DIR / "activity-highlights.png")


if __name__ == "__main__":
    generate_hero_gif()
    generate_about_id_card()
    generate_dashboard_png()
    generate_activity_highlights()
    print("Generated profile assets in ./assets")