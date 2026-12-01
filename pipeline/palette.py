"""Étape 5 : la couleur de chaque case et la palette numérotée."""
from dataclasses import dataclass

import cv2
import numpy as np
from sklearn.cluster import KMeans

from .config import Config


@dataclass
class Palette:
    centers_lab: np.ndarray     # centres k-means (Lab OpenCV 0-255)
    rgb: np.ndarray             # mêmes centres en RGB
    color_of: np.ndarray        # index de couleur par id de case (0 pour le fond)

    def numbering(self, ids) -> dict:
        """Numéros 1..n des couleurs UTILISÉES par ces cases, du plus clair au plus foncé."""
        used = sorted({int(self.color_of[i]) for i in ids}, key=lambda c: -self.centers_lab[c][0])
        return {c: k + 1 for k, c in enumerate(used)}

    def hex(self, c: int) -> str:
        return "#%02x%02x%02x" % tuple(int(v) for v in self.rgb[c])


def build_palette(img: np.ndarray, regions: np.ndarray, cfg: Config, dark_ids=frozenset()) -> Palette:
    """Couleur d'une case = médiane Lab de ses pixels ; palette par k-means pondéré par √aire ;
    couleurs à distance Lab < merge_dist fusionnées (indiscernables à l'œil)."""
    ids = np.unique(regions[regions > 0])
    lab = cv2.cvtColor(img, cv2.COLOR_RGB2LAB).reshape(-1, 3).astype(np.float32)
    flat = regions.ravel()
    order = np.argsort(flat, kind="stable")
    starts = np.searchsorted(flat[order], ids)
    ends = np.searchsorted(flat[order], ids, side="right")
    reg_lab = np.array([np.median(lab[order[s:e]], axis=0) for s, e in zip(starts, ends)])
    area = ends - starts
    weight = np.sqrt(area).astype(np.float64)
    # les pupilles pèsent comme une case moyenne : sinon k-means les noie dans la peau
    if dark_ids:
        mask = np.isin(ids, list(dark_ids))
        weight[mask] = max(weight[mask].max(initial=0), np.median(weight))
    km = KMeans(min(cfg.n_colors, len(ids)), n_init=6, random_state=cfg.seed).fit(reg_lab, sample_weight=weight)
    cent = km.cluster_centers_
    remap = list(range(len(cent)))
    for i in range(len(cent)):
        for j in range(i):
            if remap[j] == j and np.linalg.norm(cent[i] - cent[j]) < cfg.merge_dist:
                remap[i] = j
                break
    color_of = np.zeros(int(regions.max()) + 1, int)
    color_of[ids] = np.array(remap)[km.labels_]
    rgb = cv2.cvtColor(cent.clip(0, 255).astype(np.uint8).reshape(-1, 1, 3), cv2.COLOR_LAB2RGB).reshape(-1, 3)
    return Palette(centers_lab=cent, rgb=rgb, color_of=color_of)
