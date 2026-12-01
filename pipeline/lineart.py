"""Étape 1 : le trait du dessin (détecté, ou fourni par l'artiste)."""
from pathlib import Path

import cv2
import numpy as np
from PIL import Image

from .config import Config


def load_image(path, cfg: Config) -> np.ndarray:
    """Image RGB redimensionnée à la largeur de travail."""
    img = np.array(Image.open(path).convert("RGB"))
    h0, w0 = img.shape[:2]
    h = int(round(h0 * cfg.width / w0))
    interp = cv2.INTER_AREA if cfg.width < w0 else cv2.INTER_CUBIC
    return cv2.resize(img, (cfg.width, h), interpolation=interp)


def detect_dark_spots(gray: np.ndarray, fills: np.ndarray, cfg: Config) -> np.ndarray:
    """Pupilles et petites taches noires isolées : compactes, rondes, de taille modeste.

    Elles sont retirées du trait et deviennent des cases à part (sinon elles se
    fondent dans la peau ou le blanc de l'œil).
    """
    dark = (gray < cfg.dark_spot_gray).astype(np.uint8) & (1 - fills)
    n, comp, st, _ = cv2.connectedComponentsWithStats(dark, connectivity=8)
    spots = np.zeros_like(dark)
    amin, amax = cfg.scaled(cfg.dark_spot_min_area, 2), cfg.scaled(cfg.dark_spot_max_area, 2)
    for i in range(1, n):
        a = st[i, cv2.CC_STAT_AREA]
        if not (amin <= a <= amax):
            continue
        x, y, w, h = st[i, :4]
        m = (comp[y:y + h, x:x + w] == i).astype(np.uint8)
        cs, _ = cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
        per = sum(cv2.arcLength(c, True) for c in cs) or 1
        circ = 4 * np.pi * a / (per * per)
        # remplie (pas un anneau de trait) et ronde
        if circ >= cfg.dark_spot_min_circularity and a / (w * h) >= 0.5:
            spots[y:y + h, x:x + w] |= m
    return spots


def filter_texture(lines: np.ndarray, gray: np.ndarray, cfg: Config) -> np.ndarray:
    """Retire les composantes de trait courtes, plus claires que l'encre, ET (fines, en zigzag, ou en tache).

    Les vrais traits d'un dessin sont longs, ou, s'ils sont courts (signatures, caractères,
    détails), tracés à l'encre presque noire : ceux-là sont toujours gardés, même fins.
    Les fissures, grains et textures sont plus clairs que l'encre et donnent de petits
    morceaux fins (≈1 px), tortueux, ou des taches. On ne retire que des composantes ENTIÈRES et
    petites : un contour fermé n'est jamais ouvert.
    """
    n, comp, st, _ = cv2.connectedComponentsWithStats(lines, connectivity=8)
    keep = np.ones(n, bool)
    keep[0] = False
    # teinte moyenne de chaque composante : encre (foncée) ou texture (plus claire)
    mean_gray = np.bincount(comp.ravel(), weights=gray.ravel(), minlength=n) / np.maximum(st[:, cv2.CC_STAT_AREA], 1)
    lmin, lshort = cfg.scaled(cfg.min_stroke_len), cfg.scaled(cfg.short_stroke_len)
    for i in range(1, n):
        x, y, w, h, a = st[i]
        diag = float(np.hypot(w, h))
        if diag < lmin:
            keep[i] = False
            continue
        if diag >= lshort or mean_gray[i] <= cfg.ink_gray:
            continue
        if a / max(1, w * h) > cfg.max_blobbiness:  # tache compacte : pas un trait
            keep[i] = False
            continue
        m = (comp[y:y + h, x:x + w] == i).astype(np.uint8)
        skel_len = max(1.0, _skeleton_length(m))
        thickness = a / skel_len
        if thickness < cfg.min_thickness or skel_len / diag > cfg.max_tortuosity:
            keep[i] = False  # fine comme une fissure, ou en zigzag
    return keep[comp].astype(np.uint8)


def _skeleton_length(mask: np.ndarray) -> float:
    """Longueur approximative du squelette (amincissement morphologique simple)."""
    skel = np.zeros_like(mask)
    m = mask.copy()
    k = cv2.getStructuringElement(cv2.MORPH_CROSS, (3, 3))
    while m.any():
        eroded = cv2.erode(m, k)
        skel |= m & (1 - cv2.dilate(eroded, k))
        m = eroded
    return float(skel.sum())


def extract_lineart(img: np.ndarray, cfg: Config):
    """Trait détecté. Renvoie (lines, spots) : masques uint8 0/1.

    1. seuil adaptatif MEAN_C (bloc 15, C 18) OU gris < 45 ;
    2. les grands aplats noirs (ouverture 9×9) ne sont pas du trait ;
    3. poussières < 30 px retirées ;
    4. pupilles / petites taches noires rondes retirées du trait (→ cases) ;
    5. textures : composantes courtes ou irrégulières retirées.
    """
    gray = cv2.cvtColor(img, cv2.COLOR_RGB2GRAY)
    adapt = cv2.adaptiveThreshold(gray, 255, cv2.ADAPTIVE_THRESH_MEAN_C, cv2.THRESH_BINARY_INV,
                                  cfg.adapt_block, cfg.adapt_c)
    lines = ((adapt > 0) | (gray < cfg.dark_gray)).astype(np.uint8)
    k = cfg.fill_open
    fills = cv2.morphologyEx(lines, cv2.MORPH_OPEN, np.ones((k, k), np.uint8))
    fills = cv2.dilate(fills, np.ones((3, 3), np.uint8)) & lines
    lines = lines & (1 - fills)

    spots = detect_dark_spots(gray, fills, cfg) if cfg.keep_dark_spots else np.zeros_like(lines)
    lines = lines & (1 - spots)

    n, comp, st, _ = cv2.connectedComponentsWithStats(lines, connectivity=8)
    big = np.where(st[:, cv2.CC_STAT_AREA] >= cfg.scaled(cfg.min_dust, 2))[0]
    lines = np.isin(comp, big[big > 0]).astype(np.uint8)

    if cfg.filter_texture:
        lines = filter_texture(lines, gray, cfg)
    return lines, spots


def load_lineart(path, shape, cfg: Config) -> np.ndarray:
    """Calque de trait fourni par l'artiste : PNG transparent (trait opaque) ou noir sur blanc.

    Redimensionné à la taille de travail. Aucun filtre : l'artiste sait où est son trait.
    """
    im = Image.open(Path(path))
    h, w = shape[:2]
    if im.mode in ("RGBA", "LA") or (im.mode == "P" and "transparency" in im.info):
        a = np.array(im.convert("RGBA"))[..., 3]
        ink = a
    else:
        ink = 255 - np.array(im.convert("L"))
    ink = cv2.resize(ink, (w, h), interpolation=cv2.INTER_AREA)
    return (ink >= 128).astype(np.uint8)
