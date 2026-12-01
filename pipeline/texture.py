"""Zones de texture : là où le trait est si dense que ce sont des hachures (herbe, motifs),
pas des contours. Le trait y reste dessiné, mais ne sépare plus les cases."""
import cv2
import numpy as np

from .config import Config


def line_density(lines: np.ndarray, cfg: Config) -> np.ndarray:
    """Part de pixels de trait dans une fenêtre carrée (~31 px à 1000 px de large)."""
    win = max(3, int(round(cfg.scaled(cfg.density_window))) | 1)
    return cv2.blur(lines.astype(np.float32), (win, win))


def crossing_density(lines: np.ndarray, cfg: Config) -> np.ndarray:
    """Passages trait/fond par pixel, en moyenne sur la fenêtre (lignes et colonnes).

    Un contour, même épais, n'est traversé qu'une fois par ligne de pixels (~2/31) ;
    des hachures espacées de 6-8 px le sont toutes les 6-8 px (~0,25). Contrairement à la
    densité d'encre, cette mesure ne dépend pas de l'épaisseur du trait.
    """
    m = lines.astype(np.float32)
    t = np.zeros_like(m)
    t[:, 1:] += np.abs(np.diff(m, axis=1))
    t[1:, :] += np.abs(np.diff(m, axis=0))
    win = max(3, int(round(cfg.scaled(cfg.density_window))) | 1)
    return cv2.blur(t / 2, (win, win))


def texture_zones(lines: np.ndarray, cfg: Config) -> np.ndarray:
    """Masque 0/1 des zones de texture, nettoyé.

    Texture = beaucoup d'encre (densité > density_threshold, ~25 %) ET beaucoup de traits
    distincts (passages trait/fond > crossing_threshold). Le second critère évite de prendre
    un contour épais (visage, cadre) pour de la texture.

    Les petites zones denses (un œil, une bouche, une signature) ne comptent pas : seule une
    zone d'au moins `texture_min_area` px² est de la texture. Sinon on perdrait les détails des
    visages.
    """
    zone = ((line_density(lines, cfg) > cfg.density_threshold)
            & (crossing_density(lines, cfg) > cfg.crossing_threshold)).astype(np.uint8)
    win = max(3, int(round(cfg.scaled(cfg.density_window))) | 1)
    k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (win // 2 | 1, win // 2 | 1))
    zone = cv2.morphologyEx(zone, cv2.MORPH_CLOSE, k)
    n, comp, st, _ = cv2.connectedComponentsWithStats(zone, connectivity=8)
    big = np.where(st[:, cv2.CC_STAT_AREA] >= cfg.scaled(cfg.texture_min_area, 2))[0]
    return np.isin(comp, big[big > 0]).astype(np.uint8)
