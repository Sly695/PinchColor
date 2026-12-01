"""Coloriage par numéros basé sur les TRAITS du dessin.

1. On extrait le line art (traits sombres) de l'illustration.
2. Chaque espace fermé entre les traits = une case.
3. Chaque case reçoit sa couleur dominante, ramenée à une palette de N couleurs.

Usage: python paint_by_lines.py input.png out_dir [n_colors] [width] [shading 0/1]
"""
import json
import sys
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from sklearn.cluster import KMeans

src, out = Path(sys.argv[1]), Path(sys.argv[2])
N_COLORS = int(sys.argv[3]) if len(sys.argv) > 3 else 20
WIDTH = int(sys.argv[4]) if len(sys.argv) > 4 else 1000
SHADING = int(sys.argv[5]) if len(sys.argv) > 5 else 1  # ombres cel-shading en cases
MIN_AREA = 40
out.mkdir(parents=True, exist_ok=True)

img = np.array(Image.open(src).convert("RGB"))
h0, w0 = img.shape[:2]
H = int(h0 * WIDTH / w0)
img = cv2.resize(img, (WIDTH, H), interpolation=cv2.INTER_AREA)
W = WIDTH
gray = cv2.cvtColor(img, cv2.COLOR_RGB2GRAY)

# --- 1. Line art ---------------------------------------------------------
# trait = pixel nettement plus sombre que son voisinage, ou très sombre
adapt = cv2.adaptiveThreshold(gray, 255, cv2.ADAPTIVE_THRESH_MEAN_C,
                              cv2.THRESH_BINARY_INV, 15, 18)
lines = ((adapt > 0) | (gray < 45)).astype(np.uint8)
# les grands aplats noirs (fond, cheveux noirs) sont des zones, pas des traits
fills = cv2.morphologyEx(lines, cv2.MORPH_OPEN, np.ones((9, 9), np.uint8))
fills = cv2.dilate(fills, np.ones((3, 3), np.uint8)) & lines
lines = lines & (1 - fills)
# enlever les poussières (étoiles, grain)
n, comp, st, _ = cv2.connectedComponentsWithStats(lines, connectivity=8)
lines = np.isin(comp, np.where(st[:, cv2.CC_STAT_AREA] >= 30)[0][1:]).astype(np.uint8)

# frontières d'ombre (cel-shading) : changement de couleur net sans trait
barrier = lines.copy()
if SHADING:
    smooth = cv2.bilateralFilter(img, 9, 50, 9)
    lab = cv2.cvtColor(smooth, cv2.COLOR_RGB2LAB)
    edges = cv2.Canny(lab[:, :, 0], 40, 90) | cv2.Canny(lab[:, :, 1], 30, 60) | cv2.Canny(lab[:, :, 2], 30, 60)
    barrier |= (edges > 0).astype(np.uint8)
# un léger épaississement referme les petites coupures du trait
barrier = cv2.dilate(barrier, np.ones((2, 2), np.uint8))

# --- 2. Cases = espaces fermés entre les traits --------------------------
n, regions = cv2.connectedComponents((1 - barrier).astype(np.uint8), connectivity=4)
areas = np.bincount(regions.ravel(), minlength=n)
regions[areas[regions] < MIN_AREA] = 0  # trop petites -> absorbées par le trait
# les pixels de trait / petites cases sont rattachés à la case voisine (pour la couleur)
filled = regions.copy()
for _ in range(12):
    if (filled == 0).sum() == 0:
        break
    grown = cv2.dilate(filled.astype(np.float32), np.ones((3, 3), np.uint8)).astype(np.int32)
    filled = np.where(filled == 0, grown, filled)

# --- 3. Couleur de chaque case -> palette -------------------------------
ids = np.unique(regions[regions > 0])
lab_img = cv2.cvtColor(img, cv2.COLOR_RGB2LAB).reshape(-1, 3).astype(np.float32)
flat = regions.ravel()
order = np.argsort(flat)
starts = np.searchsorted(flat[order], ids)
ends = np.searchsorted(flat[order], ids, side="right")
reg_lab = np.array([np.median(lab_img[order[s:e]], axis=0) for s, e in zip(starts, ends)])
reg_area = ends - starts
km = KMeans(min(N_COLORS, len(ids)), n_init=6, random_state=0).fit(reg_lab, sample_weight=np.sqrt(reg_area))
reg_col = km.labels_
pal = cv2.cvtColor(km.cluster_centers_.clip(0, 255).astype(np.uint8).reshape(-1, 1, 3), cv2.COLOR_LAB2RGB).reshape(-1, 3)
# fusion des couleurs indiscernables
cent = km.cluster_centers_
remap = list(range(len(cent)))
for i in range(len(cent)):
    for j in range(i):
        if remap[j] == j and np.linalg.norm(cent[i] - cent[j]) < 10:
            remap[i] = j
            break
reg_col = np.array(remap)[reg_col]
used = sorted(set(reg_col), key=lambda c: -cent[c][0])
num_of = {c: i + 1 for i, c in enumerate(used)}
col_of_region = np.zeros(regions.max() + 1, int)
col_of_region[ids] = reg_col

# --- 4. Rendu -------------------------------------------------------------
S = 2
font_path = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
line_big = cv2.resize(lines, (W * S, H * S), interpolation=cv2.INTER_LINEAR)
bounds = np.zeros((H, W), bool)
bounds[:, 1:] |= filled[:, 1:] != filled[:, :-1]
bounds[1:, :] |= filled[1:, :] != filled[:-1, :]
bounds_big = cv2.resize(bounds.astype(np.uint8), (W * S, H * S), interpolation=cv2.INTER_NEAREST)

tpl = np.full((H * S, W * S, 3), 255, np.uint8)
tpl[bounds_big > 0] = (175, 175, 175)   # cases (ombres) en gris clair
tpl[line_big > 0] = (30, 30, 30)         # trait du dessin en noir
tpl_img = Image.fromarray(tpl)
draw = ImageDraw.Draw(tpl_img)
data = []
for r in ids:
    m = (regions == r).astype(np.uint8)
    dist = cv2.distanceTransform(np.pad(m, 1), cv2.DIST_L2, 5)[1:-1, 1:-1]
    y, x = np.unravel_index(dist.argmax(), dist.shape)
    num = num_of[col_of_region[r]]
    data.append({"id": int(r), "color": num, "x": int(x), "y": int(y)})
    if dist[y, x] < 3:
        continue
    size = int(min(max(dist[y, x] * S * 0.9, 9), 26))
    draw.text((x * S, y * S), str(num), fill=(110, 110, 110),
              font=ImageFont.truetype(font_path, size), anchor="mm")
tpl_img.save(out / "template.png")

prev = pal[col_of_region[filled]].astype(np.uint8)
prev[lines > 0] = (20, 20, 20)
Image.fromarray(prev).save(out / "preview.png")

cols, cell = 6, 110
leg = Image.new("RGB", (cols * cell, -(-len(used) // cols) * cell), "white")
d = ImageDraw.Draw(leg)
f = ImageFont.truetype(font_path, 30)
for c in used:
    i = num_of[c] - 1
    x0, y0 = (i % cols) * cell, (i // cols) * cell
    col = tuple(int(v) for v in pal[c])
    d.ellipse((x0 + 10, y0 + 10, x0 + cell - 10, y0 + cell - 10), fill=col, outline=(120, 120, 120), width=2)
    lum = 0.3 * col[0] + 0.59 * col[1] + 0.11 * col[2]
    d.text((x0 + cell / 2, y0 + cell / 2), str(i + 1), fill="black" if lum > 128 else "white", font=f, anchor="mm")
leg.save(out / "palette.png")
Image.fromarray(np.where(lines[..., None] > 0, 0, 255).astype(np.uint8).repeat(3, 2)).save(out / "lineart.png")

json.dump({"width": W, "height": H,
           "palette": {num_of[c]: "#%02x%02x%02x" % tuple(int(v) for v in pal[c]) for c in used},
           "regions": data}, open(out / "regions.json", "w"))
print(f"{len(used)} couleurs, {len(ids)} cases, {W}x{H}")
