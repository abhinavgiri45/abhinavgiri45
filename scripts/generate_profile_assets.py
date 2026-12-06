#!/usr/bin/env python3
"""Draw the profile's violet-liquid glass artwork with Pillow and matplotlib."""
from pathlib import Path
import math

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "assets"
OUT.mkdir(parents=True, exist_ok=True)

INK = "#0b0618"
PLUM = "#160a30"
VIOLET = "#8b5cf6"
LILAC = "#c4b5fd"
GOLD = "#fbbf24"
PAPER = "#f6f0ff"
SOFT = "#b9a9d4"
FONT_PAIRS = [
    ("C:/Windows/Fonts/segoeui.ttf", "C:/Windows/Fonts/seguisb.ttf"),
    ("C:/Windows/Fonts/arial.ttf", "C:/Windows/Fonts/arialbd.ttf"),
    ("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"),
]


def font(size, bold=False):
    for regular, heavy in FONT_PAIRS:
        try:
            return ImageFont.truetype(heavy if bold else regular, size)
        except OSError:
            continue
    return ImageFont.load_default()


def background(size, seed=9):
    """Ink-dark field with uneven violet blooms and a few drawn flecks."""
    w, h = size
    yy, xx = np.mgrid[0:h, 0:w]
    x, y = xx / max(w - 1, 1), yy / max(h - 1, 1)
    a = np.exp(-(((x - .78) / .38) ** 2 + ((y - .45) / .72) ** 2))
    b = np.exp(-(((x - .22) / .42) ** 2 + ((y - .9) / .5) ** 2))
    arr = np.empty((h, w, 3), np.uint8)
    arr[:, :, 0] = np.clip(11 + 20*a + 14*b, 0, 255)
    arr[:, :, 1] = np.clip(6 + 5*a + 4*b, 0, 255)
    arr[:, :, 2] = np.clip(24 + 44*a + 32*b, 0, 255)
    im = Image.fromarray(arr, "RGB").convert("RGBA")
    d = ImageDraw.Draw(im)
    rng = np.random.default_rng(seed)
    for _ in range(w*h//8500):
        sx, sy = int(rng.integers(w)), int(rng.integers(h))
        r = int(rng.choice([1, 1, 2]))
        col = rng.choice(["#4b3673", "#806537", "#d7c49a"])
        d.ellipse((sx-r, sy-r, sx+r, sy+r), fill=col)
    return im


def label(im, xy, text, size, fill=PAPER, bold=False):
    ImageDraw.Draw(im).text(xy, text, font=font(size, bold), fill=fill)


def glow_dot(im, x, y, radius, color=(139, 92, 246, 90)):
    layer = Image.new("RGBA", im.size, (0, 0, 0, 0))
    ImageDraw.Draw(layer).ellipse((x-radius, y-radius, x+radius, y+radius), fill=color)
    im.alpha_composite(layer.filter(ImageFilter.GaussianBlur(radius * 1.6)))
    ImageDraw.Draw(im).ellipse((x-radius//3, y-radius//3, x+radius//3, y+radius//3), fill=GOLD)


def liquid_vessel(im, box, phase=0.0, bubbles=True):
    """A hand-drawn tapered tumbler, with a moving meniscus and rising bubbles."""
    x, y, w, h = box
    vessel = [(x+24,y+8),(x+w-24,y+8),(x+w-42,y+h-34),(x+w-62,y+h-10),(x+62,y+h-10),(x+42,y+h-34)]
    mask = Image.new("L", im.size, 0)
    ImageDraw.Draw(mask).polygon(vessel, fill=255)

    # A little backlight gives the liquid its glass depth before the highlights.
    back = Image.new("RGBA", im.size, (0,0,0,0))
    ImageDraw.Draw(back).polygon(vessel, fill=(190,158,255,24))
    im.alpha_composite(back)

    yy, xx = np.mgrid[0:im.height, 0:im.width]
    local_x = (xx - x) / max(w, 1)
    wave = y + h*.50 + np.sin(local_x*9 + phase)*h*.035 + np.sin(local_x*17 - phase*.8)*h*.012
    inside = np.zeros((im.height, im.width), dtype=np.uint8)
    liquid_area = (yy >= wave) & (xx >= x+40) & (xx <= x+w-40) & (yy <= y+h-10)
    inside[liquid_area] = 255
    liquid_mask = Image.fromarray(inside, "L")
    liquid_mask = Image.fromarray(np.minimum(np.asarray(liquid_mask), np.asarray(mask)), "L")

    # Layered color bands mimic light bending through a real violet drink.
    shade = np.zeros((im.height, im.width, 4), dtype=np.uint8)
    shade[:, :, 0] = np.clip(116 + 42*np.sin(local_x*8 + phase), 0, 255)
    shade[:, :, 1] = np.clip(24 + 24*np.cos(local_x*5 - phase), 0, 255)
    shade[:, :, 2] = np.clip(164 + 60*(1 - yy/max(im.height,1)), 0, 255)
    shade[:, :, 3] = 228
    fluid = Image.fromarray(shade, "RGBA")
    fluid.putalpha(liquid_mask)
    im.alpha_composite(fluid)

    # Curved surface line and a slower swirl underneath it.
    d = ImageDraw.Draw(im)
    wave_points = []
    for i in range(45):
        u = i / 44
        wx = x + 42 + u*(w-84)
        wy = y + h*.50 + math.sin(u*9+phase)*h*.035 + math.sin(u*17-phase*.8)*h*.012
        wave_points.append((wx, wy))
    d.line(wave_points, fill=(226,209,255,210), width=max(2,w//130))
    d.line([(x+58,y+h*.72),(x+w*.40,y+h*.68),(x+w*.68,y+h*.75),(x+w-58,y+h*.70)], fill=(208,183,255,100), width=max(2,w//160))

    if bubbles:
        for i in range(9):
            bx = x + 70 + ((i*47 + int(phase*21)) % max(w-140, 1))
            by = y + h*.58 - ((i*39 + int(phase*29)) % max(int(h*.45),1))
            r = 3 + (i % 3)
            d.ellipse((bx-r,by-r,bx+r,by+r), outline=(237,227,255,170), width=2)
            d.arc((bx-r+1,by-r+1,bx+r-1,by+r-1), 190, 285, fill=(255,255,255,230), width=1)

    # Transparent rim, tapered sides, weighted foot, and a thin reflected edge.
    d.line(vessel + [vessel[0]], fill=(235,225,255,205), width=max(2,w//100), joint="curve")
    d.line((x+25,y+8,x+w-25,y+8), fill=(255,255,255,190), width=max(2,w//85))
    d.line((x+40,y+26,x+58,y+h-52), fill=(255,255,255,95), width=max(2,w//115))
    d.line((x+w-42,y+30,x+w-61,y+h-57), fill=(212,193,255,95), width=max(2,w//130))
    d.line((x+63,y+h-10,x+w-63,y+h-10), fill=(255,255,255,165), width=max(3,w//60))
    glow_dot(im, x+w*.77, y+h*.31 + math.sin(phase)*5, max(10,w//14), (151,104,255,72))
    # Restore the tiny golden specular point over the glow.
    ImageDraw.Draw(im).ellipse((x+w*.77-3,y+h*.31-3,x+w*.77+3,y+h*.31+3), fill=GOLD)


def squiggle(draw, points, color, width=3):
    draw.line(points, fill=color, width=width, joint="curve")


# Hero animation: an orbiting particle monogram, glass panels, and violet liquid.
hero_frames = []
for frame in range(24):
    phase = frame * math.tau / 24
    im = background((1360, 430), seed=19).convert("RGBA")
    d = ImageDraw.Draw(im)
    # Fine orbital paths and a seeded star portrait made from the initials.
    cx, cy = 1020, 210
    for radius, alpha, speed in [(116, 55, 1), (148, 30, -1), (82, 32, 1)]:
        d.arc((cx-radius,cy-radius,cx+radius,cy+radius), 192+int(phase*20*speed), 352+int(phase*20*speed), fill=(187,151,255,alpha), width=1)
    # Particles follow a custom AG monogram, with a sparse halo around the letterform.
    rng = np.random.default_rng(715)
    glyph = Image.new("L", (220, 150), 0)
    ImageDraw.Draw(glyph).text((20, 13), "AG", font=font(94, True), fill=255, stroke_width=1)
    mask_data = np.asarray(glyph)
    gy, gx = np.where(mask_data > 64)
    take = rng.choice(len(gx), size=min(680, len(gx)), replace=False)
    pulse = .78 + .22*math.sin(phase)
    for j in take:
        px = cx - 93 + gx[j] + rng.normal(0, 1.2)
        py = cy - 64 + gy[j] + rng.normal(0, 1.2)
        r = 1 if j % 4 else 2
        alpha = int((120 + (j % 4)*28)*pulse)
        d.ellipse((px-r,py-r,px+r,py+r), fill=(246,221,255,alpha))
    # A few drifting points break the typography's hard edge and catch the light.
    for j in range(48):
        theta = rng.random()*math.tau
        rr = rng.uniform(82, 132)
        px = cx + math.cos(theta+phase*.08)*rr
        py = cy + math.sin(theta+phase*.08)*rr*.68
        d.ellipse((px-1,py-1,px+1,py+1), fill=(207,177,255,115))
    label(im, (76, 56), "ABHINAV GIRI", 49, PAPER, True)
    label(im, (80, 122), "A SMALL STUDIO FOR BIG IDEAS", 15, GOLD, True)
    squiggle(d, [(80,157),(156,153),(230,158),(310,151),(394,155)], (167,139,250,185), 2)
    label(im, (80, 187), "I build useful things,", 23, PAPER)
    label(im, (80, 222), "then keep making them better.", 23, PAPER)
    # A quiet glass plaque carries the three projects like a real portfolio index.
    d.rounded_rectangle((76,296,770,373), radius=16, fill=(19,10,40,178), outline=(160,126,229,120), width=1)
    label(im, (99, 310), "IN THE WORKS", 11, GOLD, True)
    label(im, (99, 337), "PustakVerse   ·   Giri Orbit   ·   Giri OS", 17, PAPER, True)
    label(im, (908, 375), "ONE SYSTEM. INFINITE POSSIBILITIES.", 11, SOFT, True)
    # Liquid vessel remains part of the visual identity; highlights travel each loop.
    liquid_vessel(im, (840, 45, 235, 300), phase, bubbles=True)
    # Bright monogram floats beside the glass, clear of its liquid silhouette.
    for radius in (68, 92):
        d.arc((1170-radius,210-radius,1170+radius,210+radius), 205+int(phase*12), 335+int(phase*12), fill=(200,171,255,70), width=1)
    for j in take[:430]:
        px = 1170 - 84 + gx[j]*.78 + rng.normal(0, .8)
        py = 210 - 45 + gy[j]*.78 + rng.normal(0, .8)
        r = 1 if j % 3 else 2
        d.ellipse((px-r,py-r,px+r,py+r), fill=(250,224,255,205))
    label(im, (1079, 320), "ABHINAV  /  AG", 12, GOLD, True)
    glint_x = 825 + int((frame * 37) % 410)
    d.line((glint_x-28, 54+math.sin(phase)*10, glint_x, 52+math.sin(phase)*10), fill=(251,191,36,150), width=2)
    d.ellipse((glint_x-2,49+math.sin(phase)*10,glint_x+2,55+math.sin(phase)*10), fill=GOLD)
    hero_frames.append(im.convert("RGB"))
hero_palette = hero_frames[0].quantize(colors=128, method=Image.Quantize.FASTOCTREE)
hero_frames = [frame.quantize(palette=hero_palette, dither=Image.Dither.NONE) for frame in hero_frames]
hero_frames[0].save(OUT/"hero-banner.gif", save_all=True, append_images=hero_frames[1:], duration=95, loop=0, optimize=True, disposal=2)

# A second close-up liquid loop for use as a small animated signature in the README.
liquid_frames = []
for frame in range(20):
    phase = frame * math.tau / 20
    im = background((500, 500), seed=41).convert("RGBA")
    label(im, (38, 26), "LIQUID STUDY  /  01", 15, GOLD, True)
    liquid_vessel(im, (112, 65, 276, 405), phase, bubbles=True)
    liquid_frames.append(im.convert("RGB"))
liquid_palette = liquid_frames[0].quantize(colors=128, method=Image.Quantize.FASTOCTREE)
liquid_frames = [frame.quantize(palette=liquid_palette, dither=Image.Dither.NONE) for frame in liquid_frames]
liquid_frames[0].save(OUT/"violet-liquid-loop.gif", save_all=True, append_images=liquid_frames[1:], duration=100, loop=0, optimize=True, disposal=2)


# Project card: three separate violet glass panes with restrained gold details.
im = background((1360, 570), seed=27).convert("RGBA")
label(im, (56, 40), "ABOUT  /  FROM IDEA TO PRODUCTION", 30, GOLD, True)
label(im, (60, 88), "A few things taking shape at my desk.", 17, SOFT)
projects = [
    ("01", "PUSTAKVERSE", "Books, discovery, and a calmer place to learn.", "pustakverse.pages.dev"),
    ("02", "GIRI ORBIT", "A browser-based workspace for everyday making.", "giri-orbit.pages.dev   /   giri-orbit"),
    ("03", "GIRI OS", '"ONE SYSTEM. INFINITE POSSIBILITIES."', "giri-os.pages.dev"),
]
for i, (number, name, desc, url) in enumerate(projects):
    x = 58 + i*421
    y = 140
    d = ImageDraw.Draw(im)
    # Soft shadow, translucent inset, and offset highlight make the panes feel like glass.
    d.rounded_rectangle((x+3,y+8,x+394,y+363),radius=22,fill=(5,3,13,130))
    d.rounded_rectangle((x,y,x+390,y+354),radius=22,fill=(27,15,54,205),outline=(149,116,214,175),width=2)
    d.line((x+24,y+2,x+112,y+2),fill=(230,211,255,220),width=2)
    d.ellipse((x+26,y+32,x+52,y+58),fill=(106,64,181,210),outline=(201,174,255,210),width=1)
    label(im, (x+33,y+35), number, 11, PAPER, True)
    label(im, (x+24,y+86), name, 22, PAPER, True)
    d.line((x+24,y+125,x+106,y+125),fill=(251,191,36,215),width=3)
    label(im, (x+24,y+151), desc, 15, SOFT)
    label(im, (x+24,y+259), url, 12, "#e3d6ff")
    d.rounded_rectangle((x+24,y+303,x+144,y+333),radius=15,fill=(96,59,160,120),outline=(179,146,239,155),width=1)
    label(im,(x+40,y+309),"OPEN PROJECT  >",10,GOLD,True)
label(im, (60, 527), "IDEAS IN MOTION  ·  BUILT IN PUBLIC", 12, "#8d7ba8", True)
im.convert("RGB").save(OUT/"about-id-card.png", optimize=True)


# Stats graphic: supplementary visual map; live activity cards remain in the README.
plt.rcParams.update({
    "figure.facecolor": INK, "axes.facecolor": PLUM, "text.color": PAPER,
    "axes.labelcolor": SOFT, "xtick.color": SOFT, "ytick.color": SOFT,
    "font.family": "DejaVu Sans", "savefig.facecolor": INK,
})
fig = plt.figure(figsize=(15,8.5), dpi=150)
fig.suptitle("GITHUB / WORK IN MOTION", color=GOLD, fontsize=19, fontweight="bold", x=.075, ha="left", y=.985)
fig.text(.076,.928,"Illustrative focus mix  ·  live activity and language data in cards above",color=SOFT,fontsize=10)
tiles=[("CURRENTLY","BUILDING"),("FAVORITE MODE","ITERATING"),("NEXT UP","MORE TO SHIP"),("STATUS","IN PROGRESS"),("FOCUS","PRODUCTS")]
for i,(title,value) in enumerate(tiles):
    xpos=.075+i*.185
    fig.add_artist(FancyBboxPatch((xpos,.785),.165,.105,boxstyle="round,pad=0.004,rounding_size=0.014",transform=fig.transFigure,facecolor="#21103f",edgecolor="#7657a7",linewidth=1.1,zorder=0))
    ax=fig.add_axes([xpos+.009,.792,.147,.087]); ax.set_facecolor("none")
    for spine in ax.spines.values(): spine.set_visible(False)
    ax.set_xticks([]); ax.set_yticks([])
    ax.text(.02,.68,title,color=SOFT,fontsize=8.5,transform=ax.transAxes)
    ax.text(.02,.12,value,color=GOLD,fontsize=11,fontweight="bold",transform=ax.transAxes)

ax=fig.add_axes([.085,.48,.54,.22]); x=np.arange(12); y=np.array([3,5,4,7,6,9,7,10,8,12,10,13])
ax.plot(x,y,color=VIOLET,lw=7,alpha=.14); ax.plot(x,y,color=GOLD,lw=2.3,marker="o",ms=4)
ax.fill_between(x,y,color=VIOLET,alpha=.13); ax.set_title("Contribution rhythm  ·  sample curve",loc="left",color=PAPER,fontsize=11,pad=12)
ax.grid(alpha=.14); ax.spines[:].set_color("#49376b")

ax=fig.add_axes([.085,.13,.54,.24]); t=np.linspace(0,1,48); curve=np.cumsum(np.maximum(0,np.sin(t*14)+1.15))
ax.plot(t,curve,color=LILAC,lw=8,alpha=.12); ax.plot(t,curve,color=VIOLET,lw=2.7); ax.fill_between(t,curve,color=VIOLET,alpha=.12)
ax.set_title("Cumulative activity shape  ·  sample curve",loc="left",color=PAPER,fontsize=11,pad=12)
ax.grid(alpha=.14); ax.spines[:].set_color("#49376b")

ax=fig.add_axes([.69,.47,.25,.26]); labels=["Python","JavaScript / TypeScript","HTML / CSS","Shell / Linux","C++"]; vals=[30,25,20,15,10]
ax.pie(vals,labels=labels,colors=[GOLD,VIOLET,"#7c3aed","#38bdf8","#f472b6"],textprops={"color":PAPER,"fontsize":8},wedgeprops={"width":.42,"edgecolor":INK})
ax.set_title("Languages  ·  illustrative mix",color=PAPER,fontsize=11,pad=12)

ax=fig.add_axes([.69,.13,.25,.25]); labs=["Products","Web","Systems","Learning"]; vals=[38,27,20,15]
ax.barh(labs,vals,color=[GOLD,VIOLET,"#7c3aed","#38bdf8"],height=.58); ax.invert_yaxis(); ax.set_xlim(0,42)
ax.set_title("Project focus  ·  illustration",loc="left",color=PAPER,fontsize=11,pad=12); ax.grid(axis="x",alpha=.14); ax.spines[:].set_color("#49376b")
fig.savefig(OUT/"github-stats-dashboard.png",dpi=150,bbox_inches="tight",facecolor=INK); plt.close(fig)


# Engineering card: plain language, deliberately varied accents, no canned claims.
im=background((1360,500),seed=33).convert("RGBA")
label(im,(58,42),"HOW I LIKE TO BUILD",34,GOLD,True)
label(im,(62,95),"Notes from the workbench",18,SOFT)
notes=[
    ("01","START SMALL","Get a useful first version in front of people."),
    ("02","KEEP THE DETAILS","Good spacing, states, and edge cases matter."),
    ("03","MAKE IT OWNABLE","Every project should have its own point of view."),
    ("04","SHIP, THEN LEARN","Real feedback beats guessing from the sidelines."),
]
for i,(num,head,body) in enumerate(notes):
    col=i%2; row=i//2; x=64+col*646; y=150+row*166
    d=ImageDraw.Draw(im)
    d.rounded_rectangle((x+4,y+8,x+578,y+145),radius=18,fill=(5,3,13,150))
    d.rounded_rectangle((x,y,x+570,y+136),radius=18,fill=(29,15,58,205),outline=(145,108,211,170),width=2)
    d.line((x+22,y+2,x+112,y+2),fill=(226,207,255,210),width=2)
    d.ellipse((x+22,y+24,x+56,y+58),fill=(91,58,151,190),outline=(193,164,247,185),width=1)
    label(im,(x+31,y+31),num,13,GOLD,True)
    label(im,(x+74,y+25),head,20,PAPER,True)
    label(im,(x+74,y+68),body,14,SOFT)
    d.ellipse((x+520,y+29,x+546,y+55),outline=(167,139,250,210),width=2)
    d.ellipse((x+529,y+38,x+537,y+46),fill=GOLD)
    squiggle(d,[(x+74,y+108),(x+162,y+104),(x+249,y+109),(x+336,y+102)],(139,92,246,150),2)
im.convert("RGB").save(OUT/"activity-highlights.png",optimize=True)

print("Generated profile visuals in", OUT)
