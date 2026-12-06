#!/usr/bin/env python3
"""Render the violet-glass and gold visuals used by the profile README."""
from pathlib import Path
import math

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "assets"
OUT.mkdir(parents=True, exist_ok=True)

BG = "#0b0618"
PANEL = "#160a30"
GOLD = "#fbbf24"
WHITE = "#f7f2ff"
MUTED = "#c5b9df"
VIOLET = "#a78bfa"
BLUE = "#38bdf8"
PINK = "#f472b6"

FONT_CANDIDATES = [
    ("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"),
    ("C:/Windows/Fonts/segoeui.ttf", "C:/Windows/Fonts/seguisb.ttf"),
    ("C:/Windows/Fonts/arial.ttf", "C:/Windows/Fonts/arialbd.ttf"),
    ("/System/Library/Fonts/Supplemental/Arial.ttf", "/System/Library/Fonts/Supplemental/Arial Bold.ttf"),
]


def font(size, bold=False):
    for regular, heavy in FONT_CANDIDATES:
        try:
            return ImageFont.truetype(heavy if bold else regular, size)
        except OSError:
            pass
    return ImageFont.load_default()


def base(size, seed=8):
    """Deep-space gradient with a blurred violet nebula and fine stars."""
    w, h = size
    yy, xx = np.mgrid[0:h, 0:w]
    x = xx / max(w - 1, 1)
    y = yy / max(h - 1, 1)
    glow_a = np.exp(-(((x - 0.78) / 0.38) ** 2 + ((y - 0.42) / 0.72) ** 2))
    glow_b = np.exp(-(((x - 0.22) / 0.42) ** 2 + ((y - 0.9) / 0.5) ** 2))
    arr = np.zeros((h, w, 3), dtype=np.uint8)
    arr[:, :, 0] = np.clip(11 + 25 * glow_a + 14 * glow_b, 0, 255)
    arr[:, :, 1] = np.clip(6 + 7 * glow_a + 4 * glow_b, 0, 255)
    arr[:, :, 2] = np.clip(24 + 47 * glow_a + 34 * glow_b, 0, 255)
    im = Image.fromarray(arr, "RGB")
    d = ImageDraw.Draw(im)
    rng = np.random.default_rng(seed)
    for _ in range(w * h // 2600):
        sx, sy = int(rng.integers(w)), int(rng.integers(h))
        r = int(rng.choice([1, 1, 1, 2]))
        color = rng.choice(["#49376b", "#806537", "#d7c49a", "#a78bfa"])
        d.ellipse((sx-r, sy-r, sx+r, sy+r), fill=color)
    return im


def glass_card(im, box, radius=22, fill=(28, 15, 57, 194)):
    """Layer a soft violet glow, translucent pane, lit edge, and glass glint."""
    x1, y1, x2, y2 = box
    glow = Image.new("RGBA", im.size, (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    gd.rounded_rectangle(box, radius=radius, fill=(167, 139, 250, 52))
    im.alpha_composite(glow.filter(ImageFilter.GaussianBlur(20)))
    pane = Image.new("RGBA", im.size, (0, 0, 0, 0))
    pd = ImageDraw.Draw(pane)
    pd.rounded_rectangle(box, radius=radius, fill=fill, outline=(199, 180, 255, 118), width=2)
    pd.line((x1 + radius, y1 + 2, x2 - radius, y1 + 2), fill=(255, 255, 255, 86), width=2)
    # A restrained diagonal sheen makes the panel read as glass, not a flat card.
    pd.line((x1 + 24, y1 + 4, x1 + 170, y1 + 4), fill=(255, 255, 255, 105), width=2)
    im.alpha_composite(pane)


def glow_text(im, xy, label, size, color=WHITE, bold=False, halo=VIOLET):
    layer = Image.new("RGBA", im.size, (0, 0, 0, 0))
    ImageDraw.Draw(layer).text(xy, label, font=font(size, bold), fill=color)
    mask = layer.getchannel("A")
    bloom = Image.new("RGBA", im.size, (0, 0, 0, 0))
    bloom.paste(Image.new("RGBA", im.size, (*ImageColor(halo), 0)), (0, 0))
    bloom.putalpha(mask.filter(ImageFilter.GaussianBlur(max(2, size // 5))).point(lambda a: int(a * 0.33)))
    im.alpha_composite(bloom)
    im.alpha_composite(layer)


def ImageColor(value):
    value = value.lstrip("#")
    return tuple(int(value[i:i+2], 16) for i in (0, 2, 4))


def star_glint(draw, x, y, r, color):
    draw.line((x-r*2, y, x+r*2, y), fill=color, width=2)
    draw.line((x, y-r*2, x, y+r*2), fill=color, width=2)
    draw.ellipse((x-r, y-r, x+r, y+r), fill=WHITE)


# Animated hero: orbiting light, traveling comet, shimmering glass, twinkling stars.
frames = []
for phase in range(24):
    im = base((1400, 440), seed=17).convert("RGBA")
    glass_card(im, (28, 28, 1372, 412), radius=30, fill=(19, 9, 43, 158))
    d = ImageDraw.Draw(im)
    cx, cy = 1080, 210
    angle = phase * math.tau / 24
    pulse = math.sin(angle)
    halo = Image.new("RGBA", im.size, (0, 0, 0, 0))
    hd = ImageDraw.Draw(halo)
    rr = 123 + pulse * 10
    hd.ellipse((cx-rr, cy-rr, cx+rr, cy+rr), fill=(251, 191, 36, 36))
    hd.ellipse((cx-150, cy-64, cx+150, cy+64), fill=(167, 139, 250, 24))
    im.alpha_composite(halo.filter(ImageFilter.GaussianBlur(35)))
    d = ImageDraw.Draw(im)
    d.ellipse((cx-82, cy-82, cx+82, cy+82), fill=(26, 13, 55, 195), outline=(251, 191, 36, 220), width=3)
    d.ellipse((cx-150, cy-48, cx+150, cy+48), outline=(167, 139, 250, 210), width=3)
    d.ellipse((cx-132, cy-35, cx+132, cy+35), outline=(255, 255, 255, 75), width=1)
    px, py = cx + math.cos(angle) * 150, cy + math.sin(angle) * 48
    d.ellipse((px-10, py-10, px+10, py+10), fill=GOLD)
    d.ellipse((px-22, py-22, px+22, py+22), outline=(251, 191, 36, 105), width=2)
    comet_x = 720 + (phase * 29) % 440
    comet_y = 104 + math.sin(angle) * 34
    d.line((comet_x-90, comet_y+24, comet_x, comet_y), fill=(167, 139, 250, 140), width=3)
    d.ellipse((comet_x-6, comet_y-6, comet_x+6, comet_y+6), fill=WHITE)
    for k in range(4):
        sx = 650 + ((phase * 71 + k * 157) % 650)
        sy = 75 + ((k * 73 + phase * 17) % 260)
        if phase % 4 == k:
            star_glint(d, sx, sy, 4, (251, 191, 36, 180))
    glow_text(im, (78, 76), "ABHINAV GIRI", 56, WHITE, True)
    glow_text(im, (84, 153), "IDEAS, BUILT FOR ORBIT.", 25, GOLD, True, GOLD)
    glow_text(im, (84, 204), "PustakVerse   ·   Giri Orbit   ·   Giri OS", 22, MUTED)
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((84, 311, 384, 354), radius=18, fill=(167, 139, 250, 42), outline=(199, 180, 255, 110), width=1)
    glow_text(im, (103, 321), "BUILD   •   LEARN   •   SHIP", 16, WHITE, True)
    frames.append(im.convert("RGB"))
frames[0].save(OUT / "hero-banner.gif", save_all=True, append_images=frames[1:], duration=90, loop=0, optimize=True, disposal=2)


# About — From Idea to Production glass card.
im = base((1400, 650)).convert("RGBA")
glass_card(im, (22, 22, 1378, 628), radius=30, fill=(19, 9, 43, 176))
glow_text(im, (66, 52), "ABOUT — FROM IDEA TO PRODUCTION", 34, GOLD, True, GOLD)
glow_text(im, (70, 105), "A constellation of ideas, shaped into useful products.", 18, MUTED)
projects = [
    ("PUSTAKVERSE", "A home for discovering books", "https://pustakverse.pages.dev/"),
    ("GIRI ORBIT", "A personal digital universe  ·  giri-orbit", "https://giri-orbit.pages.dev/"),
    ("GIRI OS", '"ONE SYSTEM. INFINITE POSSIBILITIES."', "https://giri-os.pages.dev/"),
]
for i, (name, desc, url) in enumerate(projects):
    y = 166 + i * 142
    glass_card(im, (58, y, 1342, y + 116), radius=20, fill=(28, 15, 57, 174))
    d = ImageDraw.Draw(im)
    d.ellipse((82, y+37, 122, y+77), fill=(251, 191, 36, 232))
    d.ellipse((75, y+30, 129, y+84), outline=(251, 191, 36, 92), width=2)
    glow_text(im, (154, y+19), name, 23, WHITE, True)
    glow_text(im, (154, y+55), desc, 16, GOLD if i == 2 else MUTED)
    glow_text(im, (790, y+43), url, 15, "#dfd4ff")
im.convert("RGB").save(OUT / "about-id-card.png", optimize=True)


# Stats dashboard with glass KPI tiles, two activity curves, and labeled focus mix.
plt.rcParams.update({
    "figure.facecolor": BG, "axes.facecolor": "#160a30", "text.color": WHITE,
    "axes.labelcolor": MUTED, "xtick.color": MUTED, "ytick.color": MUTED,
    "font.family": "DejaVu Sans", "savefig.facecolor": BG,
})
fig = plt.figure(figsize=(15, 9), dpi=150)
fig.suptitle("GITHUB STATS & TELEMETRY", color=GOLD, fontsize=22, fontweight="bold", x=.075, ha="left", y=.97)
fig.text(.076, .93, "Illustrative visual overview  ·  live GitHub totals are not embedded", color=MUTED, fontsize=10)
for i, (label, val) in enumerate([("PROJECTS", "IN MOTION"), ("FOCUS", "BUILDING"), ("RHYTHM", "CONSISTENT"), ("CURIOSITY", "ALWAYS ON")]):
    ax = fig.add_axes([.075 + i*.225, .79, .195, .105])
    ax.set_facecolor("#21103f")
    for spine in ax.spines.values(): spine.set_color("#7657a7")
    ax.set_xticks([]); ax.set_yticks([])
    ax.text(.08, .65, label, color=MUTED, fontsize=9, transform=ax.transAxes)
    ax.text(.08, .19, val, color=GOLD, fontsize=13, fontweight="bold", transform=ax.transAxes)

ax = fig.add_axes([.085, .49, .54, .22])
x = np.arange(12); y = np.array([3, 5, 4, 7, 6, 9, 7, 10, 8, 12, 10, 13])
ax.plot(x, y, color=GOLD, lw=7, alpha=.12); ax.plot(x, y, color=GOLD, lw=2.4, marker="o", ms=4)
ax.fill_between(x, y, color=GOLD, alpha=.12)
ax.set_title("Contribution trend  ·  illustrative", loc="left", color=WHITE, fontsize=11, pad=12)
ax.grid(alpha=.14); ax.spines[:].set_color("#49376b")

ax = fig.add_axes([.085, .14, .54, .24])
t = np.linspace(0, 1, 48); curve = np.cumsum(np.maximum(0, np.sin(t*14)+1.15))
ax.plot(t, curve, color=VIOLET, lw=8, alpha=.12); ax.plot(t, curve, color=VIOLET, lw=2.6)
ax.fill_between(t, curve, color=VIOLET, alpha=.12)
ax.set_title("Cumulative activity curve  ·  illustrative", loc="left", color=WHITE, fontsize=11, pad=12)
ax.grid(alpha=.14); ax.spines[:].set_color("#49376b")

ax = fig.add_axes([.69, .47, .25, .26])
labels = ["Python", "JavaScript / TypeScript", "HTML / CSS", "Shell / Linux", "C++"]
vals = [30, 25, 20, 15, 10]
ax.pie(vals, labels=labels, colors=[GOLD, VIOLET, "#7c3aed", BLUE, PINK],
       textprops={"color": WHITE, "fontsize": 8}, wedgeprops={"width": .42, "edgecolor": BG})
ax.set_title("Core tech  ·  focus mix", color=WHITE, fontsize=11, pad=12)

ax = fig.add_axes([.69, .14, .25, .25])
labs = ["Products", "Web", "Systems", "Learning"]
vals = [38, 27, 20, 15]
ax.barh(labs, vals, color=[GOLD, VIOLET, "#7c3aed", BLUE], height=.58)
ax.invert_yaxis(); ax.set_xlim(0, 42)
ax.set_title("Project focus  ·  illustrative", loc="left", color=WHITE, fontsize=11, pad=12)
ax.grid(axis="x", alpha=.14); ax.spines[:].set_color("#49376b")
fig.savefig(OUT / "github-stats-dashboard.png", dpi=150, bbox_inches="tight", facecolor=BG)
plt.close(fig)


# Engineering highlights with luminous glass panes and concise copy.
im = base((1400, 620)).convert("RGBA")
glass_card(im, (22, 22, 1378, 598), radius=30, fill=(19, 9, 43, 176))
glow_text(im, (66, 54), "ENGINEERING HIGHLIGHTS", 34, GOLD, True, GOLD)
glow_text(im, (70, 108), "How curiosity becomes software people can use.", 18, MUTED)
items = [
    ("01", "IDEA → PRODUCT", "Turn concepts into useful experiences."),
    ("02", "BUILD IN PUBLIC", "Learn by shipping and iterating."),
    ("03", "SYSTEMS THINKING", "Connect details into a coherent whole."),
    ("04", "ALWAYS EXPLORING", "Follow curiosity across code and design."),
]
for i, (number, heading, body) in enumerate(items):
    x = 58 + (i % 2) * 650
    y = 174 + (i // 2) * 184
    glass_card(im, (x, y, x+610, y+144), radius=22, fill=(30, 16, 61, 188))
    glow_text(im, (x+24, y+36), number, 28, GOLD, True, GOLD)
    glow_text(im, (x+100, y+31), heading, 21, WHITE, True)
    glow_text(im, (x+100, y+76), body, 16, MUTED)
im.convert("RGB").save(OUT / "activity-highlights.png", optimize=True)

print("Generated four violet-glass profile visuals in", OUT)