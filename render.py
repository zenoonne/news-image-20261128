"""Render the 28 November 2026 front page.

Pure Pillow: no network, no randomness, fixed fonts. Running it twice writes
byte-identical PNGs. Date, story list and sources live in SOURCES.md.
"""
import os
import sys
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import worldmap

W = H = 1024
INK = (26, 24, 22)
MUTED = (92, 86, 78)
PAPER = (246, 243, 233)
RULE = (120, 112, 100)
RED = (170, 34, 34)
BLUE = (31, 58, 104)

FB = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FR = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
_fcache = {}


def font(path, size):
    key = (path, size)
    if key not in _fcache:
        _fcache[key] = ImageFont.truetype(path, size)
    return _fcache[key]


def tw(draw, text, f):
    b = draw.textbbox((0, 0), text, font=f)
    return b[2] - b[0]


def fit_size(draw, text, path, maxsize, maxw, minsize=6):
    s = maxsize
    while s > minsize and tw(draw, text, font(path, s)) > maxw:
        s -= 1
    return s


def wrap(draw, text, f, maxw):
    words, lines, cur = text.split(), [], ""
    for wd in words:
        t = (cur + " " + wd).strip()
        if tw(draw, t, f) <= maxw or not cur:
            cur = t
        else:
            lines.append(cur)
            cur = wd
    if cur:
        lines.append(cur)
    return lines


def headline(draw, text, box, path, maxsize, maxlines, color=INK, lh=1.16):
    x0, y0, x1, y1 = box
    maxw = x1 - x0
    s = maxsize
    while s >= 8:
        f = font(path, s)
        ls = wrap(draw, text, f, maxw)
        if len(ls) <= maxlines:
            break
        s -= 1
    f = font(path, s)
    ls = wrap(draw, text, f, maxw)
    if len(ls) > maxlines:
        ls = ls[:maxlines]
    step = int(s * lh)
    y = y0
    for ln in ls:
        draw.text((x0, y), ln, font=f, fill=color)
        y += step
    return y


def pill(draw, xy, text, fill, fg=(255, 255, 255), f=None, pad=3):
    x, y = xy
    f = f or font(FB, 8)
    w = tw(draw, text, f) + 2 * pad
    h = f.size + 2 * pad - 1
    draw.rounded_rectangle([x, y, x + w, y + h], radius=3, fill=fill)
    draw.text((x + pad, y + pad - 1), text, font=f, fill=fg)
    return w, h


# ---------------------------------------------------------------- scenes
def _rect(d, box, fx0, fy0, fx1, fy1, fill, outline=None):
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    d.rectangle([x0 + fx0 * w, y0 + fy0 * h, x0 + fx1 * w, y0 + fy1 * h],
                fill=fill, outline=outline)


def _ell(d, box, fx0, fy0, fx1, fy1, fill, outline=None):
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    d.ellipse([x0 + fx0 * w, y0 + fy0 * h, x0 + fx1 * w, y0 + fy1 * h],
              fill=fill, outline=outline)


def _poly(d, box, pts, fill, outline=None):
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    d.polygon([(x0 + a * w, y0 + b * h) for a, b in pts], fill=fill,
              outline=outline)


def _line(d, box, pts, fill, width=1):
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    d.line([(x0 + a * w, y0 + b * h) for a, b in pts], fill=fill, width=width)


def scene_taiwan(d, b, big):
    _rect(d, b, 0, 0, 1, 1, (206, 224, 240))          # sky
    _rect(d, b, 0, 0.72, 1, 1, (150, 170, 120))       # ground
    _rect(d, b, 0.06, 0.30, 0.58, 0.72, (232, 226, 210), INK)  # hall
    _poly(d, b, [(0.02, 0.32), (0.32, 0.14), (0.62, 0.32)], (180, 70, 60), INK)
    for i in range(3):                                # columns
        x = 0.12 + i * 0.15
        _rect(d, b, x, 0.36, x + 0.03, 0.70, (250, 248, 240), INK)
    # ballot box
    _rect(d, b, 0.46, 0.58, 0.86, 0.90, (40, 70, 130), INK)
    _rect(d, b, 0.52, 0.55, 0.80, 0.585, (25, 45, 90))
    _rect(d, b, 0.60, 0.34, 0.72, 0.56, (255, 255, 255), INK)   # ballot
    _line(d, b, [(0.63, 0.42), (0.66, 0.46), (0.70, 0.38)], RED, 2)
    # flag
    _line(d, b, [(0.92, 0.20), (0.92, 0.72)], (90, 90, 90), 2)
    _rect(d, b, 0.92, 0.20, 0.99, 0.36, (190, 60, 55))


def scene_quake(d, b, big):
    _rect(d, b, 0, 0, 1, 1, (222, 214, 206))
    _rect(d, b, 0, 0.62, 1, 1, (150, 140, 128))       # ground
    # buildings, one tilted
    _rect(d, b, 0.08, 0.24, 0.34, 0.66, (120, 128, 140), INK)
    _poly(d, b, [(0.40, 0.66), (0.44, 0.30), (0.66, 0.34), (0.63, 0.66)],
          (150, 156, 166), INK)
    for yy in (0.34, 0.46, 0.58):
        _rect(d, b, 0.12, yy, 0.18, yy + 0.06, (250, 240, 200))
        _rect(d, b, 0.22, yy, 0.28, yy + 0.06, (250, 240, 200))
        _rect(d, b, 0.48, yy - 0.04, 0.55, yy + 0.02, (250, 240, 200))
    # crack
    _line(d, b, [(0.02, 0.78), (0.22, 0.72), (0.36, 0.82), (0.54, 0.74),
                 (0.72, 0.84), (0.9, 0.76), (0.99, 0.80)], INK, 3)
    _ell(d, b, 0.70, 0.10, 0.86, 0.26, (200, 190, 180))   # dust
    _ell(d, b, 0.78, 0.16, 0.94, 0.30, (210, 200, 190))


def scene_openai(d, b, big):
    _rect(d, b, 0, 0, 1, 1, (214, 220, 230))
    _rect(d, b, 0, 0.80, 1, 1, (176, 180, 176))
    _rect(d, b, 0.10, 0.30, 0.90, 0.80, (238, 232, 214), INK)  # courthouse
    _poly(d, b, [(0.06, 0.32), (0.50, 0.12), (0.94, 0.32)], (226, 220, 202), INK)
    for i in range(4):
        x = 0.18 + i * 0.17
        _rect(d, b, x, 0.36, x + 0.05, 0.78, (255, 252, 240), INK)
    _rect(d, b, 0.08, 0.78, 0.92, 0.84, (220, 214, 198), INK)
    # two claims placards
    _rect(d, b, 0.14, 0.50, 0.40, 0.74, (60, 120, 100), (255, 255, 255))
    _ell(d, b, 0.23, 0.55, 0.31, 0.63, (246, 243, 233))
    _line(d, b, [(0.255, 0.585), (0.285, 0.585)], (60, 120, 100), 2)
    _ell(d, b, 0.62, 0.55, 0.74, 0.66, (200, 55, 50))
    _line(d, b, [(0.68, 0.55), (0.69, 0.51)], (90, 140, 70), 2)
    _line(d, b, [(0.66, 0.44), (0.70, 0.44)], INK, 3)  # gavel head
    _line(d, b, [(0.68, 0.44), (0.66, 0.38)], (120, 90, 60), 2)


def scene_albania(d, b, big):
    _rect(d, b, 0, 0, 1, 1, (196, 198, 206))
    _rect(d, b, 0, 0.70, 1, 1, (120, 112, 104))
    # red flag with dark double-eagle marks
    _line(d, b, [(0.84, 0.14), (0.84, 0.70)], (80, 80, 80), 2)
    _rect(d, b, 0.84, 0.14, 0.99, 0.40, (190, 40, 40))
    _poly(d, b, [(0.895, 0.22), (0.905, 0.30), (0.915, 0.22),
                 (0.925, 0.30), (0.935, 0.22)], (25, 20, 20))
    # crowd
    for i in range(7):
        x = 0.04 + i * 0.115
        _ell(d, b, x, 0.62, x + 0.07, 0.74, (60, 70, 100))
        _rect(d, b, x + 0.01, 0.73, x + 0.06, 0.88, (60, 70, 100))
    # water cannon arc + gas
    _line(d, b, [(0.58, 0.58), (0.70, 0.50), (0.80, 0.56)], (150, 200, 220), 4)
    _ell(d, b, 0.30, 0.46, 0.46, 0.60, (230, 230, 220))
    _ell(d, b, 0.42, 0.42, 0.56, 0.56, (235, 235, 225))


def scene_victoria(d, b, big):
    _rect(d, b, 0, 0, 1, 1, (206, 220, 234))
    _rect(d, b, 0, 0.74, 1, 1, (140, 160, 120))
    # parliament house with steps
    _rect(d, b, 0.10, 0.36, 0.62, 0.76, (232, 226, 208), INK)
    _poly(d, b, [(0.06, 0.38), (0.36, 0.20), (0.66, 0.38)], (200, 196, 180), INK)
    _rect(d, b, 0.06, 0.76, 0.66, 0.84, (210, 204, 188), INK)
    for i in range(3):
        x = 0.16 + i * 0.15
        _rect(d, b, x, 0.44, x + 0.04, 0.74, (252, 248, 236), INK)
    # ballot box + ballots
    _rect(d, b, 0.66, 0.58, 0.94, 0.86, (40, 70, 130), INK)
    _rect(d, b, 0.70, 0.55, 0.90, 0.585, (25, 45, 90))
    _rect(d, b, 0.76, 0.36, 0.86, 0.56, (255, 255, 255), INK)
    _rect(d, b, 0.66, 0.62, 0.74, 0.70, (190, 60, 55))   # rosette red
    _rect(d, b, 0.67, 0.63, 0.73, 0.69, (40, 70, 130))


def scene_gaza(d, b, big):
    _rect(d, b, 0, 0, 1, 1, (224, 206, 186))
    _rect(d, b, 0, 0.76, 1, 1, (176, 160, 140))
    # clinic
    _rect(d, b, 0.14, 0.34, 0.72, 0.78, (238, 234, 222), INK)
    _rect(d, b, 0.28, 0.46, 0.58, 0.78, (200, 196, 184), INK)
    # red cross
    _rect(d, b, 0.44, 0.40, 0.48, 0.54, (200, 45, 45))
    _rect(d, b, 0.41, 0.44, 0.51, 0.50, (200, 45, 45))
    # drone
    _rect(d, b, 0.70, 0.18, 0.86, 0.23, (70, 74, 80))
    _line(d, b, [(0.72, 0.18), (0.70, 0.14)], (70, 74, 80), 2)
    _line(d, b, [(0.84, 0.18), (0.86, 0.14)], (70, 74, 80), 2)
    # smoke
    _ell(d, b, 0.14, 0.22, 0.30, 0.38, (190, 186, 178))
    _ell(d, b, 0.22, 0.16, 0.38, 0.32, (200, 196, 188))
    # medic figure
    _ell(d, b, 0.76, 0.56, 0.82, 0.64, (230, 180, 150))
    _rect(d, b, 0.755, 0.64, 0.825, 0.80, (240, 240, 240))


def scene_myanmar(d, b, big):
    _rect(d, b, 0, 0, 1, 1, (214, 190, 160))
    _rect(d, b, 0, 0.78, 1, 1, (120, 130, 90))
    # jet
    _poly(d, b, [(0.10, 0.20), (0.34, 0.26), (0.10, 0.30)], (90, 96, 104))
    _poly(d, b, [(0.14, 0.24), (0.22, 0.40), (0.20, 0.40)], (110, 116, 124))
    # wedding tent / school
    _poly(d, b, [(0.34, 0.62), (0.52, 0.44), (0.70, 0.62)], (220, 120, 90), INK)
    _rect(d, b, 0.36, 0.62, 0.68, 0.80, (232, 226, 210), INK)
    _rect(d, b, 0.46, 0.64, 0.58, 0.80, (150, 60, 50), INK)
    # smoke plumes
    for (fx, fy) in [(0.46, 0.30), (0.60, 0.24), (0.74, 0.34)]:
        _ell(d, b, fx, fy, fx + 0.16, fy + 0.18, (90, 86, 82))
    _line(d, b, [(0.78, 0.34), (0.90, 0.52)], (90, 86, 82), 3)


def scene_palmeiras(d, b, big):
    _rect(d, b, 0, 0, 1, 1, (60, 130, 80))
    _rect(d, b, 0, 0.55, 1, 1, (48, 112, 68))
    _line(d, b, [(0.5, 0.0), (0.5, 1.0)], (230, 240, 230), 2)
    _ell(d, b, 0.30, 0.66, 0.62, 0.86, None, (230, 240, 230))
    # goal
    _rect(d, b, 0.09, 0.50, 0.40, 0.82, None, (245, 245, 245))
    for i in range(4):
        _line(d, b, [(0.09 + i * 0.08, 0.50), (0.09 + i * 0.08, 0.82)],
              (230, 230, 230), 1)
    # ball in net
    _ell(d, b, 0.25, 0.60, 0.33, 0.70, (250, 250, 250), INK)
    # trophy
    _poly(d, b, [(0.62, 0.42), (0.80, 0.42), (0.76, 0.58), (0.66, 0.58)],
          (220, 180, 60), (90, 70, 20))
    _rect(d, b, 0.68, 0.58, 0.74, 0.64, (220, 180, 60), (90, 70, 20))
    _rect(d, b, 0.65, 0.64, 0.77, 0.68, (220, 180, 60), (90, 70, 20))
    _line(d, b, [(0.62, 0.46), (0.58, 0.54)], (220, 180, 60), 3)
    _line(d, b, [(0.80, 0.46), (0.84, 0.54)], (220, 180, 60), 3)
    # green/white flag
    _line(d, b, [(0.90, 0.20), (0.90, 0.70)], (90, 90, 90), 2)
    _rect(d, b, 0.90, 0.20, 0.99, 0.32, (40, 120, 60))


def scene_afghan(d, b, big):
    _rect(d, b, 0, 0, 1, 1, (208, 200, 186))
    _rect(d, b, 0, 0.76, 1, 1, (160, 140, 110))
    # school
    _rect(d, b, 0.08, 0.42, 0.56, 0.80, (226, 216, 196), INK)
    _poly(d, b, [(0.05, 0.44), (0.32, 0.28), (0.59, 0.44)], (170, 120, 90), INK)
    _rect(d, b, 0.20, 0.56, 0.34, 0.80, (120, 100, 80), INK)
    _rect(d, b, 0.40, 0.54, 0.52, 0.66, (150, 190, 210), INK)
    # blast plume + debris
    _poly(d, b, [(0.58, 0.78), (0.64, 0.34), (0.70, 0.50), (0.76, 0.24),
                 (0.82, 0.52), (0.90, 0.40), (0.94, 0.78)], None)
    _ell(d, b, 0.58, 0.20, 0.80, 0.44, (230, 140, 60))
    _ell(d, b, 0.66, 0.12, 0.86, 0.34, (210, 110, 50))
    for i in range(5):
        _line(d, b, [(0.60 + i * 0.06, 0.76), (0.63 + i * 0.06, 0.70)], INK, 2)


def scene_ukraine(d, b, big):
    _rect(d, b, 0, 0, 1, 1, (54, 62, 82))
    _rect(d, b, 0, 0.80, 1, 1, (38, 44, 58))
    # power pylon
    _line(d, b, [(0.30, 0.20), (0.22, 0.80)], (180, 186, 196), 2)
    _line(d, b, [(0.30, 0.20), (0.38, 0.80)], (180, 186, 196), 2)
    for yy in (0.36, 0.50, 0.64):
        _line(d, b, [(0.25, yy), (0.36, yy)], (180, 186, 196), 2)
    _line(d, b, [(0.24, 0.30), (0.20, 0.14)], (180, 186, 196), 2)
    _line(d, b, [(0.37, 0.30), (0.41, 0.14)], (180, 186, 196), 2)
    # spark
    _line(d, b, [(0.39, 0.18), (0.46, 0.24), (0.42, 0.30), (0.50, 0.34)],
          (255, 220, 90), 2)
    # burning building
    _rect(d, b, 0.56, 0.54, 0.90, 0.82, (70, 66, 62), INK)
    _ell(d, b, 0.62, 0.38, 0.78, 0.56, (240, 150, 60))
    _ell(d, b, 0.68, 0.30, 0.84, 0.50, (220, 110, 40))
    for i in range(4):
        _rect(d, b, 0.60 + i * 0.07, 0.60, 0.63 + i * 0.07, 0.68,
              (240, 200, 120))


def scene_southsudan(d, b, big):
    _rect(d, b, 0, 0, 1, 1, (206, 214, 170))
    _rect(d, b, 0, 0.66, 1, 0.82, (120, 160, 190))     # river
    _rect(d, b, 0, 0.82, 1, 1, (96, 122, 70))
    # broken tail + fuselage in bush
    _poly(d, b, [(0.12, 0.76), (0.28, 0.40), (0.34, 0.76)], (220, 220, 214), INK)
    _line(d, b, [(0.28, 0.40), (0.28, 0.76)], (150, 150, 145), 1)
    _rect(d, b, 0.30, 0.64, 0.58, 0.76, (200, 200, 194), INK)
    # smoke
    _ell(d, b, 0.40, 0.30, 0.56, 0.46, (110, 108, 104))
    _ell(d, b, 0.50, 0.22, 0.66, 0.38, (130, 128, 124))
    # trees
    for x in (0.70, 0.82, 0.92):
        _rect(d, b, x, 0.62, x + 0.02, 0.84, (80, 70, 50))
        _ell(d, b, x - 0.05, 0.50, x + 0.07, 0.68, (70, 110, 60))


def scene_f1(d, b, big):
    _rect(d, b, 0, 0, 1, 1, (234, 200, 150))
    _rect(d, b, 0, 0.66, 1, 1, (120, 116, 112))
    _line(d, b, [(0.0, 0.80), (0.5, 0.70), (1.0, 0.78)], (240, 240, 240), 3)
    # car
    _poly(d, b, [(0.20, 0.66), (0.44, 0.56), (0.62, 0.58), (0.72, 0.66)],
          (30, 110, 170), INK)
    _ell(d, b, 0.22, 0.64, 0.32, 0.76, (30, 30, 30))
    _ell(d, b, 0.56, 0.64, 0.66, 0.76, (30, 30, 30))
    _poly(d, b, [(0.62, 0.58), (0.72, 0.50), (0.74, 0.60)], (30, 110, 170), INK)
    # timing board P1
    _rect(d, b, 0.72, 0.14, 0.96, 0.40, (20, 20, 20), (255, 255, 255))
    f = font(FB, 9 if not big else 14)
    d.text((b[0] + 0.755 * (b[2] - b[0]), b[1] + 0.18 * (b[3] - b[1])),
           "P1", font=f, fill=(255, 220, 80))
    # grandstand
    for i in range(5):
        _rect(d, b, 0.0 + i * 0.04, 0.42, 0.04 + i * 0.04, 0.62, (200, 70, 70))


def scene_rocket(d, b, big):
    _rect(d, b, 0, 0, 1, 1, (150, 190, 220))
    _rect(d, b, 0, 0.84, 1, 1, (60, 100, 140))          # sea
    _rect(d, b, 0.06, 0.80, 0.30, 0.86, (90, 90, 90))   # platform
    # rocket
    _rect(d, b, 0.44, 0.30, 0.56, 0.78, (245, 245, 245), INK)
    _poly(d, b, [(0.44, 0.30), (0.50, 0.12), (0.56, 0.30)], (220, 60, 50), INK)
    _poly(d, b, [(0.44, 0.70), (0.36, 0.82), (0.44, 0.82)], (220, 60, 50), INK)
    _poly(d, b, [(0.56, 0.70), (0.64, 0.82), (0.56, 0.82)], (220, 60, 50), INK)
    _ell(d, b, 0.46, 0.30, 0.54, 0.38, (60, 110, 170))
    # flame + trail
    _poly(d, b, [(0.46, 0.80), (0.54, 0.80), (0.50, 0.96)], (250, 180, 60))
    for i in range(4):
        _ell(d, b, 0.40, 0.80 + i * 0.02, 0.45, 0.86 + i * 0.02,
             (220, 220, 220))


SCENES = {
    "taiwan": scene_taiwan, "quake": scene_quake, "openai": scene_openai,
    "albania": scene_albania, "victoria": scene_victoria, "gaza": scene_gaza,
    "myanmar": scene_myanmar, "palmeiras": scene_palmeiras,
    "afghan": scene_afghan, "ukraine": scene_ukraine,
    "southsudan": scene_southsudan, "f1": scene_f1, "rocket": scene_rocket,
}


def art(d, box, name, big):
    x0, y0, x1, y1 = box
    d.rectangle(box, fill=(250, 249, 244))
    inset = 3
    inner = (x0 + inset, y0 + inset, x1 - inset, y1 - inset)
    SCENES[name](d, inner, big)
    d.rectangle(box, outline=(180, 174, 162))


# ---------------------------------------------------------------- data
REGION_COLORS = {
    "ASIA": (176, 58, 46), "EUROPE": (46, 96, 150),
    "MIDDLE EAST": (176, 126, 30), "N./C. AMERICA": (44, 120, 84),
    "S. AMERICA": (128, 66, 156), "AFRICA": (196, 102, 34),
    "OCEANIA": (26, 140, 130), "GLOBAL": (96, 86, 78),
}

BIG = [
    dict(n=1, scene="taiwan", region="ASIA", loc="TAIPEI, TAIWAN",
         head="Taiwan's ruling DPP gains in local polls; KMT holds Taipei",
         sub="DPP won 10 of 22 local governments, KMT 12 · The Guardian",
         tag="REPORTED"),
    dict(n=2, scene="quake", region="N./C. AMERICA", loc="MANHATTAN BEACH, CALIF.",
         head="Magnitude 5.0 quake shakes Los Angeles; 100+ aftershocks",
         sub="17:30 UTC, 5 km offshore; LAX flights disrupted · USGS / AP",
         tag="REPORTED"),
    dict(n=3, scene="openai", region="N./C. AMERICA", loc="US FEDERAL COURT",
         head="OpenAI countersues Apple over AI-device trade secrets",
         sub="Alleges stolen plans and supplier pressure · Reuters / BBC",
         tag="REPORTED"),
]

MEDIUM = [
    dict(n=4, scene="albania", region="EUROPE", loc="TIRANA, ALBANIA",
         head="Albania protest over PM turns violent; 30 hurt",
         sub="Tear gas, water cannon as thousands rally · Reuters", tag="REPORTED"),
    dict(n=5, scene="victoria", region="OCEANIA", loc="MELBOURNE, AUSTRALIA",
         head="Victoria votes Labor out; Jess Wilson to be premier",
         sub="First woman to win a Victorian election · ABC News", tag="REPORTED"),
    dict(n=6, scene="gaza", region="MIDDLE EAST", loc="GAZA CITY",
         head="Israeli strike kills two MSF staff at clinic",
         sub="Israel says the men were Hamas members · The Guardian", tag="REPORTED"),
    dict(n=7, scene="myanmar", region="ASIA", loc="MYANMAR",
         head="Myanmar air raids on wedding and school kill 60+",
         sub="Strikes over three days, reported today · AFP", tag="REPORTED"),
    dict(n=8, scene="palmeiras", region="S. AMERICA", loc="COPA LIBERTADORES FINAL",
         head="Palmeiras win fourth Copa Libertadores, 1-0",
         sub="Beat Estudiantes de La Plata in the final · FIFA", tag="REPORTED"),
    dict(n=9, scene="afghan", region="ASIA", loc="ASADABAD, AFGHANISTAN",
         head="Depot blast kills 10 students, wounds 110 at school",
         sub="Mining firms' explosives exploded · AP / BBC", tag="REPORTED"),
    dict(n=10, scene="ukraine", region="EUROPE", loc="UKRAINE",
          head="Strikes on energy sites as attacks kill 10",
          sub="Russia and Ukraine trade long-range blows · Al Jazeera", tag="REPORTED"),
    dict(n=11, scene="southsudan", region="AFRICA", loc="LURI, SOUTH SUDAN",
          head="Plane crash near Juba kills 14 passengers",
          sub="Aircraft came down at Luri · Eye Radio / Reuters", tag="REPORTED"),
    dict(n=12, scene="f1", region="MIDDLE EAST", loc="LUSAIL, QATAR",
          head="Russell takes pole for the Qatar Grand Prix",
          sub="Qatar Grand Prix qualifying · Formula 1", tag="REPORTED"),
    dict(n=13, scene="rocket", region="OCEANIA", loc="MAHIA, NEW ZEALAND",
          head="Rocket Lab Electron sets small-rocket record",
          sub="Latest launch from Mahia · Spaceflight Now", tag="REPORTED"),
]

ALSO = [
    ("Argentina", "ITLOS rejects bid to halt Falklands Sea Lion oil project", "AFP"),
    ("Yemen", "Somali gunmen hijack the Marsa Virgo off Balhaf", "Arab News"),
    ("Bangladesh", "Awami League clashes with BNP; ex-MP homes torched", "Daily Star"),
    ("West Bank", "Settlers wound six Palestinians, seize homes near Ramallah", "Anadolu"),
    ("France", "Nationwide protests against violence towards women", "France 24"),
    ("Worldwide", "Amazon workers rally for a global labour strike", "Euronews"),
    ("Davis Cup", "Italy beat the Czech Republic to reach the final", "ESPN"),
    ("Davis Cup", "Alcaraz's Spain beat Britain 2-0 to reach the final", "ESPN"),
    ("Chess", "Gukesh and Sindarov level after a fourth draw", "The Guardian"),
    ("Puerto Rico", "Thousands join 'Day of National Outrage' protest", "Al Jazeera"),
    ("Poland", "Smolensk 2010 crash probe closed as technical failure", "Ukrinform"),
    ("Markets", "World Liberty Financial token falls over 50%", "Bloomberg"),
    ("New York", "Macy's parade returns for its 100th edition", "CBS News"),
    ("Australia", "WWE wrestler Bronson Reed dies aged 38", "BBC"),
    ("Texas", "Ex-NBA star Chris Bosh's home damaged by fire", "NBC News"),
    ("Washington", "Two American Airlines jets clip wings at Reagan", "BBC"),
    ("Bolivia", "Thousands march as a national strike is called", "Latin Times"),
    ("Costa Rica", "Bars UN rapporteur from entering for an award", "Reuters"),
    ("Saudi Arabia", "Houthis claim refinery strike; US denies Hormuz claims", "CNBC"),
    ("Saudi Arabia", "Vision 2030 pivots as Q3 GDP falls 3.8%", "Ministry data"),
]

PINS = [
    (1, 121.0, 24.0, "Taiwan"), (2, -118.4, 33.9, "Los Angeles"),
    (3, -77.0, 38.9, "US court"), (4, 19.8, 41.3, "Tirana"),
    (5, 145.0, -37.8, "Melbourne"), (6, 34.4, 31.5, "Gaza"),
    (7, 96.0, 21.0, "Myanmar"), (8, -77.0, -12.0, "Lima"),
    (9, 71.2, 34.9, "Asadabad"), (10, 30.5, 50.4, "Ukraine"),
    (11, 31.6, 4.9, "Juba"), (12, 51.2, 25.3, "Qatar"),
    (13, 177.0, -39.5, "Mahia"),
]


def main():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    M = 16

    # ---- masthead
    d.text((M, 6), "WORLD NEWS  ·  SATURDAY EDITION  ·  ONE DAY IN 33 STORIES",
           font=font(FB, 10), fill=RED)
    date = "SATURDAY 28 NOVEMBER 2026"
    s = fit_size(d, date, FB, 58, W - 2 * M - 6)
    d.text((M, 19), date, font=font(FB, s), fill=INK)
    d.line([(M, 84), (W - M, 84)], fill=INK, width=2)
    d.line([(M, 88), (W - M, 88)], fill=RULE, width=1)

    # ---- numbers strip
    reg = ("ASIA 5   ·   EUROPE 6   ·   MIDDLE EAST 5   ·   N./C. AMERICA 8   ·   "
           "S. AMERICA 3   ·   AFRICA 2   ·   OCEANIA 3   ·   GLOBAL 1")
    d.text((M, 94), reg, font=font(FB, 10), fill=BLUE)
    st = ("M5.0 L.A. QUAKE  ·  60+ KILLED IN MYANMAR RAIDS  ·  10 STUDENTS KILLED, "
          "110 HURT  ·  14 DEAD IN S. SUDAN CRASH  ·  TAIWAN DPP 10 / KMT 12  ·  "
          "PALMEIRAS 1\u20130, 4TH TITLE")
    fs = fit_size(d, st, FB, 10, W - 2 * M)
    d.text((M, 108), st, font=font(FB, fs), fill=INK)
    d.line([(M, 122), (W - M, 122)], fill=RULE, width=1)

    # ---- big band (3 cards)
    top, bot = 128, 300
    gap = 8
    cw = (W - 2 * M - 2 * gap) // 3
    for i, f in enumerate(BIG):
        x0 = M + i * (cw + gap)
        d.rectangle((x0, top, x0 + cw, bot), fill=(252, 250, 244),
                    outline=(190, 184, 172))
        art(d, (x0 + 3, top + 3, x0 + cw - 3, top + 95), f["scene"], True)
        tx = x0 + 6
        # tag row
        pill(d, (tx, top + 100), f["region"], REGION_COLORS[f["region"]],
             f=font(FB, 8))
        tw_, _ = tw(d, f["tag"], font(FB, 8)) + 6, 0
        pill(d, (x0 + cw - 6 - tw_, top + 100), f["tag"], (150, 40, 34),
             f=font(FB, 8))
        d.text((tx, top + 100), str(f["n"]), font=font(FB, 9),
               fill=(190, 184, 172)) if False else None
        headline(d, f["head"], (tx, top + 113, x0 + cw - 6, top + 148),
                 FB, 15, 2)
        d.text((tx, top + 150), f["loc"], font=font(FB, 8), fill=RED)
        fs = fit_size(d, f["sub"], FR, 8, cw - 12)
        d.text((tx, top + 160), f["sub"], font=font(FR, fs), fill=MUTED)
    d.line([(M, 305), (W - M, 305)], fill=RULE, width=1)

    # ---- medium band: 2 cols x 5 rows
    mtop, mbot = 310, 610
    rows, cols = 5, 2
    cw2 = (W - 2 * M - 10) // 2
    rh = (mbot - mtop) // rows
    for i, f in enumerate(MEDIUM):
        col, row = divmod(i, rows)
        x0 = M + col * (cw2 + 10)
        y0 = mtop + row * rh
        d.rectangle((x0, y0 + 1, x0 + cw2, y0 + rh - 2), fill=(252, 250, 244),
                    outline=(200, 194, 182))
        art(d, (x0 + 3, y0 + 5, x0 + 3 + 48, y0 + rh - 6), f["scene"], False)
        tx = x0 + 57
        # top row: number + location ; region pill right
        d.text((tx, y0 + 4), str(f["n"]), font=font(FB, 9), fill=RED)
        rw = tw(d, f["region"], font(FB, 7)) + 4
        pill(d, (x0 + cw2 - 5 - rw, y0 + 4), f["region"],
             REGION_COLORS[f["region"]], f=font(FB, 7), pad=2)
        lx = tx + tw(d, str(f["n"]), font(FB, 9)) + 5
        fac = font(FB, 8)
        ltxt = f["loc"]
        lim = x0 + cw2 - 8 - rw - lx
        while tw(d, ltxt, fac) > lim and len(ltxt) > 3:
            ltxt = ltxt[:-1]
        d.text((lx, y0 + 5), ltxt, font=fac, fill=RED)
        headline(d, f["head"], (tx, y0 + 16, x0 + cw2 - 5, y0 + 48),
                 FB, 13, 2)
        pic = f["tag"]
        tagw = tw(d, pic, font(FB, 8)) + 6
        # keep the subline clear of the tag on the right
        fs = fit_size(d, f["sub"], FR, 8, x0 + cw2 - 5 - tagw - 6 - tx)
        d.text((tx, y0 + rh - 13), f["sub"], font=font(FR, fs), fill=MUTED)
        pill(d, (x0 + cw2 - 5 - tagw, y0 + rh - 15), pic, (150, 40, 34),
             f=font(FB, 8))
    d.line([(M, 615), (W - M, 615)], fill=RULE, width=1)

    # ---- also list: 2 cols x 10
    d.text((M, 618), "ALSO ON SATURDAY 28 NOVEMBER", font=font(FB, 13), fill=INK)
    ltop, lrh = 636, 16
    for i, (place, text, src) in enumerate(ALSO):
        col, row = divmod(i, 10)
        x0 = M + col * (cw2 + 10)
        y0 = ltop + row * lrh
        d.text((x0, y0), str(14 + i), font=font(FB, 9), fill=RED)
        x = x0 + 17
        line = f"{text} \u2014 {place} ({src})"
        fs = fit_size(d, line, FR, 10, cw2 - 19, minsize=7)
        d.text((x, y0), line, font=font(FR, fs), fill=INK)
    d.line([(M, 798), (W - M, 798)], fill=RULE, width=1)

    # ---- map band
    d.text((M, 801), "WHERE IT HAPPENED", font=font(FB, 13), fill=INK)
    mbox = (M, 818, W - M, 906)
    pos = worldmap.draw_map(d, mbox, PINS)
    for (x, y), num, label in pos:
        f = font(FB, 8)
        t = str(num)
        d.text((x - tw(d, t, f) / 2, y - 5), t, font=f, fill=(255, 255, 255))
    leg = "   ·   ".join(f"{n} {lab}" for n, _, _, lab in PINS)
    d.text((M, 908), leg, font=font(FR, 7), fill=MUTED)

    # ---- date check
    d.line([(M, 918), (W - M, 918)], fill=INK, width=1)
    d.text((M, 921), "DATE CHECK", font=font(FB, 12), fill=RED)
    intro = ("Every story here happened, or was first reported, on Saturday 28 November 2026. "
             "LEFT OUT AS OTHER DAYS' NEWS:")
    d.text((M + 100, 924), intro, font=font(FR, 8), fill=INK)
    ex = [("France enters recession (Q3 data)", "27 Nov"),
          ("Norse Atlantic files for bankruptcy", "27 Nov"),
          ("Peru helicopter crash, 8 dead", "27 Nov"),
          ("Sudan army retakes Khor Maganza", "27 Nov"),
          ("Paraguay ex-minister surrenders", "27 Nov"),
          ("Spain general election", "29 Nov"),
          ("Swiss referendums", "29 Nov"),
          ("Honduras bus crash", "29 Nov")]
    for i, (a, dt) in enumerate(ex):
        col, row = divmod(i, 4)
        x0 = M + col * (cw2 + 10)
        y0 = 936 + row * 12
        d.text((x0, y0), "\u00d7", font=font(FB, 8), fill=RED)
        d.text((x0 + 9, y0), a, font=font(FR, 8), fill=INK)
        d.text((x0 + 246, y0), dt, font=font(FB, 8), fill=MUTED)

    # ---- how sure + footer
    hs = ("HOW SURE ARE WE?  33 stories, each checked against a primary outlet for its "
          "EVENT date; 8 other-day stories left out (see DATE CHECK). REPORTED = confirmed "
          "by a primary outlet.")
    fs = fit_size(d, hs, FR, 8, W - 2 * M)
    d.text((M, 984), hs, font=font(FR, fs), fill=BLUE)
    note = ("Markets & Money and The Day by Hours omitted on purpose: 28 Nov was a Saturday, "
            "exchanges were shut, and event times could not be pinned to the minute.")
    fs = fit_size(d, note, FR, 7, W - 2 * M)
    d.text((M, 993), note, font=font(FR, fs), fill=MUTED)
    d.line([(M, 1000), (W - M, 1000)], fill=RULE, width=1)
    foot = ("Sources: Reuters · AP · AFP · BBC · The Guardian · Al Jazeera · ABC Australia · "
            "USGS · Formula 1 · FIFA · Bloomberg · CNBC   \u2014   make.fun · news-image-20261128")
    fs = fit_size(d, foot, FR, 7, W - 2 * M)
    d.text((M, 1003), foot, font=font(FR, fs), fill=MUTED)

    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "")
    if out_dir:
        os.makedirs(out_dir, exist_ok=True)
        dest = os.path.join(out_dir, "entry.png")
    else:
        dest = "entry.png"
    img.save(dest, format="PNG")
    print("wrote", dest, os.path.getsize(dest), "bytes")


if __name__ == "__main__":
    main()