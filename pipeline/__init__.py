"""Pipeline de conversion image → coloriage par numéros (méthode hybride).

Étapes : extract_lineart → build_regions → split_painted_regions → build_palette
→ place_labels → export. Voir pipeline/core.py pour l'enchaînement.
"""
from .config import Config
from .core import Result, analyse, run
from .export import export, region_path
from .labels import place_labels
from .lineart import extract_lineart, load_image, load_lineart
from .palette import Palette, build_palette
from .regions import build_regions, fill_gaps, split_painted_regions

__all__ = ["Config", "Result", "analyse", "run", "export", "region_path", "place_labels", "extract_lineart",
           "load_image", "load_lineart", "Palette", "build_palette", "build_regions", "fill_gaps",
           "split_painted_regions"]
