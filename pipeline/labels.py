"""Étape 6 : où mettre le numéro de chaque case, et en quelle taille."""
import cv2
import numpy as np
from scipy import ndimage

from .config import Config


def free_radius_and_point(strict: np.ndarray, k: int, box):
    """Point le plus éloigné des bords de la case k (max de la transformée de distance)."""
    sy, sx = box
    m = (strict[sy, sx] == k).astype(np.uint8)
    dist = cv2.distanceTransform(np.pad(m, 1), cv2.DIST_L2, 5)[1:-1, 1:-1]
    y, x = np.unravel_index(dist.argmax(), dist.shape)
    return int(x + sx.start), int(y + sy.start), float(dist.max())


def _area(mask_map: np.ndarray, k: int, box) -> int:
    sy, sx = box
    return int((mask_map[sy, sx] == k).sum())


def place_labels(regions: np.ndarray, filled: np.ndarray, cfg: Config) -> dict:
    """{id: {x, y, size, r}} pour chaque case de `filled`.

    Le point est cherché dans la case stricte (sans le trait). `size` = taille conseillée du
    chiffre en px image (1,3 × rayon libre, plafonnée) ; 0 si le rayon libre < 3 px :
    pas de numéro, la case est trop étroite.
    """
    out = {}
    boxes = ndimage.find_objects(regions)
    boxes_f = ndimage.find_objects(filled)
    for k in range(1, len(boxes_f) + 1):
        if boxes_f[k - 1] is None:
            continue
        if k - 1 < len(boxes) and boxes[k - 1] is not None:
            x, y, r = free_radius_and_point(regions, k, boxes[k - 1])
        else:  # case entièrement faite de trait absorbé : on vise son centre
            x, y, r = free_radius_and_point(filled, k, boxes_f[k - 1])
            r = 0.0
        size = 0.0 if r < cfg.min_label_radius else min(cfg.max_label_size, cfg.label_size_ratio * r)
        out[k] = {"x": x, "y": y, "size": round(size, 1), "r": round(r, 1), "area": _area(filled, k, boxes_f[k - 1])}
    return out


def difficulty(labels: dict, cfg: Config) -> dict:
    """Niveau d'un coloriage : nombre de cases (la durée) et rayon inscrit médian (le zoom).

    facile    : <= easy_max_cells cases ET rayon médian >= easy_min_radius
    moyen     : <= medium_max_cells cases ET rayon médian >= medium_min_radius
    difficile : le reste (le nombre de cases est plafonné en amont par max_cells)
    Le rayon médian est PONDÉRÉ PAR L'AIRE : c'est la taille de case sous le doigt la plupart
    du temps. Une fine bande (marge du papier, bordure) pèse peu ; sans pondération, quelques
    bandes suffisaient à classer « difficile » une œuvre de 12 grandes cases.
    Rayons comparés pour une image de 1000 px de large.
    """
    items = sorted((v["r"], v.get("area", 1)) for v in labels.values())
    n = len(items)
    med = 0.0
    if n:
        half, acc = sum(a for _, a in items) / 2, 0
        for r, a in items:
            acc += a
            if acc >= half:
                med = r
                break
    med_1000 = med * 1000 / cfg.width
    if n <= cfg.easy_max_cells and med_1000 >= cfg.easy_min_radius:
        level = "facile"
    elif n <= cfg.medium_max_cells and med_1000 >= cfg.medium_min_radius:
        level = "moyen"
    else:
        level = "difficile"
    return {"level": level, "cells": n, "median_radius": round(med, 1)}
