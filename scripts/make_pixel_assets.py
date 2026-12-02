"""Pixel-art procedural originals for Leon D. Anny GitHub profile.
Install: python -m pip install -r requirements-art.txt
Run: python scripts/make_pixel_assets.py
No generative image models; every pixel shape is deterministic/hand-placed.
"""
from PIL import Image, ImageDraw, ImageFont
from pathlib import Path
import math, random

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'assets'
OUT.mkdir(parents=True,exist_ok=True)
BLACK = '#0D1117'; NIGHT='#111824'; GRAPHITE='#30363D'; DARK='#111824'; GRAY='#6E7681'; SILVER='#B1BAC4'; WHITE='#F0F6FC'; MID='#6E7681'
random.seed(19)

# Every scene is drawn at native low-resolution, then scaled with NEAREST.
def scale(im, factor=2):
    return im.resize((im.width*factor, im.height*factor), Image.Resampling.NEAREST)

def save_gif(name, frames, ms=180, factor=2):
    from PIL import ImageColor
    colors = [ImageColor.getrgb(c) for c in (BLACK, NIGHT, GRAPHITE, GRAY, SILVER, WHITE)]
    palette = Image.new('P', (1, 1))
    palette.putpalette([v for color in (colors * 43)[:256] for v in color])
    result = []
    for frame in frames:
        if frame.mode == 'RGBA':
            background = Image.new('RGBA', frame.size, BLACK)
            frame = Image.alpha_composite(background, frame).convert('RGB')
        result.append(scale(frame.convert('RGB'), factor).quantize(palette=palette, dither=Image.Dither.NONE))
    result[0].save(OUT/name, save_all=True, append_images=result[1:], loop=0,
                   duration=ms, disposal=2, optimize=False)
    print(name, result[0].size, 'frames', len(result))


STARS=[]
for _ in range(58):
    x=random.randint(9,420);y=random.randint(4,68);phase=random.randint(0,11)
    STARS.append((x,y,phase))

def pixel_stars(d, frame, ymin=0, ymax=120):
    for x,y,p in STARS:
        if not (ymin<=y<=ymax):continue
        bright=((frame+p)%12 in (0,1))
        col = SILVER if bright else (GRAY if (x+p)%3==0 else GRAPHITE)
        d.point((x,y),fill=col)
        if bright and (x+y)%4==0:
            d.line((x-1,y,x+1,y),fill=col)
            d.line((x,y-1,x,y+1),fill=col)

def planet(d, x=334, y=44, r=26, offset=0):
    # flat geometric shading, pixelated ring in front / behind
    d.ellipse((x-r-11,y-8+offset,x+r+12,y+11+offset), outline=GRAPHITE,width=1)
    d.ellipse((x-r-8,y-7+offset,x+r+9,y+8+offset),outline=GRAY,width=1)
    d.ellipse((x-r,y-r,x+r,y+r),fill=GRAPHITE, outline=SILVER)
    d.pieslice((x-r+3,y-r+3,x+r-3,y+r-3),90,270,fill=DARK)
    d.arc((x-r+7,y-r+7,x+r-7,y+r-7),50,250,fill=GRAY,width=2)
    # ring foreground as geometric paths
    d.arc((x-r-13,y-10+offset,x+r+14,y+11+offset),10,175,fill=SILVER,width=2)
    d.arc((x-r-14,y-10+offset,x+r+14,y+13+offset),9,170,fill=WHITE,width=1)

def traveler(d, x, y, frame=0, seated=False):
    # neutral original pixel sprite, no copyrighted character likeness
    # straw hat brim and band, cloak, tiny arms / legs
    hat = SILVER; edge=WHITE; shift=1 if frame in (4,5,6) else 0
    if seated:
        d.rectangle((x-7,y-9,x+7,y-8),fill=hat)
        d.rectangle((x-5,y-13,x+5,y-10),fill=WHITE)
        d.rectangle((x-5,y-10,x+5,y-9),fill=GRAPHITE)
        d.rectangle((x-3,y-7,x+3,y+3),fill=MID)
        d.line((x-4,y-1,x-12,y+4),fill=SILVER,width=2)
        d.line((x+3,y+3,x+9,y+4),fill=GRAY,width=2)
    else:
        d.rectangle((x-8,y-14,x+8,y-13),fill=SILVER)
        d.rectangle((x-5,y-19,x+5,y-15),fill=WHITE)
        d.line((x-6,y-15,x+6,y-15),fill=GRAY)
        d.rectangle((x-4,y-12,x+4,y-1),fill=MID)
        d.polygon([(x-4,y-8),(x-14-shift,y+1),(x-6,y+1),(x+5,y+1)],fill=GRAPHITE)
        d.line((x-2,y,x-4,y+9),fill=SILVER,width=2)
        d.line((x+3,y,x+6,y+9),fill=SILVER,width=2)
        d.line((x+4,y-10,x+9,y-5),fill=WHITE,width=1)

def flag(d,x,y,frame):
    d.line((x,y,x,y+39),fill=GRAY,width=2)
    flutter = 1 if frame%6<3 else -1
    d.polygon([(x+1,y+1),(x+22,y+3),(x+20+flutter,y+18),(x+1,y+16)],fill=GRAPHITE,outline=SILVER)
    # stylized mini jolly roger with tiny straw hat: very small Easter egg
    d.ellipse((x+8,y+6,x+14,y+11),fill=WHITE)
    d.point((x+10,y+9),fill=BLACK);d.point((x+12,y+9),fill=BLACK)
    d.line((x+5,y+13,x+17,y+6),fill=WHITE)
    d.line((x+5,y+6,x+17,y+13),fill=WHITE)
    d.line((x+6,y+5,x+16,y+5),fill=SILVER,width=1)

# HERO - 432x116 logical px; intended README width 864px.
frames=[]
for t in range(12):
    im=Image.new('RGB',(432,116),BLACK);d=ImageDraw.Draw(im)
    # Night sky and falling stepped clouds; flat pixel-art palette only
    for j in range(10):
        base=80+j%3*4
        x=(j*49+11)%432
        d.rectangle((x,base,x+32,base+2),fill=DARK)
    pixel_stars(d,t)
    d.ellipse((250,11,257,18),fill=GRAPHITE,outline=GRAY)
    planet(d,337,41,27,0)
    # distant horizon mountains: three shade depths
    d.polygon([(0,102),(42,88),(67,99),(105,77),(147,99),(195,80),(237,101),(273,89),(315,105),(356,86),(406,98),(431,94),(431,115),(0,115)], fill=DARK)
    d.line([(0,102),(42,88),(67,99),(105,77),(147,99),(195,80),(237,101),(273,89),(315,105),(356,86),(406,98)],fill=GRAPHITE,width=1)
    # one primary platform with block edges / cracks
    d.polygon([(7,80),(19,78),(41,82),(52,79),(70,81),(116,79),(168,80),(200,79),(201,84),(192,85),(188,96),(167,101),(148,95),(128,110),(111,102),(78,99),(59,104),(45,95),(23,98),(12,91)],fill=GRAPHITE)
    d.line((7,80,200,80),fill=SILVER,width=2)
    for bx,by in [(35,88),(62,87),(94,92),(140,85),(183,88),(115,103)]:
        d.line((bx,by,bx+7,by),fill=GRAY,width=1)
    # tiny platforms far away
    d.rectangle((409,89,429,91),fill=GRAY);d.rectangle((413,91,427,97),fill=GRAPHITE)
    d.rectangle((220,99,248,101),fill=GRAY);d.rectangle((227,101,243,107),fill=DARK)
    # crystals
    for cx,cy in [(22,79),(67,79),(184,78),(418,89)]:
        d.polygon([(cx,cy),(cx+2,cy-8),(cx+5,cy-2),(cx+4,cy)],fill=SILVER)
    flag(d,42,40,t)
    traveler(d,155,66,t)
    # subdued horizon light
    d.line((242,89,260,89), fill=GRAY)
    frames.append(im)
save_gif('01_hero_monocromo.gif',frames,ms=190)

# Optional slim divider, flattened onto the same space background.
frames=[]
for t in range(16):
    im=Image.new('RGBA',(420,22),(0,0,0,0));d=ImageDraw.Draw(im)
    d.line((12,11,171,11),fill=(110,118,129,180));d.line((250,11,408,11),fill=(110,118,129,180))
    for p in [(30,8),(92,13),(156,9),(267,13),(335,8),(395,13)]:
        d.point(p,fill=(177,186,196,180))
    d.ellipse((196,4,224,18),outline=(110,118,129,255))
    d.ellipse((204,7,215,17),fill=(48,54,61,255),outline=(177,186,196,255))
    d.arc((197,5,224,17),8,178,fill=(240,246,252,255),width=1)
    # shooting star slides gently across 30 px; no bright flash
    px=169 + (t%16)*4
    d.line((px-6,5,px,5), fill=(110,118,129,180))
    d.point((px,5), fill=(240,246,252,255))
    frames.append(im)
save_gif('02_divisor_orbita.gif', frames,ms=160)

# footer - quiet stargazing, only 2-3 subtle twinkling animations.
frames=[]
for t in range(12):
    im=Image.new('RGB',(432,92),BLACK);d=ImageDraw.Draw(im)
    for i,(x,y) in enumerate([(19,13),(37,31),(99,17),(152,11),(198,28),(260,9),(299,23),(387,12),(422,31)]):
        col=WHITE if (t+i*3)%12 in (0,1) else GRAY
        d.point((x,y),fill=col)
        if col==WHITE: d.line((x-1,y,x+1,y), fill=SILVER)
    planet(d,350,34,24,0)
    d.polygon([(0,77),(64,69),(102,73),(131,64),(188,77),(221,68),(271,78),(328,70),(381,74),(432,63),(432,92),(0,92)], fill=DARK)
    # cliff on left with stargazer + small lantern
    d.polygon([(0,63),(32,63),(69,65),(103,62),(117,69),(126,92),(0,92)], fill=GRAPHITE)
    d.line((0,63,105,63),fill=SILVER,width=2)
    traveler(d,67,57,t,seated=True)
    # lamp / glow: sparse pulsing fixed pixel rings
    d.rectangle((27,54,32,60),fill=WHITE if t%6<3 else SILVER)
    d.line((29,51,29,53),fill=GRAY)
    d.point((22,58),fill=GRAY);d.point((37,58),fill=GRAY)
    frames.append(im)
save_gif('04_footer_explorador.gif',frames,ms=180)

# Tiny original fan nod, optional only; not to overwhelm.
im=Image.new('RGBA',(32,22),(0,0,0,0));d=ImageDraw.Draw(im)
d.ellipse((8,6,23,15),fill=(177,186,196),outline=(240,246,252))
d.rectangle((12,4,20,9),fill=(240,246,252))
d.rectangle((12,8,20,10),fill=(48,54,61))
d.line((5,13,26,13),fill=(240,246,252),width=2)
scale(im,3).save(OUT/'05_sombrero_pixel.png')
print('Done!')
