"""Écran de démarrage de PinchColor, façon couverture de cahier « bold & easy ».

Gros titre « PINCH COLOR » en lettres contourées d'encre, ruban « coloriage par
numéros », et autour des AUTOCOLLANTS découpés dans NOS œuvres (samples/bold) :
le chat au centre est à moitié colorié avec ses numéros, les autres sont finis.
Fond pastel à pois, étincelles et cœurs. Inspiration de style, jamais de copie.

Usage : python scripts/make_splash.py
Sorties : app/assets/splash/collage.jpg    (plein écran, intro au démarrage)
          app/assets/splash/splash-ios.png (splash natif iOS, plein écran)
          app/assets/splash/logo.png       (titre seul, splash natif Android)
À relancer après une régénération des œuvres.
"""
import json
import math
import random
import re
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "app" / "assets" / "splash"
ART = ROOT / "samples" / "bold"
FONTS = ROOT / "app" / "node_modules" / "@expo-google-fonts" / "fredoka"
W, H = 1290, 2796  # plein écran portrait, recadré en « cover » ailleurs
BG = (255, 222, 206)       # pêche pastel
DOT = (255, 238, 228)
INK = (30, 27, 24)         # #1E1B18, l'encre de l'UI
WHITE = (255, 255, 255)
CORAL = (255, 122, 92)
LETTERS = ["#FF7A5C", "#FFC93C", "#7CC9A0", "#6DB8E8", "#B79BE0"]  # C O L O R
rng = random.Random(11)
OUT.mkdir(parents=True, exist_ok=True)


def font(size, weight="700Bold"):
    return ImageFont.truetype(str(FONTS / weight / f"Fredoka_{weight}.ttf"), size)


def hex2rgb(h):
    return tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))


def disk(r):
    return cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * r + 1, 2 * r + 1))


# --- 1. Autocollants découpés dans nos œuvres ---------------------------------
def label_map(d, s):
    """Carte des cases (id par pixel) à l'échelle s, d'après les contours de regions.json."""
    lab = np.full((d["height"] * s, d["width"] * s), -1, np.int32)
    for k, r in enumerate(d["regions"]):
        m = np.zeros(lab.shape, np.uint8)
        for sub in re.findall(r"M([^Z]*)Z", r["path"]):
            p = np.array([[float(v) for v in q.split(",")] for q in sub.split("L")]) * s
            t = np.zeros_like(m)
            cv2.fillPoly(t, [np.round(p).astype(np.int32)], 1)
            m ^= t  # règle evenodd
        lab[m > 0] = k
    return lab


def sticker(art_id, colored=1.0, keep=1, bridge=20):
    """L'objet de l'œuvre détouré (sans le décor), bordure blanche, contour et ombre d'encre.

    Le décor = les cases qui touchent le bord de l'image. On garde les `keep` plus
    grands morceaux restants ; `bridge` (px) relie les morceaux proches (cordes de la
    montgolfière). `colored` < 1 : une partie des cases reste blanche, avec son numéro.
    """
    src = ART / art_id / "easy"
    d = json.load(open(src / "regions.json"))
    s = 2  # lines.png est en 2×
    lab = label_map(d, s)
    border = np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))
    obj = (~np.isin(lab, border)).astype(np.uint8)
    joined = cv2.morphologyEx(obj, cv2.MORPH_CLOSE, disk(bridge))
    n, comp, stats, _ = cv2.connectedComponentsWithStats(joined)
    order = np.argsort(-stats[1:, cv2.CC_STAT_AREA])[:keep] + 1
    joined = np.isin(comp, order).astype(np.uint8)
    obj &= joined
    # bouche les trous (l'œil du poisson, l'anse de la tasse restent visibles par le trait)
    cnts, _ = cv2.findContours(cv2.dilate(obj, disk(4)), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    shape = np.zeros_like(obj)
    cv2.drawContours(shape, cnts, -1, 1, cv2.FILLED)

    ids = np.unique(lab[obj > 0])
    img = np.full((*lab.shape, 3), 255, np.uint8)
    blank = set()
    for k in ids:
        if rng.random() < colored:
            img[(lab == k) & (shape > 0)] = hex2rgb(d["palette"][str(d["regions"][k]["color"])])
        else:
            blank.add(int(k))
    lines = np.array(Image.open(src / "lines.png").convert("RGBA"))
    a = (lines[..., 3:4] / 255.0) * cv2.dilate(shape, disk(14))[..., None]
    img = (img * (1 - a) + lines[..., :3] * a).astype(np.uint8)
    pil = Image.fromarray(img)
    if blank:  # numéros des cases encore blanches
        dr = ImageDraw.Draw(pil)
        for k in blank:
            lb = d["regions"][k]["label"]
            if lb["size"] > 0:
                dr.text((lb["x"] * s, lb["y"] * s), str(d["regions"][k]["color"]),
                        font=font(int(max(30, lb["size"] * s * 0.9)), "600SemiBold"), anchor="mm", fill=(90, 84, 78))

    # bordure blanche « découpe » + contour d'encre + ombre pleine décalée
    pad, edge, off = 34, 9, 20
    white = cv2.dilate(shape, disk(pad))
    outline = cv2.dilate(white, disk(edge))
    ys, xs = np.nonzero(outline)
    y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
    hh, ww = y1 - y0 + off, x1 - x0 + off
    rgba = np.zeros((hh, ww, 4), np.uint8)
    o = outline[y0:y1, x0:x1] > 0
    rgba[off:, off:][o] = (*INK, 255)                       # ombre
    rgba[:y1 - y0, :x1 - x0][o] = (*INK, 255)               # contour
    wm = white[y0:y1, x0:x1] > 0
    rgba[:y1 - y0, :x1 - x0][wm] = (*WHITE, 255)            # bordure blanche
    sm = shape[y0:y1, x0:x1] > 0
    rgba[:y1 - y0, :x1 - x0][sm, :3] = np.array(pil)[y0:y1, x0:x1][sm]
    return Image.fromarray(rgba)


def place(canvas, img, cx, cy, width, angle=0.0):
    img = img.resize((int(width), int(img.height * width / img.width)), Image.LANCZOS)
    img = img.rotate(angle, resample=Image.BICUBIC, expand=True)
    canvas.alpha_composite(img, (int(cx - img.width / 2), int(cy - img.height / 2)))


# --- 2. Doodles dessinés par code ---------------------------------------------
def layer(w, h):
    return Image.new("RGBA", (w, h), (0, 0, 0, 0))


def sparkle(r, fill):
    im = layer(2 * r + 20, 2 * r + 20)
    c = r + 10
    pts = []
    for i in range(8):
        rr = r if i % 2 == 0 else r * 0.32
        ang = i * math.pi / 4 - math.pi / 2
        pts.append((c + rr * math.cos(ang), c + rr * math.sin(ang)))
    ImageDraw.Draw(im).polygon(pts, fill=fill, outline=INK, width=max(4, r // 7))
    return im


def heart(r, fill):
    im = layer(int(2.6 * r) + 20, int(2.6 * r) + 20)
    c = im.width / 2
    pts = [(c + r * 16 * math.sin(t) ** 3 / 13,
            c - r * (13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)) / 13)
           for t in np.linspace(0, 2 * math.pi, 80)]
    ImageDraw.Draw(im).polygon(pts, fill=fill, outline=INK, width=max(4, r // 6))
    return im


def marker(length=560, thick=92):
    """Un feutre corail, capuchon ôté, pointe vers la gauche."""
    im = layer(length + 40, thick + 60)
    d = ImageDraw.Draw(im)
    y0, y1 = 30, 30 + thick
    tip = 120
    # pointe
    d.polygon([(20, (y0 + y1) / 2), (tip - 30, y0 + 22), (tip - 30, y1 - 22)], fill=CORAL, outline=INK, width=7)
    d.rectangle((tip - 34, y0 + 14, tip + 10, y1 - 14), fill=WHITE, outline=INK, width=7)
    d.rounded_rectangle((tip, y0, length + 20, y1), radius=thick // 2, fill=CORAL, outline=INK, width=8)
    d.rounded_rectangle((tip + 70, y0 + 18, length - 60, y0 + 30), radius=6, fill=(255, 196, 180))
    d.rectangle((length - 110, y0, length - 80, y1), fill=INK)
    return im


def pill(text, size, fill, pad=(46, 22)):
    f = font(size, "600SemiBold")
    tw = f.getlength(text)
    w, h = int(tw + 2 * pad[0]), int(size * 1.25 + 2 * pad[1])
    off = 14
    im = layer(w + off + 8, h + off + 8)
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((4 + off, 4 + off, 4 + off + w, 4 + off + h), radius=h // 2, fill=INK)
    d.rounded_rectangle((4, 4, 4 + w, 4 + h), radius=h // 2, fill=fill, outline=INK, width=8)
    d.text((4 + w / 2, 4 + h / 2 + size * 0.04), text, font=f, anchor="mm", fill=INK)
    return im


def swatches(nums, cell=118):
    off = 14
    w = len(nums) * cell + 40
    h = cell + 40
    im = layer(w + off + 8, h + off + 8)
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((4 + off, 4 + off, 4 + off + w, 4 + off + h), radius=h // 2, fill=INK)
    d.rounded_rectangle((4, 4, 4 + w, 4 + h), radius=h // 2, fill=WHITE, outline=INK, width=8)
    f = font(int(cell * 0.42))
    for i, n in enumerate(nums):
        x = 24 + i * cell
        d.ellipse((x + 8, 32, x + cell - 8, 32 + cell - 16), fill=hex2rgb(LETTERS[i % len(LETTERS)]), outline=INK, width=6)
        d.text((x + cell / 2, 32 + (cell - 16) / 2), str(n), font=f, anchor="mm", fill=INK)
    return im


# --- 3. Le titre contouré -----------------------------------------------------
def title(lines, size=330):
    """Lettres épaisses cernées d'encre, ombre pleine décalée ; COLOR une couleur par lettre."""
    f = font(size)
    stroke, off = 16, 22
    gap = int(size * 0.92)
    widths = [sum(f.getlength(ch) for ch in txt) + 8 * (len(txt) - 1) for txt, _ in lines]
    w = int(max(widths)) + 2 * stroke + off + 40
    h = gap * len(lines) + int(size * 0.35) + off
    im = layer(w, h)
    d = ImageDraw.Draw(im)
    for li, (txt, cols) in enumerate(lines):
        x = (w - off - widths[li]) / 2
        y = 20 + li * gap + size * 0.5
        for i, ch in enumerate(txt):
            col = hex2rgb(cols[i % len(cols)]) if cols else WHITE
            d.text((x + off, y + off), ch, font=f, anchor="lm", fill=INK, stroke_width=stroke, stroke_fill=INK)
            d.text((x, y), ch, font=f, anchor="lm", fill=col, stroke_width=stroke, stroke_fill=INK)
            x += f.getlength(ch) + 8
    return im


# --- 4. La couverture ---------------------------------------------------------
def cover():
    canvas = Image.new("RGBA", (W, H), (*BG, 255))
    d = ImageDraw.Draw(canvas)
    for j, y in enumerate(range(20, H, 64)):  # pois en quinconce
        for x in range(20 + (32 if j % 2 else 0), W, 64):
            d.ellipse((x - 7, y - 7, x + 7, y + 7), fill=DOT)

    # autocollants autour du titre et du héros (fond d'abord, héros par-dessus)
    place(canvas, sticker("montgolfiere", keep=1, bridge=26), 1085, 1210, 330, -8)
    place(canvas, sticker("maison", keep=1), 200, 1230, 360, 7)
    place(canvas, sticker("tasse"), 255, 2250, 380, 8)
    place(canvas, sticker("poisson"), 1060, 2205, 430, -7)
    place(canvas, sticker("fleurs"), 660, 2360, 380, -2)
    hero = sticker("chat", colored=0.55)
    place(canvas, hero, 640, 1640, 860, -3)
    mk = marker()
    place(canvas, mk, 1010, 1930, 520, 32)

    # titre + ruban
    t = title([("PINCH", None), ("COLOR", LETTERS)])
    place(canvas, t, W / 2, 560, 1130, -2)
    place(canvas, pill("coloriage par numéros", 62, (255, 226, 120)), W / 2 + 10, 960, 760, 2)
    place(canvas, swatches([1, 2, 3, 4, 5]), 650, 1170, 440, -3)

    for (x, y, r, c, a) in [(150, 300, 46, "#FFC93C", 0), (1140, 300, 38, "#FFFFFF", 0),
                            (1180, 820, 30, "#6DB8E8", 0), (110, 860, 34, "#FFFFFF", 0),
                            (1190, 1520, 40, "#FFC93C", 0), (90, 1610, 30, "#B79BE0", 0),
                            (640, 2640, 34, "#FFFFFF", 0), (180, 2600, 26, "#FFC93C", 0)]:
        place(canvas, sparkle(r, hex2rgb(c)), x, y, 2 * r + 20, a)
    for (x, y, r, c, a) in [(1150, 2600, 34, "#FF7A5C", 12), (110, 1960, 26, "#FF9FB8", -10),
                            (1130, 1010, 24, "#FF9FB8", 8)]:
        place(canvas, heart(r, hex2rgb(c)), x, y, int(2.6 * r) + 20, a)
    return canvas, t


canvas, t = cover()
canvas.convert("RGB").save(OUT / "collage.jpg", quality=90, optimize=True, progressive=True)
canvas.convert("RGB").resize((1170, 2536), Image.LANCZOS).save(OUT / "splash-ios.png", optimize=True)
logo = t.copy()
logo.thumbnail((1024, 1024), Image.LANCZOS)
logo.save(OUT / "logo.png", optimize=True)
print("écrit :", OUT / "collage.jpg", OUT / "splash-ios.png", OUT / "logo.png")
