"""Fusions après attribution des couleurs : cases jumelles séparées par un trait fin,
et cases trop petites pour un doigt."""
import cv2
import numpy as np
from scipy import ndimage

K3 = np.ones((3, 3), np.uint8)


def _apply(mapping: np.ndarray, regions: np.ndarray, filled: np.ndarray):
    for _ in range(32):  # résout les chaînes a -> b -> c
        mapping = mapping[mapping]
    return np.where(regions > 0, mapping[regions], 0), mapping[filled]


def merge_across_thin_lines(regions, filled, lines, color_of, max_gap: float, halo: float = 2.0):
    """Fusionne les cases adjacentes de MÊME couleur qui ne sont séparées que par un trait fin.

    `max_gap` = épaisseur d'ENCRE maximale (3 px). Le trait détecté est un peu plus large que
    l'encre (`halo` ≈ 2 px : seuil adaptatif) et la séparation entre cases encore un peu plus
    (épaississement d'1 px, frontières d'ombre). On « gonfle » donc chaque case à travers les
    pixels de séparation (regions == 0), sauf à travers le cœur d'un trait épais : un trait
    détecté plus large que max_gap + halo bloque toujours. Deux cases de même couleur dont les
    gonflements se touchent n'en font plus qu'une ; le trait reste dessiné.
    """
    n = int(filled.max()) + 1
    mapping = np.arange(n)
    detected = max_gap + halo                      # largeur détectée d'un trait de max_gap px
    rad = int(np.ceil(detected / 2)) + 1           # + l'épaississement d'1 px
    k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * rad + 1, 2 * rad + 1))
    # trait épais = pixels dont le demi-diamètre dépasse detected/2, puis tout le trait autour
    half = cv2.distanceTransform(lines.astype(np.uint8), cv2.DIST_L2, 3)
    thick_core = (half > detected / 2 + 0.5).astype(np.uint8)
    blocked = cv2.dilate(thick_core, k) & lines
    passable = ((regions == 0) & (blocked == 0)).astype(np.uint8)

    ids = np.unique(regions[regions > 0])
    for c in np.unique(color_of[ids]):
        members = ids[color_of[ids] == c]
        if len(members) < 2:
            continue
        m = np.isin(regions, members).astype(np.uint8)
        grown = m | (cv2.dilate(m, k) & passable)
        ncomp, comp = cv2.connectedComponents(grown, connectivity=8)
        groups = ndimage.labeled_comprehension(comp, regions * m, members, lambda v: v.max(), int, 0)
        for g in np.unique(groups):
            same = members[groups == g]
            mapping[same] = same.min()
    return _apply(mapping, regions, filled)


def inscribed_radius(regions: np.ndarray) -> np.ndarray:
    """Rayon du plus grand disque inscrit de chaque case (transformée de distance)."""
    out = np.zeros(int(regions.max()) + 1)
    for r, sl in enumerate(ndimage.find_objects(regions), start=1):
        if sl is None:
            continue
        m = (regions[sl] == r).astype(np.uint8)
        out[r] = cv2.distanceTransform(np.pad(m, 1), cv2.DIST_L2, 5).max()
    return out


def enforce_min_tap(regions, filled, color_of, centers_lab, min_radius: float, passes: int = 10):
    """Toute case au rayon inscrit < min_radius est fusionnée avec une voisine : de même couleur
    si possible (la plus en contact), sinon celle de couleur la plus proche en Lab.
    La case absorbée prend la couleur de sa voisine."""
    color_of = color_of.copy()
    for _ in range(passes):
        radius = inscribed_radius(regions)
        n = int(filled.max()) + 1
        radius = np.pad(radius, (0, max(0, n - len(radius))))
        present = np.zeros(n, bool)
        present[np.unique(filled)] = True
        small = [r for r in np.argsort(radius) if r and present[r] and radius[r] < min_radius]
        if not small:
            break
        mapping = np.arange(n)
        boxes = ndimage.find_objects(filled)
        for r in small:
            if mapping[r] != r or r - 1 >= len(boxes) or boxes[r - 1] is None:
                continue
            sy, sx = boxes[r - 1]
            y0, y1 = max(sy.start - 1, 0), min(sy.stop + 1, filled.shape[0])
            x0, x1 = max(sx.start - 1, 0), min(sx.stop + 1, filled.shape[1])
            sub = filled[y0:y1, x0:x1]
            m = (sub == r).astype(np.uint8)
            nb = sub[(cv2.dilate(m, K3) > 0) & (m == 0)]
            if not len(nb):
                continue
            cnt = np.bincount(nb)
            # une voisine déjà absorbée ailleurs n'est plus candidate (pas de cycle a <-> b) ;
            # une même voisine peut absorber plusieurs petites cases dans la passe
            cands = [c for c in np.nonzero(cnt)[0] if c != r and mapping[c] == c]
            if not cands:
                continue
            same = [c for c in cands if color_of[c] == color_of[r]]
            if same:
                target = max(same, key=lambda c: cnt[c])
            else:
                target = min(cands, key=lambda c: np.linalg.norm(centers_lab[color_of[c]] - centers_lab[color_of[r]]))
            mapping[r] = target
        if (mapping == np.arange(n)).all():
            break
        regions, filled = _apply(mapping, regions, filled)
    return regions, filled
