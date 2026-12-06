#!/usr/bin/env python3
"""Generate the cosmic violet-and-gold artwork for this profile README."""
from pathlib import Path
import math
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "assets"
OUT.mkdir(parents=True, exist_ok=True)
BG, PANEL, GOLD, MUTED, WHITE = "#0b0618", "#160a30", "#fbbf24", "#b8a9d5", "#f7f2ff"
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
FONT_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
def font(size, bold=False):
    try: return ImageFont.truetype(FONT_B if bold else FONT, size)
    except OSError: return ImageFont.load_default()
def base(size, seed=8):
    w,h=size; im=Image.new("RGB",size,BG); d=ImageDraw.Draw(im)
    rng=np.random.default_rng(seed)
    for _ in range(w*h//4200):
        x=int(rng.integers(w)); y=int(rng.integers(h)); r=int(rng.choice([1,1,2]))
        d.ellipse((x-r,y-r,x+r,y+r), fill=rng.choice(["#49376b","#806537","#d7c49a"]))
    return im
def title(im, text, sub=None):
    d=ImageDraw.Draw(im); d.text((42,30),text,font=font(28,True),fill=GOLD)
    if sub: d.text((44,70),sub,font=font(14),fill=MUTED)
def card(d, box, fill=PANEL, outline="#38235d", radius=16): d.rounded_rectangle(box,radius,fill=fill,outline=outline,width=2)

# Animated hero: gently pulsing orbit and twinkling stars.
frames=[]
for phase in range(12):
    im=base((1200,360),seed=12); glow=Image.new("RGBA",im.size,(0,0,0,0)); gd=ImageDraw.Draw(glow)
    cx,cy=940,175; pulse=math.sin(phase*math.tau/12)
    gd.ellipse((cx-105-pulse*8,cy-105-pulse*8,cx+105+pulse*8,cy+105+pulse*8),fill=(251,191,36,28))
    glow=glow.filter(ImageFilter.GaussianBlur(32)); im=Image.alpha_composite(im.convert("RGBA"),glow).convert("RGB"); d=ImageDraw.Draw(im)
    d.ellipse((cx-76,cy-76,cx+76,cy+76),outline=GOLD,width=2)
    d.ellipse((cx-115,cy-35,cx+115,cy+35),outline="#7455a6",width=2)
    d.ellipse((cx+65,cy-7,cx+79,cy+7),fill=GOLD)
    d.text((54,52),"ABHINAV GIRI",font=font(45,True),fill=WHITE)
    d.text((58,112),"IDEAS, BUILT FOR ORBIT.",font=font(20,True),fill=GOLD)
    d.text((58,158),"PustakVerse   ·   Giri Orbit   ·   Giri OS",font=font(19),fill=MUTED)
    d.text((58,267),"BUILD  •  LEARN  •  SHIP",font=font(15,True),fill="#d9cafa")
    frames.append(im)
frames[0].save(OUT/"hero-banner.gif",save_all=True,append_images=frames[1:],duration=130,loop=0,optimize=True)

# About card.
im=base((1200,520)); d=ImageDraw.Draw(im); card(d,(20,20,1180,500)); title(im,"ABOUT — FROM IDEA TO PRODUCTION","A small orbit of projects built with curiosity and care")
projects=[("PUSTAKVERSE","A home for discovering books","https://pustakverse.pages.dev/"),("GIRI ORBIT","A personal digital universe","https://giri-orbit.pages.dev/  ·  giri-orbit"),("GIRI OS","ONE SYSTEM. INFINITE POSSIBILITIES.","https://giri-os.pages.dev/")]
for i,(name,desc,url) in enumerate(projects):
    y=125+i*112; card(d,(48,y,1152,y+88),fill="#100820",radius=12)
    d.ellipse((66,y+28,96,y+58),fill=GOLD); d.text((115,y+12),name,font=font(19,True),fill=WHITE)
    d.text((115,y+40),desc,font=font(14),fill=GOLD if i==2 else MUTED); d.text((115,y+64),url,font=font(12),fill="#c5b5df")
im.save(OUT/"about-id-card.png")

# Data dashboard: clearly labeled illustrative telemetry, avoiding invented live totals.
plt.rcParams.update({"figure.facecolor":BG,"axes.facecolor":PANEL,"text.color":WHITE,"axes.labelcolor":MUTED,"xtick.color":MUTED,"ytick.color":MUTED})
fig=plt.figure(figsize=(14,8),dpi=150); fig.suptitle("GITHUB STATS & TELEMETRY",color=GOLD,fontsize=21,fontweight="bold",x=.08,ha="left",y=.97)
fig.text(.08,.925,"Illustrative visual overview · live GitHub totals are not embedded",color="#b8a9d5",fontsize=10)
for i,(label,val) in enumerate([("PROJECTS","IN MOTION"),("FOCUS","BUILDING"),("RHYTHM","CONSISTENT"),("CURIOSITY","ALWAYS ON")]):
    ax=fig.add_axes([.08+i*.22,.78,.19,.105]); ax.axis("off"); ax.text(.08,.67,label,color="#b8a9d5",fontsize=9,transform=ax.transAxes); ax.text(.08,.18,val,color=GOLD,fontsize=13,fontweight="bold",transform=ax.transAxes)
ax=fig.add_axes([.09,.48,.55,.23]); x=np.arange(12); y=np.array([3,5,4,7,6,9,7,10,8,12,10,13]); ax.plot(x,y,color=GOLD,lw=2,marker="o",ms=3); ax.fill_between(x,y,color=GOLD,alpha=.12); ax.set_title("Contribution trend · illustrative",loc="left",color=WHITE,fontsize=11); ax.grid(alpha=.12)
ax=fig.add_axes([.09,.13,.55,.25]); t=np.linspace(0,1,45); curve=np.cumsum(np.maximum(0,np.sin(t*14)+1.15)); ax.plot(t,curve,color="#a78bfa",lw=2.5); ax.fill_between(t,curve,color="#a78bfa",alpha=.12); ax.set_title("Cumulative activity shape · illustrative",loc="left",color=WHITE,fontsize=11); ax.grid(alpha=.12)
ax=fig.add_axes([.7,.47,.24,.25]); labels=["Python","JavaScript / TypeScript","HTML / CSS","Shell / Linux","C++"]; vals=[30,25,20,15,10]; ax.pie(vals,labels=labels,colors=["#fbbf24","#a78bfa","#7c3aed","#38bdf8","#f472b6"],textprops={"color":WHITE,"fontsize":8},wedgeprops={"width":.42,"edgecolor":BG}); ax.set_title("Core tech · focus mix",color=WHITE,fontsize=11)
ax=fig.add_axes([.7,.13,.24,.25]); labs=["Products","Web","Systems","Learning"]; vals=[38,27,20,15]; ax.barh(labs,vals,color=[GOLD,"#a78bfa","#7c3aed","#38bdf8"]); ax.invert_yaxis(); ax.set_title("Project focus · illustrative",loc="left",color=WHITE,fontsize=11); ax.grid(axis="x",alpha=.12)
fig.savefig(OUT/"github-stats-dashboard.png",dpi=150,bbox_inches="tight",facecolor=BG); plt.close(fig)

# Engineering highlights.
im=base((1200,480)); d=ImageDraw.Draw(im); card(d,(20,20,1180,460)); title(im,"ENGINEERING HIGHLIGHTS","A few principles behind the work")
items=[("01","IDEA → PRODUCT","Turn rough concepts into useful experiences."),("02","BUILD IN PUBLIC","Learn by shipping and iterating."),("03","SYSTEMS THINKING","Connect the details into a coherent whole."),("04","ALWAYS EXPLORING","Follow curiosity across code and design.")]
for i,(n,h,b) in enumerate(items):
    x=48+(i%2)*560; y=125+(i//2)*145; card(d,(x,y,x+520,y+115),fill="#100820",radius=12)
    d.text((x+20,y+18),n,font=font(24,True),fill=GOLD); d.text((x+80,y+18),h,font=font(17,True),fill=WHITE); d.text((x+80,y+54),b,font=font(13),fill=MUTED)
im.save(OUT/"activity-highlights.png")
print("Generated profile visuals in",OUT)
