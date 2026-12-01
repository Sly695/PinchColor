"""Étapes 2 à 4 : frontières d'ombre, cases entre les traits, redécoupage des décors peints."""
import cv2
import numpy as np
from sklearn.cluster import KMeans

from .config import Config

K3 = np.ones((3, 3), np.uint8)


def shading_edges(img: np.ndarray, cfg: Config) -> np.ndarray:
    """Frontières d'ombre (cel-shading) : Canny sur L, a, b après un filtre bilatéral."""
    smooth = cv2.bilateralFilter(img, 9, 50, 9)
    lab = cv2.cvtColor(smooth, cv2.COLOR_RGB2LAB)
    e = (cv2.Canny(lab[:, :, 0], *cfg.canny_l) | cv2.Canny(lab[:, :, 1], *cfg.canny_ab)
         | cv2.Canny(lab[:, :, 2], *cfg.canny_ab))
    return (e > 0).astype(np.uint8)


def build_regions(img: np.ndarray, lines: np.ndarray, spots: np.ndarray, cfg: Config, zone=None):
    """Cases = composantes 4-connexes de tout ce qui n'est pas barrière.

    Barrières : le trait, les frontières d'ombre, et un anneau autour de chaque
    pupille (pour qu'elle reste une case à part). Dans les zones de texture (`zone`), ni le
    trait ni les ombres ne sont des barrières : ces zones seront découpées par couleur.
    Les cases < min_area sont absorbées (mises à 0), sauf les pupilles.
    Renvoie (regions int32, ids des pupilles).
    """
    barrier = lines.copy()
    if cfg.shading:
        barrier |= shading_edges(img, cfg)
    if zone is not None and zone.any():
        barrier &= 1 - zone
    barrier = cv2.dilate(barrier, np.ones((2, 2), np.uint8))  # referme les petites coupures
    if spots.any():
        ring = cv2.dilate(spots, K3) & (1 - spots)
        barrier = (barrier | ring) & (1 - spots)
    n, regions = cv2.connectedComponents((1 - barrier).astype(np.uint8), connectivity=4)
    regions = regions.astype(np.int32)

    area = np.bincount(regions.ravel(), minlength=n)
    spot_ids = np.unique(regions[(spots > 0) & (regions > 0)])
    protected = np.zeros(n, bool)
    protected[spot_ids] = True
    small = (area < cfg.scaled(cfg.min_area, 2)) & ~protected
    small[0] = False
    regions[small[regions]] = 0
    return regions, set(int(i) for i in spot_ids)


def split_painted_regions(img: np.ndarray, regions: np.ndarray, cfg: Config, protected=frozenset(), zone=None):
    """Hybride : les grandes cases sans trait mais aux couleurs variées (ciel, nuages, glace)
    sont redécoupées par couleur (k-means Lab sur l'image lissée + filtre médian).

    Les cases surtout situées en zone de texture (`zone`) sont redécoupées quoi qu'il arrive.
    Les morceaux < min_split sont refusionnés avec un voisin issu de la MÊME case d'origine.
    Renvoie (regions renumérotées, ids protégés renumérotés).
    """
    h, w = regions.shape
    sm = img
    for _ in range(3):
        sm = cv2.bilateralFilter(sm, 9, 40, 9)
    sm = cv2.medianBlur(sm, 5)
    labq = cv2.cvtColor(sm, cv2.COLOR_RGB2LAB).reshape(-1, 3).astype(np.float32)
    rng = np.random.default_rng(cfg.seed)
    sample = labq[rng.choice(len(labq), min(50000, len(labq)), replace=False)]
    kq = KMeans(cfg.n_colors, n_init=3, random_state=cfg.seed).fit(sample)
    q = cv2.medianBlur(kq.predict(labq).reshape(h, w).astype(np.uint8), cfg.split_median).astype(np.int64)

    area = np.bincount(regions.ravel())
    std = np.zeros(len(area))
    for r in np.where(area >= cfg.scaled(cfg.big_area, 2))[0]:
        if r == 0 or r in protected:
            continue
        std[r] = labq[(regions == r).ravel()].std(0).mean()
    to_split = std > cfg.color_std
    if zone is not None and zone.any():
        in_zone = np.bincount(regions.ravel(), weights=zone.ravel().astype(float), minlength=len(area))
        to_split |= (in_zone / np.maximum(area, 1)) > 0.5
        to_split[0] = False
        to_split[list(protected)] = False
    split = np.isin(regions, np.where(to_split)[0])

    key = regions.astype(np.int64) * 64 + np.where(split, q + 1, 0)
    key[regions == 0] = 0
    new = np.zeros_like(regions)
    nxt = 1
    for k in np.unique(key[key > 0]):
        m = (key == k).astype(np.uint8)
        n_, comp = cv2.connectedComponents(m, connectivity=4)
        new[m > 0] = comp[m > 0] + nxt - 1
        nxt += n_ - 1

    parent = np.zeros(nxt, np.int64)
    parent[new.ravel()] = regions.ravel()
    min_split = cfg.scaled(cfg.min_split, 2)
    for _ in range(4):
        a = np.bincount(new.ravel(), minlength=nxt)
        small = [i for i in np.where((a > 0) & (a < min_split))[0] if i and split[new == i].any()]
        if not small:
            break
        for i in small:
            m = (new == i).astype(np.uint8)
            if not m.any():
                continue
            nb = new[(cv2.dilate(m, K3) - m) > 0]
            nb = nb[(nb > 0) & (parent[nb] == parent[i])]
            if len(nb):
                new[m > 0] = np.bincount(nb).argmax()
    new_protected = {int(i) for i in np.unique(new[np.isin(regions, list(protected))]) if i} if protected else set()
    return new, new_protected


def fill_gaps(regions: np.ndarray) -> np.ndarray:
    """Rattache chaque pixel de trait (ou de case absorbée) à la case voisine : une partition complète."""
    filled = regions.copy()
    for _ in range(1000):
        if not (filled == 0).any():
            break
        grown = cv2.dilate(filled.astype(np.float32), K3).astype(np.int32)
        filled = np.where(filled == 0, grown, filled)
    return filled


def compact_ids(regions: np.ndarray, filled: np.ndarray, protected=frozenset()):
    """Renumérote les cases 1..n (les ids disparus par fusion laissent des trous).
    Renvoie (regions, filled, protected, remap) ; remap[ancien id] = nouvel id (0 = disparu)."""
    ids = np.unique(filled[filled > 0])
    remap = np.zeros(int(max(filled.max(), regions.max())) + 1, np.int32)
    remap[ids] = np.arange(1, len(ids) + 1)
    prot = {int(remap[i]) for i in protected if i < len(remap) and remap[i]}
    return remap[regions], remap[filled], prot, remap
