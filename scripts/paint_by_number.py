"""Image -> coloriage par numéros.

Usage: python paint_by_number.py input.png out_dir [n_colors] [width]
Produit: template.png (contours + numéros), preview.png (rendu colorié),
palette.png (légende), regions.json (données pour l'app).
"""
import json
import sys
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from sklearn.cluster import KMeans

src, out = Path(sys.argv[1]), Path(sys.argv[2])
N_COLORS = int(sys.argv[3]) if len(sys.argv) > 3 else 24
WIDTH = int(sys.argv[4]) if len(sys.argv) > 4 else 1000
MIN_AREA = 150  # px : zones plus petites fusionnées avec la voisine
out.mkdir(parents=True, exist_ok=True)

# 1. Chargement + lissage (garde les bords nets, aplatit le grain)
img = np.array(Image.open(src).convert("RGB"))
h0, w0 = img.shape[:2]
H = int(h0 * WIDTH / w0)
img = cv2.resize(img, (WIDTH, H), interpolation=cv2.INTER_AREA)
smooth = img
for _ in range(3):
    smooth = cv2.bilateralFilter(smooth, 9, 40, 9)
smooth = cv2.medianBlur(smooth, 5)

# 1b. Trait d'animé : pixels sombres et fins -> gardés comme lignes, pas comme zones
gray = cv2.cvtColor(img, cv2.COLOR_RGB2GRAY)
dark = (gray < 70).astype(np.uint8)
# un trait n'en est un que s'il passe sur une zone claire (visage, peau...)
local = cv2.blur(gray, (21, 21))
dark &= (local > 95).astype(np.uint8)
thick = cv2.morphologyEx(dark, cv2.MORPH_OPEN, np.ones((7, 7), np.uint8))  # aplats noirs (cheveux, chaussures)
lineart = ((dark - thick) > 0).astype(np.uint8)
n, comp, st, _ = cv2.connectedComponentsWithStats(lineart, connectivity=8)
keep = np.isin(comp, np.where(st[:, cv2.CC_STAT_AREA] >= 25)[0][1:])
lineart = keep.astype(np.uint8)
smooth = cv2.inpaint(smooth, cv2.dilate(lineart, np.ones((3, 3), np.uint8)), 3, cv2.INPAINT_TELEA)

# 2. Quantification couleurs en espace Lab (perceptuel)
# images sombres : on éclaircit pour le découpage (les nuances de noir comptent moins)
gamma = 0.6 if gray.mean() < 70 else 1.0
lifted = (255 * (smooth / 255.0) ** gamma).astype(np.uint8)
lab = cv2.cvtColor(lifted, cv2.COLOR_RGB2LAB).reshape(-1, 3).astype(np.float32)
sample = lab[np.random.default_rng(0).choice(len(lab), 60000, replace=False)]
km = KMeans(N_COLORS, n_init=4, random_state=0).fit(sample)
labels = km.predict(lab).reshape(H, W := WIDTH)
# fusion des couleurs indiscernables à l'oeil (distance Lab < 12)
cent = km.cluster_centers_
remap = list(range(N_COLORS))
for i in range(N_COLORS):
    for j in range(i):
        if remap[j] == j and np.linalg.norm(cent[i] - cent[j]) < 12:
            remap[i] = j
            break
labels = np.array(remap)[labels]
labels = cv2.medianBlur(labels.astype(np.uint8), 5).astype(np.int32)

# 3. Composantes connexes, puis fusion des petites zones
def components(lbl):
    regions = np.zeros_like(lbl)
    nxt = 0
    for c in np.unique(lbl):
        n, comp = cv2.connectedComponents((lbl == c).astype(np.uint8), connectivity=4)
        m = comp > 0
        regions[m] = comp[m] + nxt
        nxt += n - 1
    return regions

kernel = np.ones((3, 3), np.uint8)
for _ in range(6):
    regions = components(labels)
    areas = np.bincount(regions.ravel())
    small = np.where(areas < MIN_AREA)[0]
    small = small[areas[small] > 0]
    if len(small) == 0:
        break
    for r in small:
        m = (regions == r).astype(np.uint8)
        ring = cv2.dilate(m, kernel) - m
        neigh = labels[ring > 0]
        if len(neigh):
            labels[m > 0] = np.bincount(neigh).argmax()
regions = components(labels)

# 4. Palette finale = couleur moyenne réelle de chaque cluster
palette = np.zeros((N_COLORS, 3), np.uint8)
for c in range(N_COLORS):
    m = labels == c
    if m.any():
        palette[c] = smooth[m].mean(0)
used = [c for c in range(N_COLORS) if (labels == c).any()]
# numéros triés du plus clair au plus foncé
used.sort(key=lambda c: -km.cluster_centers_[c][0])
num_of = {c: i + 1 for i, c in enumerate(used)}

# 5. Contours
edges = np.zeros((H, W), bool)
edges[:, 1:] |= regions[:, 1:] != regions[:, :-1]
edges[1:, :] |= regions[1:, :] != regions[:-1, :]

# 6. Rendu à 2x pour des numéros lisibles
S = 2
tpl = np.full((H * S, W * S, 3), 255, np.uint8)
e2 = cv2.resize(edges.astype(np.uint8), (W * S, H * S), interpolation=cv2.INTER_NEAREST)
tpl[e2 > 0] = (170, 170, 170)
l2 = cv2.resize(lineart, (W * S, H * S), interpolation=cv2.INTER_NEAREST)
tpl[l2 > 0] = (40, 40, 40)
tpl_img = Image.fromarray(tpl)
draw = ImageDraw.Draw(tpl_img)
font_path = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"

data = []
for r in np.unique(regions):
    m = (regions == r).astype(np.uint8)
    c = int(labels[m > 0][0])
    dist = cv2.distanceTransform(np.pad(m, 1), cv2.DIST_L2, 5)[1:-1, 1:-1]
    y, x = np.unravel_index(dist.argmax(), dist.shape)
    rad = dist[y, x]
    data.append({"id": int(r), "color": num_of[c], "x": int(x), "y": int(y)})
    if rad < 3:
        continue  # trop étroit pour un numéro (l'app le montre au zoom)
    size = int(min(max(rad * S * 0.9, 9), 26))
    font = ImageFont.truetype(font_path, size)
    draw.text((x * S, y * S), str(num_of[c]), fill=(90, 90, 90), font=font, anchor="mm")
tpl_img.save(out / "template.png")

# Aperçu colorié
prev = palette[labels].astype(np.uint8)
prev[lineart > 0] = (25, 25, 25)
Image.fromarray(prev).save(out / "preview.png")

# Légende
cols = 6
cell = 110
rows = -(-len(used) // cols)
leg = Image.new("RGB", (cols * cell, rows * cell), "white")
d = ImageDraw.Draw(leg)
f = ImageFont.truetype(font_path, 30)
for c in used:
    i = num_of[c] - 1
    x0, y0 = (i % cols) * cell, (i // cols) * cell
    col = tuple(int(v) for v in palette[c])
    d.ellipse((x0 + 10, y0 + 10, x0 + cell - 10, y0 + cell - 10), fill=col, outline=(120, 120, 120), width=2)
    lum = 0.3 * col[0] + 0.59 * col[1] + 0.11 * col[2]
    d.text((x0 + cell / 2, y0 + cell / 2), str(i + 1), fill="black" if lum > 128 else "white", font=f, anchor="mm")
leg.save(out / "palette.png")

json.dump({"width": W, "height": H,
           "palette": {num_of[c]: "#%02x%02x%02x" % tuple(int(v) for v in palette[c]) for c in used},
           "regions": data}, open(out / "regions.json", "w"))
print(f"{len(used)} couleurs, {len(data)} zones, {W}x{H}")
