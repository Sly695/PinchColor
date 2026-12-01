"""Œuvres abstraites générées par code : la collection « Atelier Toile ».

Créations originales (aucune image source, aucune IA) : chaque motif est une partition
du plan calculée géométriquement, donc des cases nettes et un trait fermé par construction.
Une version par motif ; son niveau (facile / moyen / difficile) est calculé comme pour le pipeline.

Motifs : vitrail (cellules de Voronoï, plomb épais), mandala (anneaux de pétales
symétriques), vagues (bandes ondulées et soleil), arabesques (tuiles de Truchet).

Usage : python scripts/make_abstract.py [dossier_sortie]
Sortie : <dossier>/<motif>/regions.json + lines.png + preview.png
         (même format que le pipeline : label {x, y, size}, path SVG exact)
"""
import json
import math
import sys
from pathlib import Path

import cv2
import numpy as np
from PIL import Image
from scipy import ndimage
from scipy.spatial import cKDTree

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from pipeline.config import Config  # noqa: E402
from pipeline.export import region_path as exact_path  # noqa: E402  contours exacts, partagés avec le pipeline
from pipeline.labels import difficulty  # noqa: E402  mêmes seuils de niveau que le pipeline

OUT = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parent.parent / "samples" / "abstract"
W, H = 1000, 1400  # portrait, adapté au téléphone
S = 2              # trait exporté en 2×
PATH_EPS = 0.8
MIN_AREA = 350     # en dessous, la case est fusionnée avec sa voisine
YY, XX = np.mgrid[0:H, 0:W].astype(np.float32)


def hex2rgb(h):
    return tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))


# --- Les motifs : chacun renvoie (label map int32 1..n, couleur de palette par label) ------
def vitrail(n_cells, rng, palette):
    # points sur une grille jitterée : cellules de taille régulière, aspect organique
    cols = max(2, round(math.sqrt(n_cells * W / H)))
    rows = max(2, round(n_cells / cols))
    pts = []
    for j in range(rows):
        for i in range(cols):
            pts.append(((i + 0.5 + rng.uniform(-0.38, 0.38)) * W / cols,
                        (j + 0.5 + rng.uniform(-0.38, 0.38)) * H / rows))
    pts = np.array(pts)
    _, idx = cKDTree(pts).query(np.stack([XX.ravel(), YY.ravel()], 1))
    lab = idx.reshape(H, W).astype(np.int32) + 1
    # couleurs : chaudes au centre (rosace), froides vers les bords, un peu de hasard
    cx, cy = W / 2, H * 0.45
    dmax = math.hypot(W / 2, H * 0.55)
    col = {}
    for k, (x, y) in enumerate(pts, 1):
        t = math.hypot(x - cx, y - cy) / dmax + rng.uniform(-0.12, 0.12)
        zone = palette[min(len(palette) - 1, max(0, int(t * len(palette))))]
        col[k] = zone if rng.random() > 0.2 else rng.choice(palette)
    return lab, col


def mandala(rings, base_sectors, rng, palette):
    cx, cy = W / 2, H / 2
    dx, dy = XX - cx, YY - cy
    r = np.hypot(dx, dy)
    th = np.arctan2(dy, dx) + math.pi  # 0..2π
    rmax = W * 0.47
    lab = np.zeros((H, W), np.int32)
    col = {}
    nxt = 1
    ring_of = np.full((H, W), rings, np.int32)  # « rings » = hors du mandala
    petals = [base_sectors * (1 + k // 2) for k in range(rings)]
    for k in range(rings - 1, -1, -1):
        rk = rmax * (k + 1) / rings
        amp = 0.06 if k % 2 else 0.0  # un anneau sur deux en pétales
        bound = rk * (1 + amp * np.cos(petals[k] * th))
        ring_of[r <= bound] = k
    for k in range(rings):
        m = ring_of == k
        s = petals[k] if k else 1
        off = (math.pi / s) * (k % 2)
        sec = np.floor(((th + off) % (2 * math.pi)) / (2 * math.pi) * s).astype(np.int32)
        pattern = rng.choice([2, 3]) if s % 6 == 0 else 2
        cols_k = rng.sample(palette, pattern)
        for j in range(s):
            mm = m & (sec == j)
            lab[mm] = nxt
            col[nxt] = cols_k[j % pattern]
            nxt += 1
    # le fond : 8 grands secteurs, en deux tons
    bg = ring_of == rings
    sec = np.floor(th / (2 * math.pi) * 8).astype(np.int32)
    bgc = rng.sample(palette, 2)
    for j in range(8):
        lab[bg & (sec == j)] = nxt
        col[nxt] = bgc[j % 2]
        nxt += 1
    return lab, col


def vagues(bands, splits, rng, palette):
    sky_n = max(2, bands // 3)
    sea_top = H * 0.38
    lab = np.zeros((H, W), np.int32)
    col = {}
    nxt = 1
    light, sea, warm = palette[:3], palette[3:7], palette[7:]
    # ciel : bandes horizontales légèrement courbes
    sky_b = [sea_top * (i + 1) / sky_n + 18 * np.sin(XX / 160 + i) for i in range(sky_n)]
    band = np.zeros((H, W), np.int32)
    for b in sky_b:
        band += (YY > b).astype(np.int32)
    # mer : vagues sinusoïdales
    sea_n = bands
    for i in range(sea_n):
        base = sea_top + (H - sea_top) * (i + 1) / (sea_n + 1)
        a = 14 + 26 * (i + 1) / sea_n
        wave = base + a * np.sin(XX / (55 + 10 * (i % 3)) + rng.uniform(0, 6.28)) \
            + 0.35 * a * np.sin(XX / 23 + rng.uniform(0, 6.28))
        band += (YY > wave).astype(np.int32)
    # coupes verticales ondulées : chaque bande devient des cellules
    xs = np.zeros((H, W), np.int32)
    for j in range(splits):
        c = W * (j + 1) / (splits + 1) + rng.uniform(-40, 40)
        xs += (XX > c + 25 * np.sin(YY / 45 + j)).astype(np.int32)
    key = band * 1000 + xs
    # soleil couchant (3 anneaux) par-dessus le ciel
    sun = np.hypot(XX - W * 0.68, YY - sea_top * 0.62)
    rs = W * 0.17
    for q, rr in enumerate((rs, rs * 0.68, rs * 0.36)):
        key[(sun <= rr) & (YY < sea_top)] = 900000 + q
    for k in np.unique(key):
        lab[key == k] = nxt
        if k >= 900000:
            col[nxt] = warm[(k - 900000) % len(warm)]
        else:
            b = k // 1000
            if b < sky_n:
                col[nxt] = light[(b + k % 2) % len(light)] if b < sky_n - 1 else warm[k % len(warm)]
            else:
                depth = (b - sky_n) / max(1, sea_n)
                if b - sky_n < 2 and rng.random() < 0.25:  # écume sur les premières crêtes seulement
                    col[nxt] = rng.choice(light[1:])
                else:
                    col[nxt] = sea[min(len(sea) - 1, int(depth * len(sea)))]
        nxt += 1
    return lab, col


def arabesques(cols_n, rng, palette):
    cell = W / cols_n
    rows_n = math.ceil(H / cell)
    barrier = np.zeros((H, W), np.uint8)
    rad = int(round(cell / 2))
    for j in range(rows_n):
        for i in range(cols_n):
            x0, y0 = int(i * cell), int(j * cell)
            x1, y1 = int((i + 1) * cell), int((j + 1) * cell)
            if rng.random() < 0.5:
                corners = ((x0, y0, 0), (x1, y1, 180))
            else:
                corners = ((x1, y0, 90), (x0, y1, 270))
            for cxx, cyy, a0 in corners:
                cv2.ellipse(barrier, (cxx, cyy), (rad, rad), 0, a0, a0 + 90, 1, 3)
    n, comp = cv2.connectedComponents((1 - barrier).astype(np.uint8), connectivity=4)
    # couleurs : un dégradé diagonal de la palette, en alternant deux tons voisins
    col = {}
    for k in range(1, n):
        ys, xs_ = np.nonzero(comp == k)
        if len(xs_) == 0:
            continue
        t = (xs_.mean() / W + ys.mean() / H) / 2 + rng.uniform(-0.1, 0.1)
        base = min(len(palette) - 2, max(0, int(t * (len(palette) - 1))))
        col[k] = palette[base + (k % 2)]
    return comp.astype(np.int32), col


# --- Export commun (même format que le pipeline) ---------------------------------------
def tidy(lab, col):
    """Chaque case contiguë et assez grande ; numérotation compacte."""
    out = np.zeros_like(lab)
    newcol = {}
    nxt = 1
    for k in np.unique(lab[lab > 0]):
        n, comp = cv2.connectedComponents((lab == k).astype(np.uint8), connectivity=4)
        for c in range(1, n):
            out[comp == c] = nxt
            newcol[nxt] = col[k]
            nxt += 1
    # les trous (pixels à 0, ex. barrières de Truchet) rejoignent la case voisine
    for _ in range(50):
        if not (out == 0).any():
            break
        grown = cv2.dilate(out.astype(np.float32), np.ones((3, 3), np.uint8)).astype(np.int32)
        out = np.where(out == 0, grown, out)
    # fusion des miettes avec la voisine la plus en contact
    k3 = np.ones((3, 3), np.uint8)
    for _ in range(4):
        area = np.bincount(out.ravel())
        small = [k for k in np.argsort(area) if k and 0 < area[k] < MIN_AREA]
        if not small:
            break
        for k in small:
            m = (out == k).astype(np.uint8)
            if not m.any():
                continue
            nb = out[(cv2.dilate(m, k3) > 0) & (m == 0)]
            if len(nb):
                out[m > 0] = np.bincount(nb).argmax()
    # renumérotation
    ids = np.unique(out)
    remap = np.zeros(out.max() + 1, np.int32)
    remap[ids] = np.arange(1, len(ids) + 1)
    return remap[out], {int(remap[k]): newcol[k] for k in ids}


def export(dst: Path, lab, col, line_w):
    dst.mkdir(parents=True, exist_ok=True)
    lab, col = tidy(lab, col)
    # trait = frontières entre cases, épaissi (le « plomb »)
    edge = np.zeros((H, W), np.uint8)
    edge[:, 1:] |= (lab[:, 1:] != lab[:, :-1])
    edge[1:, :] |= (lab[1:, :] != lab[:-1, :])
    edge[0, :] = edge[-1, :] = edge[:, 0] = edge[:, -1] = 1  # cadre
    lines = cv2.dilate(edge, np.ones((line_w, line_w), np.uint8))
    strict = np.where(lines > 0, 0, lab)

    # palette : du plus clair au plus foncé
    used = sorted(set(col.values()), key=lambda h: -int(cv2.cvtColor(np.uint8([[hex2rgb(h)]]), cv2.COLOR_RGB2LAB)[0, 0, 0]))
    num = {h: i + 1 for i, h in enumerate(used)}

    regions = []
    radii = {}
    boxes = ndimage.find_objects(strict)
    boxes_f = ndimage.find_objects(lab)
    for k in range(1, lab.max() + 1):
        if boxes_f[k - 1] is None:
            continue
        b = boxes[k - 1] if k - 1 < len(boxes) else None
        if b is None:  # case entièrement couverte par le trait : numéro au centre
            fy, fx = boxes_f[k - 1]
            y, x, rr = (fy.start + fy.stop) // 2, (fx.start + fx.stop) // 2, 0.0
        else:
            sy, sx = b
            m = (strict[sy, sx] == k).astype(np.uint8)
            dist = cv2.distanceTransform(np.pad(m, 1), cv2.DIST_L2, 5)[1:-1, 1:-1]
            y, x = np.unravel_index(dist.argmax(), dist.shape)
            y, x, rr = y + sy.start, x + sx.start, float(dist.max())
        fy, fx = boxes_f[k - 1]
        radii[k] = {"r": rr, "area": int((lab == k).sum())}
        size = 0.0 if rr < 3 else min(24.0, 1.3 * rr)  # mêmes règles que pipeline/labels.py
        regions.append({"id": k, "color": num[col[k]], "label": {"x": int(x), "y": int(y), "size": round(size, 1)},
                        "path": exact_path(lab[fy, fx] == k, fx.start, fy.start, PATH_EPS)})

    # trait en 2× : frontières recalculées à 2× pour un plomb net
    big = cv2.resize(lab.astype(np.float32), (W * S, H * S), interpolation=cv2.INTER_NEAREST).astype(np.int32)
    e2 = np.zeros(big.shape, np.uint8)
    e2[:, 1:] |= (big[:, 1:] != big[:, :-1])
    e2[1:, :] |= (big[1:, :] != big[:-1, :])
    e2[0, :] = e2[-1, :] = e2[:, 0] = e2[:, -1] = 1
    e2 = cv2.dilate(e2, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (line_w * S, line_w * S)))
    alpha = (cv2.GaussianBlur(e2.astype(np.float32), (3, 3), 0) * 255).clip(0, 255).astype(np.uint8)
    rgba = np.zeros((H * S, W * S, 4), np.uint8)
    rgba[..., :3] = 25
    rgba[..., 3] = alpha
    Image.fromarray(rgba).save(dst / "lines.png", optimize=True)

    prev = np.zeros((H, W, 3), np.uint8)
    lut = {k: hex2rgb(v) for k, v in col.items()}
    for k, c in lut.items():
        prev[lab == k] = c
    prev[lines > 0] = (25, 25, 25)
    Image.fromarray(prev).save(dst / "preview.png")

    json.dump({"width": W, "height": H, "lineart": "lines.png", "difficulty": difficulty(radii, Config(width=W)),
               "palette": {str(num[h]): h for h in used}, "regions": regions},
              open(dst / "regions.json", "w"), separators=(",", ":"))
    return len(regions), len(used), difficulty(radii, Config(width=W))["level"]


PALETTES = {
    "vitrail": ["#FBE7A1", "#F6B042", "#EE7B30", "#E2483D", "#B8325E", "#7D3C98", "#3E6FB8", "#1F4E79", "#2BA59A", "#157A5C"],
    "mandala": ["#FFF4E0", "#FAD7A0", "#F5B7B1", "#F0A35E", "#E07A5F", "#B5523B", "#81B29A", "#3D8C7A", "#6A4C93", "#2E3A59"],
    "vagues": ["#FFFDF6", "#E6F1F8", "#BFDDF0", "#7FB8DE", "#3F8AC2", "#1F5E94", "#153F66", "#FFD27F", "#F5A25D", "#E0603F"],
    "arabesques": ["#FFF1DE", "#FFD59E", "#FFAA7A", "#F27A8C", "#C973B4", "#8A7BD1", "#5AA7C9", "#57BFA0", "#A3C76D", "#45607A"],
}
# Une version par motif (son niveau est calculé, mêmes seuils que le pipeline).
MOTIFS = {
    #             paramètres   épaisseur du plomb
    "vitrail":    (160,        5),
    "mandala":    ((7, 8),     5),
    "vagues":     ((11, 5),    5),
    "arabesques": (12,         5),
}

if __name__ == "__main__":
    import random
    for motif, (params, lw) in MOTIFS.items():
        rng = random.Random(f"{motif}-toile")
        pal = PALETTES[motif]
        if motif == "vitrail":
            lab, col = vitrail(params, rng, pal)
        elif motif == "mandala":
            lab, col = mandala(*params, rng, pal)
        elif motif == "vagues":
            lab, col = vagues(*params, rng, pal)
        else:
            lab, col = arabesques(params, rng, pal)
        n, c, level = export(OUT / motif, lab, col, lw)
        print(f"{motif:11s} {n:4d} cases, {c:2d} couleurs -> niveau : {level}")
