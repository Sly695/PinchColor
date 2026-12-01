"""Collection « Bold & Easy » de PinchColor : illustrations originales dessinées par code.

Chaque œuvre existe en deux versions :
  - easy   : gros trait (~10 px), grandes cases, 70 au maximum. Gratuit / découverte.
  - detail : même dessin, chaque grande zone redécoupée en motifs (3 à 4× plus de cases),
             trait plus fin. Réservée à l'accès à vie.

Aucune image source : formes géométriques simples (cercles, ellipses, polygones), d'où des
cases nettes et un trait fermé par construction. Les petits détails (yeux, moustaches,
cordes) sont de l'« encre » : dessinés dans le trait, ce ne sont pas des cases à colorier.

Usage : python scripts/make_bold.py [dossier_sortie] [id ...]   (ids : ne régénérer que ceux-là)
Sortie : <dossier>/<id>/{easy,detail}/regions.json + lines.png + preview.png
         (même format que le pipeline ; niveau calculé avec les mêmes seuils)
"""
import json
import math
import random
import sys
from pathlib import Path

import cv2
import numpy as np
from PIL import Image
from scipy import ndimage
from scipy.spatial import cKDTree

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))
from pipeline.config import Config  # noqa: E402
from pipeline.export import region_path  # noqa: E402
from pipeline.labels import difficulty  # noqa: E402
import make_abstract as abstract  # noqa: E402

OUT = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "samples" / "bold"
S = 2            # trait exporté en 2×
PATH_EPS = 0.8
EASY = {"line": 11, "min_area": 900}     # Bold & Easy : gros trait, pas de miettes
DETAIL = {"line": 5, "min_area": 250}


def hex2rgb(h):
    return tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))


def tint(h, f):
    """Éclaircit (f > 0) ou assombrit (f < 0) une couleur hex."""
    r, g, b = hex2rgb(h)
    if f >= 0:
        r, g, b = (int(c + (255 - c) * f) for c in (r, g, b))
    else:
        r, g, b = (int(c * (1 + f)) for c in (r, g, b))
    return "#%02X%02X%02X" % (r, g, b)


# ----------------------------------------------------------------- la toile de dessin
class Drawing:
    """Une carte de cases (chaque forme peinte devient une case) + une couche d'encre."""

    def __init__(self, w=1000, h=1250):
        self.w, self.h = w, h
        self.lab = np.zeros((h, w), np.int32)
        self.col = {}
        self.ink = np.zeros((h, w), np.uint8)
        self.next = 1
        self._clip = None

    def clip_to(self, ids):
        """Les formes suivantes ne peignent que dans ces cases (paysage vu par une fenêtre…)."""
        self._clip = None if ids is None else list(ids)

    def _paint(self, mask, color):
        if self._clip is not None:
            mask = (mask > 0) & np.isin(self.lab, self._clip)
        k = self.next
        self.next += 1
        self.lab[mask > 0] = k
        self.col[k] = color
        return k

    def _mask(self):
        return np.zeros((self.h, self.w), np.uint8)

    def rect(self, x0, y0, x1, y1, color, r=0):
        m = self._mask()
        if r:
            cv2.rectangle(m, (x0 + r, y0), (x1 - r, y1), 1, -1)
            cv2.rectangle(m, (x0, y0 + r), (x1, y1 - r), 1, -1)
            for cx, cy in ((x0 + r, y0 + r), (x1 - r, y0 + r), (x0 + r, y1 - r), (x1 - r, y1 - r)):
                cv2.circle(m, (cx, cy), r, 1, -1)
        else:
            cv2.rectangle(m, (x0, y0), (x1, y1), 1, -1)
        return self._paint(m, color)

    def ellipse(self, c, axes, color, angle=0):
        m = self._mask()
        cv2.ellipse(m, c, axes, angle, 0, 360, 1, -1)
        return self._paint(m, color)

    def circle(self, c, r, color):
        m = self._mask()
        cv2.circle(m, c, r, 1, -1)
        return self._paint(m, color)

    def poly(self, pts, color):
        m = self._mask()
        cv2.fillPoly(m, [np.array(pts, np.int32)], 1)
        return self._paint(m, color)

    def stroke(self, pts, thickness, color):
        """Une bande épaisse le long d'une ligne (tige, queue, vapeur)."""
        m = self._mask()
        cv2.polylines(m, [np.array(pts, np.int32)], False, 1, thickness)
        for p in (pts[0], pts[-1]):
            cv2.circle(m, tuple(int(v) for v in p), thickness // 2, 1, -1)
        return self._paint(m, color)

    def slice_x(self, k, x_cuts, colors):
        """Découpe la case k en bandes verticales colorées (ballon, rayures)."""
        xs = np.arange(self.w)[None, :]
        region = self.lab == k
        edges = [0] + list(x_cuts) + [self.w]
        for i in range(len(edges) - 1):
            m = region & (xs >= edges[i]) & (xs < edges[i + 1])
            if m.any():
                self._paint(m.astype(np.uint8), colors[i % len(colors)])

    def pie(self, c, axes, start, end, color, angle=0):
        """Portion d'ellipse pleine (demi-chapeau, bol, abat-jour arrondi)."""
        m = self._mask()
        cv2.ellipse(m, tuple(int(v) for v in c), axes, angle, start, end, 1, -1)
        return self._paint(m, color)

    def arch(self, x0, y0, x1, y1, color):
        """Rectangle surmonté d'un demi-cercle (fenêtre cintrée)."""
        m = self._mask()
        r = (x1 - x0) // 2
        cv2.rectangle(m, (x0, y0 + r), (x1, y1), 1, -1)
        cv2.ellipse(m, (x0 + r, y0 + r), (r, r), 0, 180, 360, 1, -1)
        return self._paint(m, color)

    def star(self, c, r, color, points=5):
        pts = []
        for i in range(points * 2):
            a = -math.pi / 2 + i * math.pi / points
            rr = r if i % 2 == 0 else r * 0.48
            pts.append((c[0] + rr * math.cos(a), c[1] + rr * math.sin(a)))
        return self.poly(pts, color)

    def grid(self, k, x_cuts, y_cuts, colors):
        """Découpe la case k en carreaux (damier, patchwork, carrelage)."""
        xs = np.arange(self.w)[None, :]
        ys = np.arange(self.h)[:, None]
        region = self.lab == k
        ex, ey = [0] + list(x_cuts) + [self.w], [0] + list(y_cuts) + [self.h]
        for j in range(len(ey) - 1):
            for i in range(len(ex) - 1):
                m = region & (xs >= ex[i]) & (xs < ex[i + 1]) & (ys >= ey[j]) & (ys < ey[j + 1])
                if m.any():
                    self._paint(m.astype(np.uint8), colors[(i + j) % len(colors)])

    def ink_spark(self, c, r, thickness=5):
        """Petite étincelle à quatre branches, à l'encre."""
        x, y = c
        cv2.line(self.ink, (x - r, y), (x + r, y), 1, thickness)
        cv2.line(self.ink, (x, y - r), (x, y + r), 1, thickness)

    def ink_line(self, pts, thickness=7):
        cv2.polylines(self.ink, [np.array(pts, np.int32)], False, 1, thickness)

    def ink_arc(self, c, axes, start, end, thickness=7, angle=0):
        cv2.ellipse(self.ink, c, axes, angle, start, end, 1, thickness)


def wave(x0, x1, y, amp, period, phase=0, n=60):
    return [(x0 + (x1 - x0) * i / n, y + amp * math.sin((x0 + (x1 - x0) * i / n) / period + phase)) for i in range(n + 1)]


# ----------------------------------------------------------------- les illustrations
def chat():
    d = Drawing()
    d.rect(0, 0, 1000, 800, "#F6D6C8")                     # mur
    d.rect(0, 800, 1000, 1250, "#C98B6B")                  # parquet
    d.rect(110, 110, 430, 470, "#FFFFFF")                  # fenêtre
    for x0, y0 in ((140, 140), (280, 140), (140, 300), (280, 300)):
        d.rect(x0, y0, x0 + 120, y0 + 140, "#BFE3F2")
    d.circle((350, 205), 45, "#FFF3B0")                    # lune dans un carreau
    d.ellipse((520, 1010), (430, 150), "#7FB5A8")          # tapis
    d.ellipse((520, 905), (340, 125), "#E8A0A8")           # coussin
    d.stroke([(760, 880), (840, 820), (830, 740), (770, 720)], 60, "#E08E3C")  # queue
    d.ellipse((560, 800), (240, 150), "#F2A65A")           # corps
    d.ellipse((610, 850), (120, 60), "#F8D7A8")            # ventre
    d.poly([(245, 700), (265, 585), (330, 660)], "#F2A65A")  # oreilles
    d.poly([(345, 655), (405, 580), (425, 690)], "#F2A65A")
    d.poly([(262, 670), (272, 618), (305, 658)], "#F7C6C0")
    d.poly([(360, 655), (397, 615), (407, 672)], "#F7C6C0")
    d.circle((335, 765), 118, "#F2A65A")                   # tête
    d.ellipse((300, 800), (40, 28), "#F8D7A8")             # museau
    d.ellipse((380, 800), (40, 28), "#F8D7A8")
    d.poly([(325, 775), (355, 775), (340, 795)], "#E86A6A")  # nez
    d.ink_arc((290, 745), (28, 14), 10, 170, 8)             # yeux fermés
    d.ink_arc((390, 745), (28, 14), 10, 170, 8)
    for dy in (-12, 8):                                      # moustaches
        d.ink_line([(260, 800 + dy), (195, 790 + 2 * dy)], 5)
        d.ink_line([(420, 800 + dy), (485, 790 + 2 * dy)], 5)
    d.ink_arc((620, 760), (120, 90), 200, 250, 7)           # rayures
    d.ink_arc((680, 780), (120, 90), 200, 245, 7)
    return d


def tasse():
    d = Drawing()
    d.rect(0, 0, 1000, 860, "#F3E1C7")                     # mur
    d.rect(0, 860, 1000, 1250, "#B9805A")                  # table
    d.rect(0, 830, 1000, 875, "#9C6744")                   # bord de table
    d.ellipse((665, 680), (95, 115), "#5B8DB8")            # anse
    d.ellipse((665, 680), (45, 62), "#F3E1C7")
    d.rect(300, 480, 640, 890, "#5B8DB8", r=40)            # mug
    d.rect(300, 640, 640, 710, "#F6F1E8")                  # bande
    d.ellipse((470, 485), (185, 48), "#4E7499")            # bord
    d.ellipse((470, 485), (160, 36), "#6B4226")            # café
    d.circle((445, 790), 38, "#E86A6A")                    # cœur
    d.circle((495, 790), 38, "#E86A6A")
    d.poly([(410, 805), (530, 805), (470, 870)], "#E86A6A")
    for x, ph in ((400, 0), (470, 2), (540, 4)):           # vapeur
        d.stroke([(x + 25 * math.sin(i / 3 + ph), 420 - i * 22) for i in range(10)], 34, "#FFFFFF")
    for (cx, cy, r) in ((800, 960, 95), (170, 990, 85)):  # cookies
        d.circle((cx, cy), r, "#D9A35F")
        for dx, dy in ((-35, -20), (25, -35), (10, 25), (-20, 40), (45, 20)):
            d.circle((cx + dx, cy + dy), 14, "#6B4226")
    d.rect(700, 160, 900, 420, "#FFFFFF")                  # cadre au mur
    d.rect(725, 185, 875, 395, "#F2B5B5")
    d.circle((800, 290), 45, "#FFD166")
    return d


def maison():
    d = Drawing()
    d.rect(0, 0, 1000, 760, "#BFE3F2")                     # ciel
    d.circle((820, 190), 95, "#FFD166")                    # soleil
    for cx, cy, r in ((200, 210, 60), (260, 180, 75), (330, 215, 58)):  # nuage
        d.circle((cx, cy), r, "#FFFFFF")
    d.ellipse((230, 840), (470, 230), "#8CC084")           # collines
    d.ellipse((800, 880), (520, 250), "#6FAF6A")
    d.rect(0, 920, 1000, 1250, "#A7D49B")                  # pré
    d.rect(620, 420, 675, 540, "#9C6744")                  # cheminée
    d.rect(330, 560, 700, 925, "#F4E1B6")                  # murs
    d.poly([(295, 585), (515, 390), (735, 585)], "#D9534F")  # toit
    d.rect(475, 750, 560, 925, "#6B4226", r=20)            # porte
    d.rect(370, 640, 455, 715, "#FFF3B0")                  # fenêtres
    d.rect(590, 640, 675, 715, "#FFF3B0")
    d.poly([(475, 925), (560, 925), (650, 1250), (390, 1250)], "#E8D5B0")  # chemin
    d.rect(825, 700, 870, 925, "#8B5A3C")                  # arbre
    d.circle((848, 640), 115, "#4F9D69")
    for x, c in ((140, "#F28FAD"), (230, "#FFD166"), (720, "#B18FD8")):  # fleurs
        d.circle((x, 1060), 32, c)
    return d


def fleurs():
    d = Drawing()
    d.rect(0, 0, 1000, 1010, "#E6F2E6")                    # mur
    d.rect(0, 1010, 1000, 1250, "#D8B38A")                 # étagère
    centers = [(320, 380), (500, 270), (690, 410)]
    for c in centers:                                       # tiges
        d.stroke([(500, 770), ((500 + c[0]) // 2, (770 + c[1]) // 2 + 40), c], 24, "#5E9E5A")
    d.ellipse((410, 620), (95, 42), "#6DBA6A", angle=-30)  # feuilles
    d.ellipse((600, 600), (95, 42), "#6DBA6A", angle=30)
    d.ellipse((560, 700), (80, 36), "#6DBA6A", angle=-15)
    for c, petal, heart in zip(centers, ("#F28FAD", "#F6C85F", "#B18FD8"), ("#FFE38A", "#E86A6A", "#FFE38A")):
        for i in range(6):                                  # pétales
            a = i * math.pi / 3
            d.ellipse((int(c[0] + 62 * math.cos(a)), int(c[1] + 62 * math.sin(a))), (52, 34), petal, angle=int(math.degrees(a)))
        d.circle(c, 45, heart)
    d.rect(340, 740, 660, 805, "#E08A63", r=10)            # bord du pot
    d.poly([(365, 805), (635, 805), (595, 1030), (405, 1030)], "#D9734E")  # pot
    d.circle((500, 915), 40, "#F3E1C7")                    # motif du pot
    return d


def montgolfiere():
    d = Drawing()
    for i, c in enumerate(("#CDEBF7", "#A9DCF2", "#86CBEA")):  # ciel en bandes
        d.rect(0, i * 330, 1000, (i + 1) * 330 + 10, c)
    d.ellipse((760, 1150), (520, 220), "#8CC084")          # colline
    d.ellipse((180, 1180), (420, 180), "#6FAF6A")
    for cx, cy in ((170, 230), (830, 520)):                # nuages
        for dx, r in ((-60, 50), (0, 68), (65, 48)):
            d.circle((cx + dx, cy), r, "#FFFFFF")
    b = d.ellipse((500, 430), (255, 300), "#E86A6A")      # ballon en fuseaux
    d.slice_x(b, (330, 420, 500, 580, 670), ("#E86A6A", "#FFD166", "#5B8DB8", "#FFD166", "#E86A6A", "#FFD166"))
    d.poly([(410, 715), (590, 715), (565, 790), (435, 790)], "#F4A261")  # jupe
    d.rect(445, 870, 555, 960, "#8B5A3C", r=12)           # nacelle
    for x0, x1 in ((440, 455), (560, 545)):                # cordes
        d.ink_line([(x0, 790), (x1, 870)], 6)
    return d


def poisson():
    d = Drawing()
    ys = [0, 330, 700, 1050]
    cols = ("#B8E3EC", "#86CFE0", "#5BB4CC")
    for i in range(3):                                      # eau en vagues
        top = wave(0, 1000, ys[i], 0 if i == 0 else 22, 70, i)
        bot = wave(1000, 0, ys[i + 1], 22, 70, i + 1)
        d.poly(top + bot, cols[i])
    d.rect(0, 1050, 1000, 1250, "#F1DDA8")                 # sable
    for x, ph in ((140, 0), (240, 2), (860, 1)):           # algues
        d.stroke([(x + 30 * math.sin(i / 2 + ph), 1180 - i * 45) for i in range(9)], 42, "#4F9D69")
    d.poly([(700, 560), (880, 420), (850, 560), (880, 700)], "#FFD166")  # queue
    d.poly([(410, 430), (520, 320), (590, 440)], "#FFD166")  # nageoires
    d.poly([(430, 690), (520, 780), (560, 680)], "#FFD166")
    fish = d.ellipse((470, 560), (265, 150), "#3FB8AF")   # corps (poisson tropical générique)
    d.slice_x(fish, (390, 450, 560, 620), ("#3FB8AF", "#FFD166", "#3FB8AF", "#B18FD8", "#3FB8AF"))
    d.circle((310, 525), 36, "#FFFFFF")                    # œil
    d.circle((300, 525), 17, "#2E3A59")
    for cx, cy, r in ((230, 360, 26), (200, 280, 34), (240, 190, 22), (700, 240, 30)):  # bulles
        d.circle((cx, cy), r, "#E8F7FB")
    d.ink_arc((240, 590), (40, 22), 20, 100, 7)            # bouche
    return d


# ----------------------------------------------------------------- versions et export
def subdivide(lab, col, rng, cell_px, min_zone=50000):
    """Version détaillée : chaque GRANDE zone (fond, tapis, ciel… > min_zone px²) est
    redécoupée en cellules (Voronoï) aux tons alternés (couleur d'origine et deux teintes
    voisines). Les sujets plus petits (une tête, une fleur) restent entiers et lisibles."""
    out = lab.copy()
    newcol = dict(col)
    nxt = int(lab.max()) + 1
    for k in np.unique(lab[lab > 0]):
        ys, xs = np.nonzero(lab == k)
        area = len(xs)
        n = int(area / cell_px)
        if area < min_zone or n < 2:
            continue
        idx = rng.sample(range(area), min(n, area))
        seeds = np.stack([xs[idx], ys[idx]], 1)
        _, which = cKDTree(seeds).query(np.stack([xs, ys], 1))
        shades = (col[k], tint(col[k], 0.22), tint(col[k], -0.12))
        for j in range(len(seeds)):
            m = which == j
            out[ys[m], xs[m]] = nxt
            newcol[nxt] = shades[j % 3]
            nxt += 1
    return out, newcol


def subdivide_diamonds(lab, col, size=110, min_zone=60000):
    """Version détaillée des scènes : chaque grande zone (mur, sol, placard…) reçoit un motif
    de papier peint en losanges, deux tons alternés. Plus proche d'une page de cahier de
    coloriage que le Voronoï ; les objets plus petits restent entiers."""
    out = lab.copy()
    newcol = dict(col)
    nxt = int(lab.max()) + 1
    h, w = lab.shape
    yy, xx = np.mgrid[0:h, 0:w]
    u = np.floor((xx + yy) / size).astype(np.int32)
    v = np.floor((xx - yy) / size).astype(np.int32)
    tile = (u - u.min()) * 10_000 + (v - v.min())
    for k in np.unique(lab[lab > 0]):
        zone = lab == k
        if zone.sum() < min_zone or col[k].upper() == "#FFFFFF":   # cadres blancs : laissés unis
            continue
        alt = tint(col[k], 0.25) if hex2rgb(col[k])[0] < 235 else tint(col[k], -0.08)
        for t in np.unique(tile[zone]):
            m = zone & (tile == t)
            out[m] = nxt
            newcol[nxt] = alt if (t // 10_000 + t % 10_000) % 2 else col[k]
            nxt += 1
    return out, newcol


def export(dst: Path, lab, col, ink, opts):
    dst.mkdir(parents=True, exist_ok=True)
    abstract.MIN_AREA = opts["min_area"]
    lab, col = abstract.tidy(lab, col)
    h, w = lab.shape
    lw = opts["line"]
    edge = np.zeros((h, w), np.uint8)
    edge[:, 1:] |= (lab[:, 1:] != lab[:, :-1])
    edge[1:, :] |= (lab[1:, :] != lab[:-1, :])
    edge[0, :] = edge[-1, :] = edge[:, 0] = edge[:, -1] = 1
    k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (lw, lw))
    lines = cv2.dilate(edge, k) | ink
    strict = np.where(lines > 0, 0, lab)

    used = sorted(set(col.values()), key=lambda c: -int(cv2.cvtColor(np.uint8([[hex2rgb(c)]]), cv2.COLOR_RGB2LAB)[0, 0, 0]))
    num = {c: i + 1 for i, c in enumerate(used)}
    regions, radii = [], {}
    boxes, boxes_f = ndimage.find_objects(strict), ndimage.find_objects(lab)
    for i in range(1, lab.max() + 1):
        if boxes_f[i - 1] is None:
            continue
        b = boxes[i - 1] if i - 1 < len(boxes) else None
        if b is None:
            fy, fx = boxes_f[i - 1]
            y, x, rr = (fy.start + fy.stop) // 2, (fx.start + fx.stop) // 2, 0.0
        else:
            sy, sx = b
            m = (strict[sy, sx] == i).astype(np.uint8)
            dist = cv2.distanceTransform(np.pad(m, 1), cv2.DIST_L2, 5)[1:-1, 1:-1]
            y, x = np.unravel_index(dist.argmax(), dist.shape)
            y, x, rr = y + sy.start, x + sx.start, float(dist.max())
        fy, fx = boxes_f[i - 1]
        radii[i] = {"r": rr, "area": int((lab[fy, fx] == i).sum())}
        size = 0.0 if rr < 3 else min(24.0, 1.3 * rr)
        regions.append({"id": i, "color": num[col[i]], "label": {"x": int(x), "y": int(y), "size": round(size, 1)},
                        "path": region_path(lab[fy, fx] == i, fx.start, fy.start, PATH_EPS)})

    # trait en 2× (bords recalculés + encre)
    big = cv2.resize(lab.astype(np.float32), (w * S, h * S), interpolation=cv2.INTER_NEAREST).astype(np.int32)
    e2 = np.zeros(big.shape, np.uint8)
    e2[:, 1:] |= (big[:, 1:] != big[:, :-1])
    e2[1:, :] |= (big[1:, :] != big[:-1, :])
    e2[0, :] = e2[-1, :] = e2[:, 0] = e2[:, -1] = 1
    e2 = cv2.dilate(e2, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (lw * S, lw * S)))
    e2 |= cv2.resize(ink, (w * S, h * S), interpolation=cv2.INTER_NEAREST)
    alpha = (cv2.GaussianBlur(e2.astype(np.float32), (3, 3), 0) * 255).clip(0, 255).astype(np.uint8)
    rgba = np.zeros((h * S, w * S, 4), np.uint8)
    rgba[..., :3] = 30
    rgba[..., 3] = alpha
    Image.fromarray(rgba).save(dst / "lines.png", optimize=True)

    prev = np.zeros((h, w, 3), np.uint8)
    for i, c in col.items():
        prev[lab == i] = hex2rgb(c)
    prev[lines > 0] = (30, 30, 30)
    Image.fromarray(prev).save(dst / "preview.png")

    diff = difficulty(radii, Config(width=w))
    json.dump({"width": w, "height": h, "lineart": "lines.png", "difficulty": diff,
               "palette": {str(num[c]): c for c in used}, "regions": regions},
              open(dst / "regions.json", "w"), separators=(",", ":"))
    return len(regions), len(used), diff["level"]


def abstract_drawing(motif, params):
    """Les motifs abstraits (vitrail, mandala, vagues, arabesques), au format Drawing."""
    rng = random.Random(f"{motif}-toile")
    pal = abstract.PALETTES[motif]
    fn = {"vitrail": abstract.vitrail, "mandala": abstract.mandala, "vagues": abstract.vagues,
          "arabesques": abstract.arabesques}[motif]
    lab, col = fn(*params, rng, pal) if isinstance(params, tuple) else fn(params, rng, pal)
    d = Drawing(lab.shape[1], lab.shape[0])
    d.lab, d.col = lab.astype(np.int32), col
    return d


ILLUSTRATIONS = {"chat": chat, "tasse": tasse, "maison": maison, "fleurs": fleurs,
                 "montgolfiere": montgolfiere, "poisson": poisson}
# motifs abstraits : (paramètres Bold & Easy, paramètres détaillés)
ABSTRACTS = {
    "vitrail": (40, 160),
    "mandala": ((4, 6), (7, 8)),
    "vagues": ((5, 2), (11, 5)),
    "arabesques": (6, 12),
}

if __name__ == "__main__":
    from bold_scenes import SCENES  # scènes cosy (coin lecture, serre, cuisine, sieste)
    ILLUSTRATIONS = {**SCENES, **ILLUSTRATIONS}
    only = set(sys.argv[2:])
    for name, fn in ILLUSTRATIONS.items():
        if only and name not in only:
            continue
        d = fn()
        n, c, lv = export(OUT / name / "easy", d.lab, d.col, d.ink, EASY)
        if name in SCENES:
            lab, col = subdivide_diamonds(d.lab, d.col)
        else:
            lab, col = subdivide(d.lab, d.col, random.Random(name), cell_px=7000)
        n2, c2, lv2 = export(OUT / name / "detail", lab, col, d.ink, DETAIL)
        print(f"{name:13s} easy {n:3d} cases {c:2d} coul. ({lv:9s}) | détaillé {n2:3d} cases {c2:2d} coul. ({lv2})")
    for motif, (easy_p, detail_p) in ABSTRACTS.items():
        if only and motif not in only:
            continue
        d = abstract_drawing(motif, easy_p)
        n, c, lv = export(OUT / motif / "easy", d.lab, d.col, d.ink, EASY)
        d2 = abstract_drawing(motif, detail_p)
        n2, c2, lv2 = export(OUT / motif / "detail", d2.lab, d2.col, d2.ink, DETAIL)
        print(f"{motif:13s} easy {n:3d} cases {c:2d} coul. ({lv:9s}) | détaillé {n2:3d} cases {c2:2d} coul. ({lv2})")
