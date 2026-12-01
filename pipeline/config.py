"""Paramètres du pipeline. Les valeurs par défaut sont calées pour une image de 1000 px de large."""
from dataclasses import dataclass


@dataclass
class Config:
    # --- entrée -------------------------------------------------------------
    width: int = 1000            # largeur de travail (l'image est redimensionnée)
    n_colors: int = 20           # couleurs max de la palette (avant fusion)
    shading: bool = True         # frontières d'ombre (cel-shading) = cases séparées
    seed: int = 0

    # --- 1. trait -------------------------------------------------------------
    adapt_block: int = 15        # seuil adaptatif MEAN_C : taille de bloc
    adapt_c: int = 18            # … et constante C
    dark_gray: int = 45          # gris < 45 = trait aussi
    fill_open: int = 9           # ouverture 9×9 : les grands aplats noirs ne sont pas du trait
    min_dust: int = 30           # composantes de trait plus petites = poussière

    # textures et fissures : composantes de trait trop courtes ou trop irrégulières
    filter_texture: bool = True
    min_stroke_len: int = 8      # diagonale de la boîte englobante en dessous = poussière
    short_stroke_len: int = 60   # en dessous de cette diagonale, on teste forme et épaisseur
    min_thickness: float = 1.6   # aire / longueur du squelette : en dessous = fin comme une fissure
    max_tortuosity: float = 2.6  # longueur du squelette / diagonale : au-delà = zigzag
    max_blobbiness: float = 0.6  # aire / aire de la boîte : au-delà = tache, pas un trait
    ink_gray: int = 75           # teinte moyenne ≤ 75 = encre : un petit trait foncé est toujours gardé

    # pupilles et petites taches noires isolées : gardées comme cases
    keep_dark_spots: bool = True
    dark_spot_gray: int = 70
    dark_spot_min_area: int = 8
    dark_spot_max_area: int = 450
    dark_spot_min_circularity: float = 0.5   # 4πA/P² (1 = disque parfait)

    # zones de texture (hachures, herbe, motifs) : trait dessiné mais pas barrière
    texture_zones: bool = True
    density_window: int = 31         # fenêtre du flou moyen sur le masque de trait (px)
    density_threshold: float = 0.25  # densité de trait au-delà = texture…
    crossing_threshold: float = 0.12  # … ET passages trait/fond par px au-delà (beaucoup de traits distincts)
    texture_min_area: int = 4000     # zones plus petites ignorées (un œil, une signature)

    # --- 2. frontières d'ombre -----------------------------------------------
    canny_l: tuple = (40, 90)
    canny_ab: tuple = (30, 60)

    # --- 3. cases -------------------------------------------------------------
    min_area: int = 40           # cases plus petites absorbées par le trait

    # --- 4. hybride : grandes cases peintes redécoupées par couleur -----------
    big_area: int = 2500
    color_std: float = 9.0       # écart-type Lab moyen au-delà duquel on redécoupe
    min_split: int = 180         # morceaux plus petits refusionnés (même case d'origine)
    split_median: int = 7

    # --- 5. palette -------------------------------------------------------------
    merge_dist: float = 10.0     # couleurs à moins de 10 en Lab = indiscernables

    # --- 5b. fusions après couleurs ---------------------------------------------
    merge_thin: bool = True
    max_thin_gap: float = 3.0      # même couleur de part et d'autre d'un trait <= 3 px : une seule case
    # taille minimale d'une case : ~6 mm de diamètre au zoom maximal de l'app
    min_tap: bool = True
    min_tap_mm: float = 6.0
    app_max_zoom: float = 12.0     # zoom max de l'app (ZoomControl)
    phone_width_pt: float = 360.0  # largeur d'écran de référence (points)
    pt_per_mm: float = 6.3         # ~160 points par pouce

    # --- 6. numéros -------------------------------------------------------------
    min_label_radius: float = 3.0   # rayon libre < 3 px : pas de numéro (size = 0)
    label_size_ratio: float = 1.3   # taille du chiffre = 1,3 × rayon libre…
    max_label_size: float = 24.0    # … plafonnée

    # --- export -------------------------------------------------------------------
    path_eps: float = 0.8        # simplification des contours (px) ; 0 = exact
    render_scale: int = 2        # template.png et lines.png rendus en 2×

    # niveau calculé (exporté dans regions.json), pour 1000 px de large :
    #   facile    : <= 150 cases ET rayon inscrit médian >= 12 px  (~5-8 min, presque sans zoom)
    #   moyen     : <= 350 cases ET rayon médian >= 8 px          (~10-20 min, zoom ponctuel)
    #   difficile : le reste, plafonné à max_cells                (~20-30 min, zoom fréquent)
    easy_max_cells: int = 150
    easy_min_radius: float = 12.0
    medium_max_cells: int = 350
    medium_min_radius: float = 8.0
    # plafond : au-delà, l'œuvre est simplifiée (fusion des plus petites cases) jusqu'à passer dessous
    max_cells: int = 500

    @property
    def min_tap_radius(self) -> float:
        """Rayon inscrit minimal d'une case, en px de l'image de travail.

        Au zoom max, 1 px image = (phone_width_pt / width) x app_max_zoom points à l'écran.
        6 mm ~ 38 pt de diamètre -> ~4,4 px de rayon pour une image de 1000 px.
        """
        pt_per_px = self.phone_width_pt / self.width * self.app_max_zoom
        return self.min_tap_mm * self.pt_per_mm / 2 / pt_per_px

    def scaled(self, value: float, power: int = 1) -> float:
        """Adapte un seuil calé pour 1000 px à la largeur de travail."""
        return value * (self.width / 1000) ** power
