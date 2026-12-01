"""Ligne de commande.

    python -m pipeline image.png sortie/ [--colors 20] [--width 1000] [--no-shading]
                                          [--lineart calque.png]

Compatibilité avec l'ancien script : python scripts/paint_hybrid.py input out [n_colors] [width] [shading 0/1]
"""
import argparse
import time

from .config import Config
from .core import run


def main(argv=None):
    p = argparse.ArgumentParser(prog="pipeline", description="Image → coloriage par numéros (méthode hybride).")
    p.add_argument("input")
    p.add_argument("out")
    p.add_argument("legacy", nargs="*", type=int, help="(ancien format) n_colors width shading")
    p.add_argument("--colors", type=int, default=None, help="couleurs max (défaut 20)")
    p.add_argument("--width", type=int, default=None, help="largeur de travail en px (défaut 1000)")
    p.add_argument("--no-shading", action="store_true", help="ne pas séparer les ombres en cases")
    p.add_argument("--lineart", help="calque de trait fourni par l'artiste (PNG transparent ou noir sur blanc)")
    p.add_argument("--no-texture-filter", action="store_true", help="garder toutes les composantes de trait")
    p.add_argument("--no-dark-spots", action="store_true", help="ne pas garder les pupilles comme cases")
    p.add_argument("--no-texture-zones", action="store_true", help="hachures denses = barrières (ancien comportement)")
    p.add_argument("--no-merge", action="store_true", help="ni fusion par-dessus trait fin, ni taille minimale")
    p.add_argument("--max-cells", type=int, default=None, help="plafond de cases (défaut 500) : au-delà, l'œuvre est simplifiée")
    a = p.parse_args(argv)

    cfg = Config()
    legacy = a.legacy + [None] * 3
    cfg.n_colors = a.colors or legacy[0] or cfg.n_colors
    cfg.width = a.width or legacy[1] or cfg.width
    cfg.shading = not a.no_shading and (legacy[2] is None or bool(legacy[2]))
    cfg.filter_texture = not a.no_texture_filter
    cfg.keep_dark_spots = not a.no_dark_spots
    cfg.texture_zones = not a.no_texture_zones
    cfg.merge_thin = cfg.min_tap = not a.no_merge
    if a.max_cells:
        cfg.max_cells = a.max_cells

    t = time.time()
    s = run(a.input, a.out, cfg, a.lineart)
    simplified = f" (simplifiée depuis {s['cells_before_cap']})" if s["cells_before_cap"] > s["cells"] else ""
    print(f"{s['colors']} couleurs, {s['cells']} cases{simplified} ({s['labelled']} numérotées) -> niveau : {s['difficulty']}")
    print(f"{time.time() - t:.1f} s -> {a.out}")


if __name__ == "__main__":
    main()
