"""Enchaînement des étapes : image → coloriage(s) par numéros."""
from dataclasses import dataclass
from pathlib import Path

import cv2
import numpy as np
from PIL import Image

from .config import Config
from .export import export, write_lines_png
from .lineart import extract_lineart, load_image, load_lineart
from .merge import enforce_min_tap, merge_across_thin_lines
from .palette import Palette, build_palette
from .regions import build_regions, compact_ids, fill_gaps, split_painted_regions
from .texture import texture_zones


@dataclass
class Result:
    """Tout ce que calcule le pipeline, pour l'export… et pour les tests."""
    img: np.ndarray        # image de travail RGB
    lines: np.ndarray      # trait (0/1)
    spots: np.ndarray      # pupilles / taches noires gardées comme cases (0/1)
    zone: np.ndarray       # zones de texture (0/1) : trait dessiné, mais pas barrière
    regions: np.ndarray    # cases strictes (0 = trait ou case absorbée)
    filled: np.ndarray     # partition complète : chaque pixel a une case
    dark_ids: set          # ids des cases-pupilles
    palette: Palette
    cells_before_cap: int = 0  # nombre de cases avant le plafond max_cells (mesure de la simplification)


def analyse(img: np.ndarray, cfg: Config, lineart=None) -> Result:
    """Étapes 1 à 5 sur une image déjà chargée. `lineart` : masque de trait fourni (sinon détecté)."""
    if lineart is None:
        lines, spots = extract_lineart(img, cfg)
    else:
        lines, spots = lineart.astype(np.uint8), np.zeros(lineart.shape, np.uint8)
    zone = texture_zones(lines, cfg) if cfg.texture_zones and lineart is None else np.zeros_like(lines)
    regions, dark = build_regions(img, lines, spots, cfg, zone)
    regions, dark = split_painted_regions(img, regions, cfg, dark, zone)
    filled = fill_gaps(regions)
    regions, filled, dark, _ = compact_ids(regions, filled, dark)
    pal = build_palette(img, regions, cfg, dark)
    # une case faite uniquement de trait absorbé n'a pas de couleur propre : celle de sa voisine
    for k in np.unique(filled):
        if k and not (regions == k).any():
            m = (filled == k).astype(np.uint8)
            ring = filled[(cv2.dilate(m, np.ones((3, 3), np.uint8)) > 0) & (m == 0)]
            pal.color_of[k] = pal.color_of[np.bincount(ring).argmax()] if len(ring) else 0

    # fusions après couleurs : la case qui survit garde sa couleur
    if cfg.merge_thin:
        halo = 0.0 if lineart is not None else 2.0  # un calque fourni n'a pas le halo de la détection
        regions, filled = merge_across_thin_lines(regions, filled, lines, pal.color_of, cfg.max_thin_gap, halo)
    if cfg.min_tap:
        regions, filled = enforce_min_tap(regions, filled, pal.color_of, pal.centers_lab, cfg.min_tap_radius)
    # plafond : trop de cases -> on relève la taille minimale jusqu'à passer sous max_cells
    before_cap = len(np.unique(filled[filled > 0]))
    radius = cfg.min_tap_radius
    for _ in range(12):
        if len(np.unique(filled[filled > 0])) <= cfg.max_cells:
            break
        radius *= 1.15
        regions, filled = enforce_min_tap(regions, filled, pal.color_of, pal.centers_lab, radius)
    regions, filled, dark, remap = compact_ids(regions, filled, dark)
    color_of = np.zeros(int(filled.max()) + 1, int)
    alive = np.nonzero(remap)[0]
    color_of[remap[alive]] = pal.color_of[alive]
    pal.color_of = color_of
    return Result(img, lines, spots, zone, regions, filled, dark, pal, before_cap)


def run(src, out, cfg: Config = None, lineart_path=None) -> dict:
    """Pipeline complet : un coloriage par œuvre, avec son niveau calculé, dans `out`."""
    cfg = cfg or Config()
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    img = load_image(src, cfg)
    lineart = load_lineart(lineart_path, img.shape, cfg) if lineart_path else None
    res = analyse(img, cfg, lineart)

    write_lines_png(out / "lines.png", res.lines, cfg.render_scale)
    Image.fromarray(np.where(res.lines[..., None] > 0, 0, 255).astype(np.uint8).repeat(3, 2)).save(out / "lineart.png")
    stats = export(out, res.lines, res.regions, res.filled, res.palette, cfg)
    stats["cells_before_cap"] = res.cells_before_cap
    return stats
