"""Export : regions.json (contours SVG), template.png, preview.png, palette.png, lines.png."""
import json
from functools import lru_cache
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage

from .config import Config
from .labels import difficulty, place_labels
from .palette import Palette


@lru_cache(None)
def load_font(size: int):
    for p in ("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", "C:/Windows/Fonts/arial.ttf",
              "/System/Library/Fonts/Supplemental/Arial.ttf", "DejaVuSans.ttf"):
        try:
            return ImageFont.truetype(p, size)
        except OSError:
            continue
    return ImageFont.load_default(size)


def trace_loops(mask: np.ndarray):
    """Contours d'un masque binaire qui suivent les BORDS des pixels (sommets aux coins).

    Chaque arête entre un pixel de la case et un pixel extérieur devient un segment orienté
    (case à droite). On chaîne les segments en boucles ; à un point selle (deux pixels qui ne
    se touchent que par un coin) on tourne à droite, ce qui sépare les parties 4-connexes.
    Contrairement à findContours, aucune diagonale ne coupe un pixel : deux cases voisines
    partagent exactement la même frontière, et la partition est exacte.
    """
    m = np.pad(mask.astype(bool), 1)
    out = {}

    def add(edges):
        for x0, y0, x1, y1 in edges:
            out.setdefault((x0, y0), []).append((x1, y1))

    inside = m[1:-1, 1:-1]
    ys, xs = np.nonzero(inside & ~m[:-2, 1:-1])     # bord haut
    add(zip(xs, ys, xs + 1, ys))
    ys, xs = np.nonzero(inside & ~m[1:-1, 2:])      # bord droit
    add(zip(xs + 1, ys, xs + 1, ys + 1))
    ys, xs = np.nonzero(inside & ~m[2:, 1:-1])      # bord bas
    add(zip(xs + 1, ys + 1, xs, ys + 1))
    ys, xs = np.nonzero(inside & ~m[1:-1, :-2])     # bord gauche
    add(zip(xs, ys + 1, xs, ys))

    loops = []
    while out:
        start = next(iter(out))
        loop = [start]
        cur, prev_dir = start, None
        while True:
            nexts = out[cur]
            if len(nexts) == 1 or prev_dir is None:
                nxt = nexts[0]
            else:  # point selle : tourner à droite (repère image, y vers le bas)
                right = (-prev_dir[1], prev_dir[0])
                nxt = next((n for n in nexts if (n[0] - cur[0], n[1] - cur[1]) == right), nexts[0])
            nexts.remove(nxt)
            if not nexts:
                del out[cur]
            prev_dir = (nxt[0] - cur[0], nxt[1] - cur[1])
            cur = nxt
            if cur == start:
                break
            loop.append(cur)
        # ne garder que les coins (supprimer les sommets alignés)
        pts = np.array(loop)
        d_prev = pts - np.roll(pts, 1, 0)
        d_next = np.roll(pts, -1, 0) - pts
        corner = (d_prev[:, 0] * d_next[:, 1] - d_prev[:, 1] * d_next[:, 0]) != 0
        loops.append(pts[corner])
    return loops


def region_path(mask: np.ndarray, x0: int, y0: int, eps: float) -> str:
    """Contour SVG d'un masque binaire découpé à partir de (x0, y0), trous compris (règle evenodd).

    eps = 0 : contour exact au pixel près. eps > 0 : simplifié par approxPolyDP (fichier plus léger,
    écart ≤ eps px).
    """
    parts = []
    for loop in trace_loops(mask):
        if eps > 0:
            loop = cv2.approxPolyDP(loop.reshape(-1, 1, 2).astype(np.int32), eps, True)[:, 0, :]
        if len(loop) < 3:
            continue
        parts.append("M" + "L".join(f"{x + x0},{y + y0}" for x, y in loop) + "Z")
    return "".join(parts)


def write_lines_png(path: Path, lines: np.ndarray, scale: int):
    """Trait seul, PNG transparent en `scale`× (superposé aux cases dans l'app)."""
    h, w = lines.shape
    alpha = cv2.resize(lines.astype(np.float32), (w * scale, h * scale), interpolation=cv2.INTER_LINEAR)
    alpha = (cv2.GaussianBlur(alpha, (3, 3), 0) * 255).clip(0, 255).astype(np.uint8)
    rgba = np.zeros((h * scale, w * scale, 4), np.uint8)
    rgba[..., :3] = 25
    rgba[..., 3] = alpha
    Image.fromarray(rgba).save(path, optimize=True)


def export(dst: Path, lines: np.ndarray, regions: np.ndarray, filled: np.ndarray, pal: Palette,
           cfg: Config, lineart_ref: str = "lines.png") -> dict:
    """Écrit les fichiers d'un coloriage dans `dst`. Renvoie quelques chiffres."""
    dst.mkdir(parents=True, exist_ok=True)
    h, w = filled.shape
    S = cfg.render_scale
    ids = np.unique(filled[filled > 0])
    num_of = pal.numbering(ids)
    labels = place_labels(regions, filled, cfg)

    # --- regions.json ---------------------------------------------------------
    data = []
    boxes_f = ndimage.find_objects(filled)
    for k in ids:
        fy, fx = boxes_f[k - 1]
        lab = labels[int(k)]
        data.append({
            "id": int(k),
            "color": num_of[int(pal.color_of[k])],
            "label": {"x": lab["x"], "y": lab["y"], "size": lab["size"]},
            "path": region_path(filled[fy, fx] == k, fx.start, fy.start, cfg.path_eps),
        })
    palette = {str(num_of[c]): pal.hex(c) for c in num_of}
    with open(dst / "regions.json", "w") as fh:
        json.dump({"width": w, "height": h, "palette": palette, "lineart": lineart_ref,
                   "difficulty": difficulty(labels, cfg), "regions": data},
                  fh, separators=(",", ":"))

    # --- template.png : trait noir, limites de cases en gris, numéros ----------
    line_big = cv2.resize(lines, (w * S, h * S), interpolation=cv2.INTER_LINEAR)
    bounds = np.zeros((h, w), bool)
    bounds[:, 1:] |= filled[:, 1:] != filled[:, :-1]
    bounds[1:, :] |= filled[1:, :] != filled[:-1, :]
    bounds_big = cv2.resize(bounds.astype(np.uint8), (w * S, h * S), interpolation=cv2.INTER_NEAREST)
    tpl = np.full((h * S, w * S, 3), 255, np.uint8)
    tpl[bounds_big > 0] = (175, 175, 175)
    tpl[line_big > 0] = (30, 30, 30)
    tpl_img = Image.fromarray(tpl)
    draw = ImageDraw.Draw(tpl_img)
    for r in data:
        size = r["label"]["size"]
        if size <= 0:
            continue
        px = int(min(max(size * S * 0.7, 9), 26))
        draw.text((r["label"]["x"] * S, r["label"]["y"] * S), str(r["color"]), fill=(110, 110, 110),
                  font=load_font(px), anchor="mm")
    tpl_img.save(dst / "template.png")

    # --- preview.png : le rendu colorié -----------------------------------------
    prev = pal.rgb[pal.color_of[filled]].astype(np.uint8)
    prev[lines > 0] = (20, 20, 20)
    Image.fromarray(prev).save(dst / "preview.png")

    # --- palette.png : la légende ---------------------------------------------
    used = sorted(num_of, key=lambda c: num_of[c])
    cols, cell = 6, 110
    leg = Image.new("RGB", (cols * cell, -(-len(used) // cols) * cell), "white")
    d = ImageDraw.Draw(leg)
    for c in used:
        i = num_of[c] - 1
        x0, y0 = (i % cols) * cell, (i // cols) * cell
        col = tuple(int(v) for v in pal.rgb[c])
        d.ellipse((x0 + 10, y0 + 10, x0 + cell - 10, y0 + cell - 10), fill=col, outline=(120, 120, 120), width=2)
        lum = 0.3 * col[0] + 0.59 * col[1] + 0.11 * col[2]
        d.text((x0 + cell / 2, y0 + cell / 2), str(i + 1), fill="black" if lum > 128 else "white",
               font=load_font(30), anchor="mm")
    leg.save(dst / "palette.png")
    return {"cells": len(data), "colors": len(used), "labelled": sum(r["label"]["size"] > 0 for r in data),
            "difficulty": difficulty(labels, cfg)["level"]}
