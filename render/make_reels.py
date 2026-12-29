#!/usr/bin/env python3
"""Animated reels with recorded stand-up performances or offline Piper narration."""
from functools import lru_cache
import argparse, asyncio, json, math, os, subprocess, sys, textwrap
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".bin", "pylib"))
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FFMPEG = os.path.join(ROOT, ".bin", "ffmpeg")
FFPROBE = os.path.join(ROOT, ".bin", "ffprobe")
FONT_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FONT_R = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
W, H, FPS = 1080, 1920, 30

# ---------- fonts / text ----------
@lru_cache(maxsize=96)
def font(sz, bold=True):
    return ImageFont.truetype(FONT_B if bold else FONT_R, sz)

def wrap(draw, text, fnt, maxw):
    words, lines, cur = text.split(), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if draw.textlength(t, font=fnt) <= maxw or not cur:
            cur = t
        else:
            lines.append(cur); cur = w
    if cur: lines.append(cur)
    return lines

def fit_font(text, maxw, start, minsz=36):
    sz = start
    d = ImageDraw.Draw(Image.new("RGB", (10, 10)))
    while sz > minsz:
        f = font(sz)
        if all(d.textlength(l, font=f) <= maxw for l in wrap(d, text, f, maxw)):
            return f
        sz -= 6
    return font(minsz)

def card_image(text, maxw=920):
    f = fit_font(text, maxw - 70, 66)
    tmp = ImageDraw.Draw(Image.new("RGB", (10, 10)))
    lines = wrap(tmp, text, f, maxw - 70)
    lh = 78
    img = Image.new("RGBA", (maxw, 60 + lh * len(lines) + 30), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([4, 4, maxw - 4, img.height - 4], radius=34, fill=(17, 24, 39, 242), outline=(255, 255, 255, 255), width=5)
    y = 38
    for l in lines:
        d.text((maxw / 2, y), l, font=f, fill=(255, 255, 255, 255), anchor="ma")
        y += lh
    return img

def stage_caption(text, accent):
    """One phrase at a time above the stage, with a contrasting punchline."""
    canvas = Image.new("RGBA", (W, 300))
    d = ImageDraw.Draw(canvas)
    words = text.split()
    for size in range(92, 43, -2):
        f = font(size)
        if d.textlength(text, font=f) <= 874:
            rows = [text]
            break
        splits = [(" ".join(words[:i]), " ".join(words[i:])) for i in range(1, len(words))]
        rows = min(splits, key=lambda pair: max(d.textlength(w, font=f) for w in pair))
        if all(d.textlength(w, font=f) <= 874 for w in rows):
            break
    for i, row in enumerate(rows):
        y = 150 + (i - (len(rows)-1)/2) * size * 1.19
        color = "#ffda56" if accent else "#fffaf2"
        d.text((W//2, y+7), row, anchor="mm", font=f, fill="#1e1017", stroke_width=9, stroke_fill="#1e1017")
        d.text((W//2, y), row, anchor="mm", font=f, fill=color, stroke_width=7, stroke_fill="#1e1017")
    return canvas

def caption_image(text):
    f = fit_font(text, 960, 46, 34)
    tmp = ImageDraw.Draw(Image.new("RGB", (10, 10)))
    lines = wrap(tmp, text, f, 940)
    lh = 58
    img = Image.new("RGBA", (1000, 44 + lh * len(lines) + 26), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([4, 4, 996, img.height - 4], radius=26, fill=(0, 0, 0, 205))
    y = 26
    for l in lines:
        d.text((W / 2 - 40, y), l, font=f, fill=(255, 255, 255, 255), anchor="ma")
        y += lh
    return img

# ---------- character ----------
def P(cx, cy, s, x, y, facing=1):
    return (cx + x * s * facing, cy + y * s)

def draw_character(img, cx, by, s=1.0, outfit="hoodie", pose="wave", expr="smirk", t=0.0, facing=1, talking=True):
    """Stick man, feet at (cx,by). Outfits: hoodie | formal | boss | hr | batman(=hoodie+mask/cape)."""
    d = ImageDraw.Draw(img, "RGBA")
    bob = abs(math.sin(t * 3.2)) * 10 * s if pose not in ("sleep",) else 0
    by -= bob
    def pt(x, y): return P(cx, by, s, x, y, facing)
    lw = max(4, int(15 * s))
    # legs (jeans for hoodie, trousers formal)
    leg_c = (37, 99, 235, 255) if outfit == "hoodie" else (17, 24, 39, 255)
    walk = math.sin(t * 6) * 26 if pose == "walk" else 0
    feet = [(-58 - walk, -8), (58 + walk, -8)] if pose == "walk" else [(-58, -6), (58, -6)]
    for fx, fy in feet:
        d.line([pt(fx * 0.45, -205), pt(fx, fy)], fill=leg_c, width=int(24 * s))
        ex, ey = pt(fx, fy)
        d.ellipse([ex - 30 * s, ey - 12 * s, ex + 38 * s, ey + 16 * s], fill=(17, 24, 39, 255))
    # cape behind (batman)
    if outfit == "batman":
        cape = [pt(x, y) for x, y in [(-95, -455), (95, -455), (150, -120), (70, -160), (0, -110), (-70, -160), (-150, -120)]]
        d.polygon(cape, fill=(17, 24, 39, 255))
    # torso
    torso = [pt(x, y) for x, y in [(-72, -442), (72, -442), (60, -208), (-60, -208)]]
    if outfit in ("hoodie", "batman"):
        if outfit == "hoodie":  # hood behind neck
            hx, hy = pt(0, -452)
            d.ellipse([hx - 62 * s, hy - 34 * s, hx + 62 * s, hy + 36 * s], fill=(217, 119, 6, 255), outline=(0, 0, 0, 255), width=max(3, int(5 * s)))
        d.polygon(torso, fill=(245, 158, 11, 255) if outfit == "hoodie" else (31, 41, 55, 255), outline=(0, 0, 0, 255), width=max(3, int(6 * s)))
        # pocket + drawstrings
        pk = [pt(x, y) for x, y in [(-38, -215), (38, -215), (28, -268), (-28, -268)]]
        d.polygon(pk, outline=(0, 0, 0, 255), width=max(3, int(5 * s)))
        for dx in (-14, 14):
            x1, y1 = pt(dx, -428); x2, y2 = pt(dx * 1.3, -385)
            d.line([x1, y1, x2, y2], fill=(255, 255, 255, 255), width=max(3, int(6 * s)))
    elif outfit == "formal":
        d.polygon(torso, fill=(30, 58, 95, 255), outline=(0, 0, 0, 255), width=max(3, int(6 * s)))
        sh = [pt(x, y) for x, y in [(-30, -438), (30, -438), (0, -295)]]
        d.polygon(sh, fill=(255, 255, 255, 255))
        tie = [pt(x, y) for x, y in [(-11, -432), (11, -432), (8, -335), (0, -312), (-8, -335)]]
        d.polygon(tie, fill=(220, 38, 38, 255))
    elif outfit == "boss":
        d.polygon(torso, fill=(107, 114, 128, 255), outline=(0, 0, 0, 255), width=max(3, int(6 * s)))
        sh = [pt(x, y) for x, y in [(-28, -438), (28, -438), (0, -320)]]
        d.polygon(sh, fill=(255, 255, 255, 255))
        tie = [pt(x, y) for x, y in [(-10, -430), (10, -430), (16, -300), (2, -285), (-14, -305)]]
        d.polygon(tie, fill=(17, 24, 39, 255))
    elif outfit == "hr":
        d.polygon(torso, fill=(15, 118, 110, 255), outline=(0, 0, 0, 255), width=max(3, int(6 * s)))
        sh = [pt(x, y) for x, y in [(-26, -438), (26, -438), (0, -330)]]
        d.polygon(sh, fill=(255, 255, 255, 255))
    # arms
    sleeve = {"hoodie": (245, 158, 11, 255), "batman": (31, 41, 55, 255), "formal": (30, 58, 95, 255), "boss": (107, 114, 128, 255), "hr": (15, 118, 110, 255)}[outfit]
    wv = math.sin(t * 9) * 16
    poses = {
        "wave":    ((-112, -258), (152, -548 + wv)),
        "point":   ((-112, -258), (196, -392)),
        "shrug":   ((-150, -322), (150, -322)),
        "present": ((-185, -300), (185, -300)),
        "plead":   ((-118, -330), (118, -330)),
        "pocket":  ((-122, -262), (34, -242)),
        "hips":    ((-82, -228), (82, -228)),
        "sleep":   ((-104, -238), (104, -238)),
        "think":   ((-112, -258), (26, -452)),
        "walk":    ((-112 + math.sin(t * 6) * 22, -258), (112 - math.sin(t * 6) * 22, -258)),
        "down":    ((-108, -252), (108, -252)),
        "carry":   ((-70, -300), (70, -300)),
    }
    elbows = {"wave": ((-122, -392), (128, -478)), "point": ((-122, -392), (132, -402)),
              "shrug": ((-124, -388), (124, -388)), "present": ((-128, -372), (128, -372)),
              "plead": ((-126, -372), (126, -372)), "pocket": ((-122, -392), (104, -330)),
              "hips": ((-138, -348), (138, -348)), "sleep": ((-116, -330), (116, -330)),
              "think": ((-122, -392), (128, -342)), "walk": ((-120, -350), (120, -350)),
              "down": ((-118, -348), (118, -348)), "carry": ((-118, -372), (118, -372))}
    hands = poses.get(pose, poses["down"]); elbs = elbows.get(pose, elbows["down"])
    if pose == "plead":
        hands = ((-24, -318), (24, -318))
    if pose == "carry":
        d.rounded_rectangle([pt(-88, -360), pt(88, -240)], radius=32,
                            fill="#eff6ff", outline="#1e293b", width=7)
        d.rounded_rectangle([pt(-75, -347), pt(75, -253)], radius=24,
                            outline="#93c5fd", width=4)
    for (sx, sy), (ex, ey), (hx, hy) in [((-68, -418), elbs[0], hands[0]), ((68, -418), elbs[1], hands[1])]:
        d.line([pt(sx, sy), pt(ex, ey), pt(hx, hy)], fill=sleeve, width=int(23 * s), joint="curve")
        hx2, hy2 = pt(hx, hy)
        d.ellipse([hx2 - 15 * s, hy2 - 15 * s, hx2 + 15 * s, hy2 + 15 * s], fill=(17, 24, 39, 255))
    # neck connector (head sits on torso, no floating gap)
    (ax1, ay1), (ax2, ay2) = pt(-16, -470), pt(16, -428)
    d.rectangle([min(ax1, ax2), min(ay1, ay2), max(ax1, ax2), max(ay1, ay2)], fill=(255, 255, 255, 255), outline=(0, 0, 0, 255), width=max(2, int(4 * s)))
    # head
    tilt = 14 * s if pose == "sleep" else 0
    hcx, hcy = pt(tilt * 0.4, -528 + (10 * s if pose == "sleep" else 0))
    r = 80 * s
    d.ellipse([hcx - r, hcy - r, hcx + r, hcy + r], fill=(255, 255, 255, 255), outline=(0, 0, 0, 255), width=max(3, int(6 * s)))
    # hair (the signature cool spiky swoop) / variants
    if outfit == "hr":
        d.pieslice([hcx - r, hcy - r, hcx + r, hcy + r * 0.35], 180, 360, fill=(55, 65, 81, 255))
        d.ellipse([hcx + r * 0.55, hcy - r * 1.25, hcx + r * 1.05, hcy - r * 0.75], fill=(55, 65, 81, 255), outline=(0, 0, 0, 255), width=4)
    elif outfit == "boss":
        for sgn in (-1, 1):
            d.ellipse([hcx + sgn * r * 0.88 - r * 0.10, hcy - r * 0.52, hcx + sgn * r * 0.88 + r * 0.10, hcy - r * 0.30], fill=(209, 213, 219, 255))
    else:
        spikes = [(-1.0, -0.20), (-0.88, -0.78), (-0.55, -0.52), (-0.38, -1.02), (-0.08, -0.60), (0.14, -1.10), (0.38, -0.62), (0.62, -1.22), (0.88, -0.72), (1.0, -0.30), (0.55, -0.38), (0.18, -0.52), (-0.18, -0.36), (-0.52, -0.48), (-0.80, -0.28)]
        poly = [(hcx + x * r, hcy + y * r) for x, y in spikes]
        d.polygon(poly, fill=(17, 24, 39, 255))
    # face
    ey = hcy - 6 * s
    if outfit == "batman":
        mask = [(hcx - r * 1.0, hcy - r * 0.42), (hcx - r * 0.72, hcy - r * 1.25), (hcx - r * 0.42, hcy - r * 0.55), (hcx, hcy - r * 0.62), (hcx + r * 0.42, hcy - r * 0.55), (hcx + r * 0.72, hcy - r * 1.25), (hcx + r * 1.0, hcy - r * 0.42), (hcx + r * 0.55, hcy - r * 0.05), (hcx - r * 0.55, hcy - r * 0.05)]
        d.polygon(mask, fill=(17, 24, 39, 255))
        for sgn in (-1, 1):
            ex = hcx + sgn * r * 0.38
            d.ellipse([ex - r * 0.17, ey - r * 0.10, ex + r * 0.17, ey + r * 0.07], fill=(255, 255, 255, 255))
    elif pose == "sleep" or expr == "sleepy":
        for sgn in (-1, 1):
            ex = hcx + sgn * r * 0.36
            d.arc([ex - r * 0.15, ey - r * 0.10, ex + r * 0.15, ey + r * 0.14], 15, 165, fill=(0, 0, 0, 255), width=max(3, int(5 * s)))
    else:
        blink = (t % 3.1) < 0.12
        for sgn in (-1, 1):
            ex = hcx + sgn * r * 0.36
            if blink:
                d.line([ex - r * 0.14, ey, ex + r * 0.14, ey], fill=(0, 0, 0, 255), width=max(3, int(5 * s)))
            else:
                d.ellipse([ex - r * 0.07, ey - r * 0.10, ex + r * 0.07, ey + r * 0.08], fill=(0, 0, 0, 255))
        if outfit == "hr":  # glasses
            for sgn in (-1, 1):
                ex = hcx + sgn * r * 0.36
                d.ellipse([ex - r * 0.20, ey - r * 0.20, ex + r * 0.20, ey + r * 0.16], outline=(0, 0, 0, 255), width=max(3, int(4 * s)))
        # brows
        for sgn in (-1, 1):
            ex = hcx + sgn * r * 0.36
            if expr == "angry":
                d.line([ex - sgn * r * 0.18, ey - r * 0.30, ex + sgn * r * 0.18, ey - r * 0.16], fill=(0, 0, 0, 255), width=max(3, int(6 * s)))
            elif expr == "shock":
                d.arc([ex - r * 0.16, ey - r * 0.42, ex + r * 0.16, ey - r * 0.14], 200, 340, fill=(0, 0, 0, 255), width=max(3, int(5 * s)))
            else:
                d.arc([ex - r * 0.16, ey - r * 0.38, ex + r * 0.16, ey - r * 0.12], 200, 340, fill=(0, 0, 0, 255), width=max(3, int(5 * s)))
    # mouth
    my = hcy + r * 0.38
    if talking is not True and talking > 0:
        o = (0.04 + 0.19 * talking) * r
        width = r * (0.13 if expr == "shock" else 0.2)
        d.ellipse([hcx-width, my-o*.4, hcx+width, my+o*.6], fill=(120,20,20), outline="black", width=3)
    elif expr == "shock" and talking:
        d.ellipse([hcx - r * 0.14, my - r * 0.06, hcx + r * 0.14, my + r * 0.22], fill=(0, 0, 0, 255))
    elif talking and expr in ("smirk", "happy", "angry", "serious"):
        o = (abs(math.sin(t * 11)) * 0.10 + 0.02) * r
        d.ellipse([hcx - r * 0.19, my - o * 0.35, hcx + r * 0.19, my + o * 0.65], fill=(120, 20, 20, 255), outline=(0, 0, 0, 255), width=3)
    elif expr == "smirk":
        d.arc([hcx - r * 0.28, my - r * 0.18, hcx + r * 0.42, my + r * 0.22], 20, 150, fill=(0, 0, 0, 255), width=max(3, int(6 * s)))
    elif expr == "happy":
        d.arc([hcx - r * 0.34, my - r * 0.22, hcx + r * 0.34, my + r * 0.30], 15, 165, fill=(0, 0, 0, 255), width=max(3, int(6 * s)))
    elif expr == "angry":
        d.line([hcx - r * 0.22, my + r * 0.08, hcx + r * 0.22, my + r * 0.08], fill=(0, 0, 0, 255), width=max(3, int(6 * s)))
    else:  # sleepy / serious flat
        d.line([hcx - r * 0.16, my + r * 0.05, hcx + r * 0.16, my + r * 0.05], fill=(0, 0, 0, 255), width=max(3, int(5 * s)))
    if outfit == "boss":  # mustache
        d.arc([hcx - r * 0.34, my - r * 0.30, hcx + r * 0.34, my + r * 0.02], 0, 180, fill=(0, 0, 0, 255), width=max(3, int(8 * s)))

# ---------- props ----------
def box(d, x, y, w, h, label, fill=(255, 255, 255), outline=(17, 24, 39), tc=(17, 24, 39), fs=38, sub=None):
    d.rounded_rectangle([x, y, x + w, y + h], radius=18, fill=fill, outline=outline, width=6)
    sz = fs
    while sz > 16 and d.textlength(label, font=font(sz)) > w - 24:
        sz -= 2
    f = font(sz)
    d.text((x + w / 2, y + h / 2 - (16 if sub else 0)), label, font=f, fill=tc, anchor="mm")
    if sub:
        d.text((x + w / 2, y + h / 2 + 34), sub, font=font(28), fill=tc, anchor="mm")

def db_cylinder(d, cx, cy, w=210, h=170, label="DATABASE", fill=(191, 219, 254), pulse=0):
    d.rounded_rectangle([cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2], radius=14, fill=fill, outline=(17, 24, 39), width=6)
    d.ellipse([cx - w / 2, cy - h / 2 - 26, cx + w / 2, cy - h / 2 + 26], fill=(219, 234, 254), outline=(17, 24, 39), width=6)
    for i in (0.3, 0.55, 0.8):
        d.line([cx - w / 2 + 16, cy - h / 2 + h * i, cx + w / 2 - 16, cy - h / 2 + h * i], fill=(59, 130, 246), width=7)
    d.text((cx, cy + h / 2 + 34), label, font=font(30), fill=(17, 24, 39), anchor="ma")

def server_box(d, cx, cy, w=190, h=120, label=None, fill=(254, 240, 138)):
    d.rounded_rectangle([cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2], radius=14, fill=fill, outline=(17, 24, 39), width=6)
    for i in range(3):
        yy = cy - h / 2 + 26 + i * 32
        d.line([cx - w / 2 + 18, yy, cx + w / 2 - 46, yy], fill=(107, 114, 128), width=7)
        d.ellipse([cx + w / 2 - 36, yy - 8, cx + w / 2 - 20, yy + 8], fill=(34, 197, 94), outline=(17, 24, 39), width=3)
    if label:
        d.text((cx, cy + h / 2 + 30), label, font=font(28), fill=(17, 24, 39), anchor="ma")

def arrow(d, p1, p2, color=(220, 38, 38), width=10):
    d.line([p1, p2], fill=color, width=width)
    ang = math.atan2(p2[1] - p1[1], p2[0] - p1[0])
    for da in (2.65, -2.65):
        ex = p2[0] + 34 * math.cos(ang + da); ey = p2[1] + 34 * math.sin(ang + da)
        d.line([p2, (ex, ey)], fill=color, width=width)

def envelope(d, cx, cy, label, t=0, color=(254, 240, 138)):
    w, h = 280, 150
    d.rounded_rectangle([cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2], radius=12, fill=color, outline=(17, 24, 39), width=6)
    d.polygon([(cx - w / 2, cy - h / 2), (cx + w / 2, cy - h / 2), (cx, cy + 6)], outline=(17, 24, 39), width=5)
    d.text((cx, cy + h / 2 - 34), label, font=fit_font(label, w - 20, 34, 22), fill=(220, 38, 38), anchor="mm")

def clock_face(d, cx, cy, r, hh, mm, label=None):
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(255, 255, 255, 255), outline=(17, 24, 39), width=10)
    for a in range(0, 360, 30):
        rad = math.radians(a)
        d.line([cx + (r - 18) * math.sin(rad), cy - (r - 18) * math.cos(rad), cx + (r - 6) * math.sin(rad), cy - (r - 6) * math.cos(rad)], fill=(17, 24, 39), width=5)
    ha = math.radians(((hh % 12) + mm / 60) * 30); ma = math.radians(mm * 6)
    d.line([cx, cy, cx + (r * 0.5) * math.sin(ha), cy - (r * 0.5) * math.cos(ha)], fill=(17, 24, 39), width=13)
    d.line([cx, cy, cx + (r * 0.72) * math.sin(ma), cy - (r * 0.72) * math.cos(ma)], fill=(220, 38, 38), width=9)
    if label:
        d.text((cx, cy + r + 26), label, font=font(44), fill=(17, 24, 39), anchor="ma")

def gradient(top, bottom):
    img = Image.new("RGB", (W, H))
    d = ImageDraw.Draw(img)
    for y in range(H):
        k = y / H
        c = tuple(int(top[i] + (bottom[i] - top[i]) * k) for i in range(3))
        d.line([(0, y), (W, y)], fill=c)
    return img

# ---------- reel definitions ----------
# beat: (card, outfit, pose, expr, scene, (cx,by,scale,facing) or list of char tuples, extra)
import sys as _sys
_sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from reel_defs import build_reels
REELS = build_reels(gradient)

def smoothstep(k):
    k = max(0.0, min(1.0, k))
    return k * k * (3 - 2 * k)

def draw_stage(d, t):
    """Proper standup set: brick wall, red curtains, spotlights, wooden stage floor."""
    # brick wall
    d.rectangle([0, 105, W, 1380], fill=(134, 42, 28, 255))
    for yy in range(150, 1380, 68):
        d.line([0, yy, W, yy], fill=(92, 26, 18, 255), width=4)
        off = 60 if (yy // 68) % 2 else 0
        for xx in range(off, W, 120):
            d.line([xx, yy, xx, yy + 68], fill=(92, 26, 18, 255), width=4)
    # spotlight cones + pool
    d.polygon([(230, 90), (390, 90), (720, 1380), (360, 1380)], fill=(255, 242, 180, 40))
    d.polygon([(690, 90), (850, 90), (720, 1380), (360, 1380)], fill=(255, 242, 180, 40))
    d.ellipse([170, 1325, 910, 1475], fill=(255, 238, 180, 42))
    # curtains (sides + valance with scallops)
    for x0 in (0, W - 120):
        d.rectangle([x0, 0, x0 + 120, 1380], fill=(153, 27, 27, 255))
        for fx in range(x0 + 14, x0 + 120, 26):
            d.line([fx, 0, fx, 1380], fill=(110, 18, 18, 255), width=9)
            d.line([fx + 8, 0, fx + 8, 1380], fill=(185, 45, 45, 255), width=5)
    d.rectangle([0, 0, W, 100], fill=(153, 27, 27, 255))
    for fx in range(30, W, 90):
        d.ellipse([fx - 45, 62, fx + 45, 152], fill=(153, 27, 27, 255))
    for fx in range(30, W, 90):
        d.arc([fx - 45, 62, fx + 45, 152], 0, 180, fill=(110, 18, 18, 255), width=6)
    # wooden stage floor
    d.rectangle([0, 1380, W, 1565], fill=(146, 90, 32, 255))
    for yy in (1432, 1484, 1536):
        d.line([0, yy, W, yy], fill=(110, 64, 20, 255), width=5)
    for xx in range(70, W, 170):
        d.line([xx, 1380, xx, 1565], fill=(110, 64, 20, 255), width=4)
    d.rectangle([0, 1380, W, 1398], fill=(245, 178, 80, 255))

def draw_mic(d):
    d.line([672, 1560, 672, 1035], fill=(31, 41, 55, 255), width=11)
    d.ellipse([622, 1542, 722, 1572], fill=(31, 41, 55, 255))
    d.line([672, 1035, 698, 995], fill=(31, 41, 55, 255), width=11)
    d.ellipse([664, 932, 736, 1022], fill=(55, 65, 81, 255), outline=(17, 24, 39, 255), width=6)
    for dx, dy in [(688, 962), (712, 962), (700, 982), (688, 1000), (712, 1000)]:
        d.ellipse([dx - 5, dy - 5, dx + 5, dy + 5], fill=(148, 163, 184, 255))

def draw_audience(d, t):
    """Two rows of bobbing audience silhouettes in the foreground."""
    skins = [(242, 201, 160), (214, 169, 124), (172, 124, 84), (120, 84, 56)]
    cloth = [(37, 99, 235), (220, 38, 38), (22, 163, 74), (0, 0, 0), (147, 51, 234), (234, 179, 8)]
    for row, (ybase, r, dark) in enumerate([(1528, 40, 1.0), (1652, 47, 0.62)]):
        xs = list(range(20, W, 102)) if row == 0 else list(range(60, W, 108))
        for i, cx in enumerate(xs):
            bob = math.sin(t * 2.3 + i * 1.7 + row) * 5
            cy = ybase + bob
            cc = tuple(int(c * dark) for c in cloth[(i + row) % len(cloth)])
            d.ellipse([cx - r * 1.35, cy + r * 0.45, cx + r * 1.35, cy + r * 1.9], fill=cc + (255,))
            sk = tuple(int(c * dark) for c in skins[(i * 2 + row) % len(skins)])
            d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=sk + (255,))
            if i % 3 != 2:  # hair cap
                d.pieslice([cx - r, cy - r, cx + r, cy + r * 0.30], 180, 360, fill=(35, 24, 18, 255) if dark > 0.8 else (22, 16, 14, 255))

def draw_scene(img, reel, beat, t, local, local_sec=0.0, prev_main=None, laughing=False, speech=None, guest=False, bills=3):
    d = ImageDraw.Draw(img, "RGBA")
    card, outfit, pose, expr, scene, chars = beat
    is_stage = isinstance(reel, str) and reel[:2] in ("03", "04")
    if not is_stage:
        # floor
        d.rectangle([0, 1380, W, H], fill=(0, 0, 0, 28))
        d.line([0, 1380, W, 1380], fill=(0, 0, 0, 255), width=4)
    # (bossquote: the top card carries the quote; no empty bubble)
    if scene == "diag1":
        box(d, 430, 760, 260, 130, "USER", fill=(254, 240, 138), fs=44)
        db_cylinder(d, 840, 830, label="DATABASE")
        arrow(d, (690, 825), (720, 825))
    elif scene == "diag2":
        box(d, 400, 760, 240, 130, "USER", fill=(254, 240, 138), fs=44)
        db_cylinder(d, 870, 830, label="DATABASE", fill=(254, 202, 202))
        arrow(d, (640, 825), (755, 825), color=(220, 38, 38), width=16)
        n = int(1 + local * 3)
        for i in range(min(n, 4)):
            arrow(d, (640, 785 + i * 26), (750, 785 + i * 26), color=(220, 38, 38), width=8)
        d.text((640, 1140), "x10,000", font=font(84), fill=(220, 38, 38), anchor="mm")
    elif scene in ("diag3", "diag4", "diag5"):
        box(d, 400, 790, 230, 120, "USER", fill=(254, 240, 138), fs=42)
        glow = (34 + int(20 * math.sin(t * 6)), 197, 94)
        box(d, 680, 775, 250, 150, "REDIS", fill=(220, 252, 231), outline=glow, fs=52, sub="RAM")
        db_cylinder(d, 850, 1070, w=200, h=150, label="DATABASE", fill=(219, 234, 254) if scene != "diag5" else (254, 226, 226))
        arrow(d, (630, 850), (675, 850), color=(22, 163, 74))
        if scene == "diag4":
            arrow(d, (800, 925), (835, 985), color=(59, 130, 246))
            d.text((700, 1120), "MISS ONLY", font=font(36), fill=(37, 99, 235), anchor="mm")
        if scene == "diag5":
            # responses flow Redis -> USER, database crossed out (skipped)
            for wave in range(3):
                p = (local * 1.4 + wave * 0.33) % 1.0
                x = 675 - int(p * 45); y = 880 + wave * 18
                arrow(d, (x + 26, y), (x, y), color=(22, 163, 74), width=8)
            for (x1, y1, x2, y2) in [(795, 1015, 905, 1125), (905, 1015, 795, 1125)]:
                d.line([x1, y1, x2, y2], fill=(220, 38, 38), width=14)
            d.text((820, 1260), "9,999 SKIP DISK", font=font(38), fill=(22, 163, 74), anchor="mm")
    elif scene == "scale1":
        server_box(d, 700, 850, 300, 190, label="1 SERVER")
        d.text((700, 1060), "MONDAY: FINE", font=font(46), fill=(22, 163, 74), anchor="mm")
    elif scene == "scale2":
        sh = math.sin(t * 30) * 8
        server_box(d, 700 + sh, 850, 300, 190, label="1 SERVER", fill=(254, 202, 202))
        d.text((700, 1080), "100x TRAFFIC!", font=font(72), fill=(220, 38, 38), anchor="mm")
    elif scene == "scale3":
        box(d, 430, 560, 420, 110, "LOAD BALANCER", fill=(219, 234, 254), fs=36)
        for i in range(10):
            cx = 475 + (i % 5) * 132; cy = 800 + (i // 5) * 170
            server_box(d, cx, cy, 118, 92)
            if i < 5:
                arrow(d, (580 + (i % 5) * 24 - 48, 670), (cx, cy - 52), color=(37, 99, 235), width=6)
    elif scene == "scale4":
        box(d, 430, 560, 420, 110, "LOAD BALANCER", fill=(219, 234, 254), fs=36)
        for i in range(10):
            cx = 475 + (i % 5) * 132; cy = 800 + (i // 5) * 170
            server_box(d, cx, cy, 118, 92)
        db_cylinder(d, 640, 1240, w=250, h=180, label="1 DATABASE", fill=(254, 202, 202))
        for i in range(5):
            cx = 475 + i * 132
            arrow(d, (cx, 1030), (615 + i * 12, 1150), color=(220, 38, 38), width=6)
        d.text((640, 1440), "BOTTLENECK", font=font(52), fill=(220, 38, 38), anchor="mm")
    elif scene == "scale5":
        box(d, 430, 560, 420, 110, "LOAD BALANCER", fill=(219, 234, 254), fs=36)
        for i in range(5):
            cx = 475 + i * 132; cy = 800
            server_box(d, cx, cy, 118, 92)
            arrow(d, (580 + i * 24 - 48, 670), (cx, cy - 52), color=(37, 99, 235), width=6)
        for i in range(5):
            cx = 475 + i * 132
            db_cylinder(d, cx, 1120, w=118, h=150, label=f"R{i+1}", fill=(220, 252, 231))
            arrow(d, (cx, 855), (cx, 1035), color=(22, 163, 74), width=6)
        d.text((640, 1268), "5 READ REPLICAS", font=font(34), fill=(22, 163, 74), anchor="mm")
        db_cylinder(d, 640, 1370, w=240, h=120, label="ORIGINAL (WRITES)", fill=(254, 240, 138))
    elif scene == "bills":
        for i, lab in enumerate(["ELECTRICITY", "WATER", "INTERNET"]):
            cx = 240 + i * 300; cy = 590 + abs(math.sin(t * 4 + i)) * -36 + (0 if i != 1 else -46)
            envelope(d, cx, cy, lab, t)
    elif scene == "billschase":
        pass  # envelopes drawn once, in front of the character, after the character pass
    elif scene == "door":
        # door at right + clock, character walks right during beat
        d.rounded_rectangle([790, 640, 990, 1380], radius=14, fill=(180, 83, 9, 255), outline=(17, 24, 39), width=8)
        d.ellipse([940, 1000, 975, 1035], fill=(254, 240, 138), outline=(17, 24, 39), width=5)
        if card == "9:05 AM!":
            clock_face(d, 230, 760, 120, 9, 5, label="9:05")
    elif scene in ("warning", "apply"):
        warning = scene == "warning"
        d.rounded_rectangle([518, 600, 982, 935], radius=20, fill="white", outline="#111827", width=8)
        d.text((750, 665), "HR" if warning else "JOB APPLICATION", font=font(39), anchor="mm", fill="#111827")
        d.line((552, 718, 945, 718), width=5, fill="#94a3b8")
        for i, label in enumerate(("WRITTEN", "WARNING") if warning else ("PROFESSIONAL", "SLEEPER")):
            d.text((750, 780+72*i), label, font=font(48), anchor="mm", fill="#b91c1c" if warning else "#1d4ed8")
    elif scene == "schoolzone":
        pts = []
        for k in range(5):
            a = math.radians(-90 + k * 72)
            pts.append((880 + 165 * math.cos(a), 840 + 165 * math.sin(a)))
        d.polygon(pts, fill=(250, 204, 21, 255), outline=(17, 24, 39), width=8)
        d.text((880, 800), "SCHOOL", font=font(44), anchor="mm", fill=(17, 24, 39))
        d.text((880, 855), "ZONE", font=font(44), anchor="mm", fill=(17, 24, 39))
        d.text((880, 912), "DRIVE SLOWLY", font=font(25), anchor="mm", fill=(17, 24, 39))
        d.rectangle([865, 1000, 895, 1380], fill=(75, 85, 99, 255))
    elif scene == "alarm":
        ax = 830 + int(math.sin(t * 14) * 14); ay = 720 + int(math.sin(t * 9) * 10)
        clock_face(d, ax, ay, 110, 7, 0, label="7:00")
        d.text((540, 1080), "SNOOZE x5", font=font(56), fill=(220, 38, 38), anchor="mm")
    elif scene == "car":
        # ground car sliding slowly
        cx = 540 + int(math.sin(min(local, 1) * math.pi * 0.5) * 40)
        d.rounded_rectangle([cx - 380, 1240, cx + 380, 1400], radius=60, fill=(220, 38, 38, 255), outline=(17, 24, 39), width=8)
        d.rounded_rectangle([cx - 240, 1080, cx + 180, 1260], radius=50, fill=(191, 219, 254, 255), outline=(17, 24, 39), width=8)
        for wx in (-240, 240):
            d.ellipse([cx + wx - 62, 1355, cx + wx + 62, 1479], fill=(17, 24, 39, 255))
            d.ellipse([cx + wx - 24, 1393, cx + wx + 24, 1441], fill=(209, 213, 219, 255))
        d.text((540, 980), "SLOWLY...", font=font(52), fill=(17, 24, 39), anchor="mm")
    elif scene == "sleepdesk":
        d.rounded_rectangle([280, 1180, 800, 1280], radius=14, fill=(180, 83, 9, 255), outline=(17, 24, 39), width=7)
        for lx in (320, 740):
            d.rectangle([lx, 1280, lx + 36, 1420], fill=(120, 53, 15, 255))
        if pose != "carry":
            for i, (zx, zy, zs) in enumerate([(760, 760, 54), (840, 650, 72), (940, 540, 92)]):
                d.text((zx, zy + math.sin(t * 2 + i) * 10), "Z", font=font(zs), fill=(37, 99, 235), anchor="mm")
    elif scene == "interview":
        d.rounded_rectangle([560, 1180, 860, 1280], radius=14, fill=(180, 83, 9, 255), outline=(17, 24, 39), width=7)
    # characters on top (main character slides smoothly from previous beat position)
    for ch in chars:
        if isinstance(ch, tuple) and len(ch) == 5:
            o, cx, by, sc, fc = ch
            p2, e2 = ("point", "angry") if o == "boss" else ("present", "serious")
            draw_character(img, cx, by - 40, sc, o, p2, e2, t, fc, True if speech is None else speech if guest else 0)
        else:
            cx, by, sc, fc = ch
            if scene in ("apply", "warning"):
                cx, sc = 285, 1.15
            if scene == "slowwalk":
                cx += int(local * 160)
            if scene == "door":
                cx = 842 if card == "9:05 AM!" else int(cx + local * 302)
            if prev_main and local_sec < 0.5:
                k = smoothstep(local_sec / 0.5)
                pcx, pby, psc = prev_main
                cx = int(pcx + (cx - pcx) * k); by = int(pby + (by - pby) * k); sc = psc + (sc - psc) * k
            sway = int(math.sin(t * 1.8) * 7)
            draw_character(img, cx + sway, by, sc, outfit, pose, "happy" if laughing else expr, t, fc, True if speech is None else 0 if guest else speech)
    if laughing:  # HA HA burst + shaking main char is handled by happy expr; burst on top right
        bx, byy = 828, 560 + int(math.sin(t * 10) * 8)
        pts = []
        for k in range(16):
            a = math.radians(k * 22.5 + t * 40)
            rr = 150 if k % 2 == 0 else 105
            pts.append((bx + rr * math.cos(a), byy + rr * 0.72 * math.sin(a)))
        d.polygon(pts, fill=(250, 204, 21, 255), outline=(220, 38, 38), width=8)
        d.text((bx, byy), "HA HA!", font=font(58), fill=(220, 38, 38), anchor="mm")
    if scene == "billschase":
        d2 = ImageDraw.Draw(img, "RGBA")
        for i, lab in enumerate(["ELECTRICITY", "WATER", "INTERNET"]):
            if i < bills:
                cx = (215, 865, 222)[i] + int(math.cos(t*2+i)*30)
                cy = (725, 820, 1040)[i] + int(math.sin(t*2+i)*28)
                envelope(d2, cx, cy, lab, t)
    if is_stage:  # mic stand + live audience in the foreground
        draw_mic(d)
        draw_audience(d, t)
    return img

# ---------- audio ----------
def piper_say(text, model_file, scale, out_p):
    env = dict(os.environ, PYTHONPATH=os.path.join(ROOT, ".bin", "pylib"), TMPDIR=os.path.join(ROOT, ".bin", "tmp"))
    model = os.path.join(ROOT, ".bin", "voices", model_file)
    r = subprocess.run([sys.executable, "-m", "piper", "-m", model, "-f", out_p, "--length-scale", str(scale)],
                       input=text.replace('"', ""), capture_output=True, text=True, env=env)
    if r.returncode != 0:
        raise RuntimeError(f"piper failed: {r.stderr[-500:]}")

def probe_dur(p):
    r = subprocess.run([FFPROBE, "-v", "quiet", "-show_entries", "format=duration", "-of", "csv=p=0", p], capture_output=True, text=True)
    return float(r.stdout.strip())

def build_audio(reel_name, spec, lines):
    """Segments per beat: speech + pause_after + optional laughter. Returns (wav, beat_infos).
    beat_info: dict(dur, laugh_offset|None, laugh_dur). NO global speed-up: slower piper scale is the pace."""
    # regenerate cached lines when the script/model changes: cache key = hash of tts text+model in lines_dir
    adir = os.path.join(ROOT, "reels", reel_name, "audio")
    lines_dir = os.path.join(adir, "lines"); os.makedirs(lines_dir, exist_ok=True)
    wavdir = os.path.join(adir, "wav"); os.makedirs(wavdir, exist_ok=True)
    tts_lines = spec.get("tts_lines", lines)
    model, scale = spec["model"], spec.get("scale", 1.12)
    import hashlib
    key = hashlib.md5((model + str(scale) + "|".join(tts_lines)).encode()).hexdigest()[:10]
    keyf = os.path.join(lines_dir, "cache_key.txt")
    stale = True
    if os.path.exists(keyf) and open(keyf).read().strip() == key and all(os.path.exists(os.path.join(lines_dir, f"line{i:02d}.wav")) for i in range(len(tts_lines))):
        stale = False
    if stale:
        for f in os.listdir(lines_dir):
            os.remove(os.path.join(lines_dir, f))
        for i, line in enumerate(tts_lines):
            piper_say(line, model, scale, os.path.join(lines_dir, f"line{i:02d}.wav"))
        if spec.get("laugh_text"):
            piper_say(spec["laugh_text"], model, scale * 0.9, os.path.join(lines_dir, "laugh.wav"))
        open(keyf, "w").write(key)
    def silence(sec, tag):
        p = os.path.join(wavdir, f"sil_{tag}.wav")
        if not os.path.exists(p):
            subprocess.run([FFMPEG, "-y", "-f", "lavfi", "-i", "anullsrc=r=44100:cl=mono", "-t", str(sec), p], capture_output=True)
        return p
    def conv(src, dst, vol=None, trim=None):
        vf = []
        if vol: vf.append(f"volume={vol}")
        cmd = [FFMPEG, "-y", "-i", src]
        if trim: cmd += ["-t", str(trim)]
        if vf: cmd += ["-filter:a", ",".join(vf)]
        cmd += ["-ar", "44100", "-ac", "1", dst]
        subprocess.run(cmd, capture_output=True)
        return dst
    laugh_after = set(spec.get("laugh_after", []))
    pause_after = spec.get("pause_after", {})
    pdef = spec.get("pause_default", 0.5)
    parts, infos = [], []
    laugh_wav = None
    if laugh_after:
        laugh_wav = conv(os.path.join(lines_dir, "laugh.wav"), os.path.join(wavdir, "laugh44.wav"), vol="0.85", trim=1.0)
    for i in range(len(lines)):
        w = os.path.join(wavdir, f"line{i:02d}.wav")
        conv(os.path.join(lines_dir, f"line{i:02d}.wav"), w)
        ld = probe_dur(w)
        pause = pause_after.get(i, pdef)
        info = dict(dur=ld + pause, laugh_offset=None, laugh_dur=0.0)
        parts += [w, silence(round(pause, 2), f"p{i}")]
        if i in laugh_after:
            lad = min(probe_dur(laugh_wav), 1.0)
            info["laugh_offset"] = ld + pause
            info["laugh_dur"] = lad
            info["dur"] += lad + 0.35
            parts += [laugh_wav, silence(0.35, "postlaugh")]
        infos.append(info)
    lst = os.path.join(adir, "concat.txt")
    with open(lst, "w") as f:
        for p in parts:
            f.write(f"file '{p}'\n")
    raw = os.path.join(adir, "voice_raw.wav")
    subprocess.run([FFMPEG, "-y", "-f", "concat", "-safe", "0", "-i", lst, raw], capture_output=True)
    total = probe_dur(raw)
    out = os.path.join(adir, "voice.wav")
    filt = []
    pitch = spec.get("pitch")
    if pitch:
        filt.append(f"asetrate=44100*{pitch},aresample=44100,atempo={1/pitch:.3f}")
    tempo = 1.0
    if total > 48:
        tempo = total / 44.0
        filt.append(f"atempo={tempo:.3f}")
    if filt:
        subprocess.run([FFMPEG, "-y", "-i", raw, "-filter:a", ",".join(filt), out], capture_output=True)
    else:
        subprocess.run([FFMPEG, "-y", "-i", raw, out], capture_output=True)
    for inf in infos:
        inf["dur"] /= tempo
        if inf["laugh_offset"] is not None:
            inf["laugh_offset"] /= tempo; inf["laugh_dur"] /= tempo
    return out, infos

# ---------- render ----------
def render(reel_name, preview=False):
    spec = REELS[reel_name]
    lines = [l.strip() for l in open(os.path.join(ROOT, "reels", reel_name, "script.txt")) if l.strip()]
    assert len(lines) == len(spec["beats"]), (len(lines), len(spec["beats"]))
    stage = spec.get("stage", False)
    if stage:
        from performance import load_performance
        audio, infos, mouth = load_performance(os.path.join(ROOT, "reels", reel_name), lines, FPS)
    else:
        audio, infos = build_audio(reel_name, spec, lines)
    durs = [inf["dur"] for inf in infos]
    total = sum(durs)
    print(f"{reel_name}: audio {total:.1f}s, beats {[round(d,1) for d in durs]}")
    starts = [0]
    for d in durs: starts.append(starts[-1] + d)
    if stage:
        for info in infos:
            info["captions"] = [(start, stage_caption(text, text.endswith(("!", "?"))))
                                for start, text in info["phrases"]]
    else:
        cards = [card_image(b[0]) for b in spec["beats"]]
        caps = [caption_image(l.strip('"')) for l in lines]
    bg = spec["bg"].copy()
    if stage:
        draw_stage(ImageDraw.Draw(bg, "RGBA"), 0)
    def main_char_pos(beat):
        for ch in beat[5]:
            if not (isinstance(ch, tuple) and len(ch) == 5):
                return (ch[0], ch[1], ch[2])
        return None
    state = {"prev": None}
    def frame_at(t):
        idx = min(len(durs) - 1, max(0, next((i for i in range(len(durs)) if starts[i] <= t < starts[i + 1]), len(durs) - 1)))
        local_sec = t - starts[idx]
        local = local_sec / max(durs[idx], 0.01)
        inf = infos[idx]
        laughing = inf["laugh_offset"] is not None and inf["laugh_offset"] <= local_sec < inf["laugh_offset"] + inf["laugh_dur"]
        prev_main = main_char_pos(spec["beats"][idx - 1]) if idx > 0 else None
        img = bg.copy()
        beat = spec["beats"][idx]
        speech, guest, bills = None, False, 3
        if stage:
            speech = float(mouth[min(round(t*FPS), len(mouth)-1)])
            phrase = max(i for i, (start, _) in enumerate(inf["captions"]) if start <= t + 1e-6)
            # Scene numbers follow script.txt. Keep quotes and props out of the setup.
            line = idx + 1
            if reel_name.startswith("03"):
                guest = line in (4, 9, 21, 28) or (line in (13, 23) and phrase > 0)
                if line == 22 and not phrase:
                    beat = spec["beats"][18]
                if line == 18 and not phrase:
                    beat = spec["beats"][15]
                if line == 7:
                    prev_main = None
                elif line == 8:
                    prev_main = (842, 1420, 1.3)
            else:
                guest = (line in (5, 7, 9, 17) and phrase > 0) or line == 21
                if line in (1, 26):
                    bills = 0
                elif line == 2:
                    bills = phrase + 1
                if (line in (6, 16, 25) and not phrase) or line == 22 or (line == 23 and not phrase):
                    beat = spec["beats"][13]
                if line in (12, 13, 14):
                    prev_main = None
        img = draw_scene(img, reel_name, beat, t, local, local_sec, prev_main, laughing, speech, guest, bills)
        # crossfade the SCENE only (before card/caption, so text never ghosts)
        if state["prev"] is not None and local_sec < 0.25:
            img = Image.blend(state["prev"], img, smoothstep(local_sec / 0.25))
        state["prev"] = img.copy() if local_sec < .25 or durs[idx] - local_sec <= .04 else None
        if stage:
            caption = inf["captions"][phrase][1]
            img.paste(caption, (0, 215), caption)
            return img
        # card pop-in with easeOutBack overshoot
        c = cards[idx]
        kk = min(1.0, local_sec / 0.38)
        c1 = 1.70158; c3 = c1 + 1
        e = 1 + c3 * (kk - 1) ** 3 + c1 * (kk - 1) ** 2 if kk < 1.0 else 1.0
        e = max(e, 0.35)
        if e < 0.999:
            c2 = c.resize((max(10, int(c.width * e)), max(10, int(c.height * e))), Image.LANCZOS)
        else:
            c2 = c
        img.paste(c2, ((W - c2.width) // 2, 250), c2)
        cap = caps[idx]
        img.paste(cap, ((W - cap.width) // 2, 1660), cap)
        return img
    if preview:
        outdir = os.path.join(ROOT, "reels", reel_name, "preview"); os.makedirs(outdir, exist_ok=True)
        for i in range(len(durs)):
            img = frame_at(starts[i] + durs[i] * 0.45)
            img.thumbnail((540, 960))
            p = os.path.join(outdir, f"beat{i:02d}.jpg"); img.save(p, quality=82)
            print(" preview", p)
            inf = infos[i]
            if inf["laugh_offset"] is not None:
                img2 = frame_at(starts[i] + inf["laugh_offset"] + 0.35)
                img2.thumbnail((540, 960))
                p2 = os.path.join(outdir, f"beat{i:02d}_laugh.jpg"); img2.save(p2, quality=82)
                print(" preview", p2)
        return
    outp = os.path.join(ROOT, "reels", reel_name, "reel.mp4")
    tmpv = os.path.join(ROOT, "reels", reel_name, "video_only.mp4")
    nframes = math.ceil(total * FPS)
    cmd = [FFMPEG, "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
           "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "19", "-preset", "veryfast", tmpv]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    for f in range(nframes):
        img = frame_at(f / FPS)
        proc.stdin.write(img.tobytes())
        if f % 300 == 0: print(f"  frame {f}/{nframes}")
    proc.stdin.close()
    if proc.wait():
        raise RuntimeError("Video encode failed")
    subprocess.run([FFMPEG, "-y", "-i", tmpv, "-i", audio, "-c:v", "copy", "-c:a", "aac", "-b:a", "128k", "-ar", "48000", "-movflags", "+faststart", outp], check=True, capture_output=True)
    os.remove(tmpv)
    print("DONE", outp, f"{probe_dur(outp):.1f}s")

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--reel", required=True)
    ap.add_argument("--preview", action="store_true")
    ap.add_argument("--skip-tts", action="store_true")
    a = ap.parse_args()
    render(a.reel, preview=a.preview)
