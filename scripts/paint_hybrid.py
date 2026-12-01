"""Coloriage par numéros, méthode HYBRIDE (trait du dessin + découpage couleur des décors peints).

Le code vit désormais dans le module `pipeline/` (fonctions séparées, configurable, testé).
Ce script garde l'ancienne ligne de commande :

    python scripts/paint_hybrid.py input.png out_dir [n_colors=20] [width=1000] [shading=1]
                                   [--lineart calque.png] [--single]

Voir `python -m pipeline --help`.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from pipeline.cli import main  # noqa: E402

if __name__ == "__main__":
    main()
