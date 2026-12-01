"""Tests du pipeline (méthode hybride).

    python -m unittest discover -s tests -v          # tests rapides (image de synthèse)
    PIPELINE_CC0=1 python -m unittest discover -s tests -v   # + une estampe CC0 de samples/ si présente

Chaque test écrit ses sorties (template.png, preview.png, palette.png, regions.json, lines.png)
dans tests/output/<nom>/ pour pouvoir les regarder.

Règle de droits : aucune image sous licence. L'image de test est DESSINÉE PAR CODE ci-dessous.
"""
import json
import os
import random
import re
import sys
import unittest
from pathlib import Path

import cv2
import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from pipeline import Config, analyse, run  # noqa: E402
from pipeline.lineart import load_image  # noqa: E402

OUT = ROOT / "tests" / "output"
W, H = 600, 800

# zones remarquables de l'image de synthèse (pour les assertions)
PUPILS = [(232, 300), (368, 300)]
CRACKS_BOX = (40, 560, 280, 760)       # x0, y0, x1, y1 : un bloc de pierre fissuré
GLYPHS_BOX = (330, 600, 560, 740)      # petits traits droits façon calligraphie
SKY_BOX = (0, 0, 600, 150)             # ciel peint en dégradé, sans trait
GRASS_BOX = (462, 170, 592, 470)       # herbe : hachures très denses (texture, pas des contours)
TWINS_BOX = (300, 760, 590, 796)       # deux cases de même couleur séparées par un trait fin


def synthetic_image(path: Path):
    """Une illustration simple « style animé » dessinée par code : visage, yeux, pupilles,
    cheveux noirs en aplat, ombre sans trait, ciel en dégradé, pierre fissurée, calligraphie."""
    rng = random.Random(4)
    img = np.full((H, W, 3), 245, np.uint8)
    # ciel peint : dégradé bleu → orange, sans trait
    for y in range(SKY_BOX[3]):
        t = y / SKY_BOX[3]
        img[y, :] = (int(90 + 150 * t), int(150 + 60 * t), int(230 - 120 * t))
    cv2.line(img, (0, 150), (W, 150), (20, 20, 20), 3)
    # cheveux : grand aplat noir (ne doit PAS devenir du trait)
    cv2.ellipse(img, (300, 280), (175, 190), 0, 180, 360, (15, 15, 15), -1)
    # visage
    cv2.ellipse(img, (300, 320), (150, 170), 0, 0, 360, (225, 190, 165), -1)
    cv2.ellipse(img, (300, 320), (150, 170), 0, 0, 360, (20, 20, 20), 3)
    # ombre de joue (cel-shading) : plus foncé, SANS trait
    cv2.ellipse(img, (300, 320), (150, 170), 0, 20, 160, (180, 140, 120), -1)
    cv2.ellipse(img, (300, 320), (128, 150), 0, 20, 160, (225, 190, 165), -1)
    cv2.ellipse(img, (300, 320), (150, 170), 0, 0, 360, (20, 20, 20), 3)
    # yeux : blanc cerné de trait, pupille noire pleine
    for (cx, cy) in PUPILS:
        cv2.ellipse(img, (cx, cy), (38, 24), 0, 0, 360, (250, 250, 250), -1)
        cv2.ellipse(img, (cx, cy), (38, 24), 0, 0, 360, (20, 20, 20), 3)
        cv2.circle(img, (cx, cy), 9, (12, 12, 12), -1)
    # bouche
    cv2.ellipse(img, (300, 410), (40, 16), 0, 10, 170, (20, 20, 20), 3)
    # bloc de pierre fissuré : contour net + fissures en zigzag fines
    x0, y0, x1, y1 = CRACKS_BOX
    cv2.rectangle(img, (x0, y0), (x1, y1), (170, 170, 160), -1)
    cv2.rectangle(img, (x0, y0), (x1, y1), (20, 20, 20), 3)
    for _ in range(26):
        x, y = rng.randint(x0 + 15, x1 - 15), rng.randint(y0 + 15, y1 - 15)
        pts = [(x, y)]
        for _ in range(rng.randint(5, 9)):
            x += rng.randint(-5, 5)
            y += rng.randint(-5, 5)
            pts.append((x, y))
        cv2.polylines(img, [np.array(pts)], False, (100, 100, 92), 1)  # plus clair que l'encre
    # herbe : un champ vert couvert de hachures denses (comme l'herbe des estampes)
    x0, y0, x1, y1 = GRASS_BOX
    cv2.rectangle(img, (x0, y0), (x1, y1), (95, 150, 80), -1)
    for yy in range(y0 + 8, y1 - 4, 12):          # ~30 % d'encre, comme l'herbe d'une estampe
        for xx in range(x0 + 4, x1 - 10, 8):
            cv2.line(img, (xx, yy + 6), (xx + rng.randint(1, 4), yy - rng.randint(3, 6)), (30, 55, 30), 2)
    cv2.rectangle(img, (x0, y0), (x1, y1), (20, 20, 20), 3)
    # jumelles : même couleur des deux côtés d'un trait de 2 px
    x0, y0, x1, y1 = TWINS_BOX
    cv2.rectangle(img, (x0, y0), (x1, y1), (200, 120, 160), -1)
    cv2.rectangle(img, (x0, y0), (x1, y1), (20, 20, 20), 3)
    cv2.line(img, ((x0 + x1) // 2, y0), ((x0 + x1) // 2, y1), (20, 20, 20), 2)
    # calligraphie : petits traits droits épais (à GARDER)
    gx0, gy0, gx1, gy1 = GLYPHS_BOX
    cv2.rectangle(img, (gx0, gy0), (gx1, gy1), (20, 20, 20), 3)
    for i in range(6):
        cx = gx0 + 25 + i * 36
        cv2.line(img, (cx, gy0 + 30), (cx + 16, gy0 + 30), (15, 15, 15), 4)
        cv2.line(img, (cx + 8, gy0 + 30), (cx + 8, gy0 + 52), (15, 15, 15), 4)
        cv2.line(img, (cx, gy0 + 80), (cx + 18, gy0 + 92), (15, 15, 15), 4)
    Image.fromarray(img).save(path)
    return img


def rasterize_paths(data) -> np.ndarray:
    """Combien de cases couvrent chaque pixel, d'après les SEULS chemins SVG du JSON.

    Les sommets tombent sur les coins des pixels : on rastérise en 2× et on lit les
    pixels impairs (= centres des pixels d'origine), avec la règle evenodd.
    """
    w, h = data["width"], data["height"]
    count = np.zeros((h, w), np.int32)
    for r in data["regions"]:
        mask = np.zeros((2 * h + 2, 2 * w + 2), np.uint8)
        for sub in re.findall(r"M([^Z]*)Z", r["path"]):
            pts = np.array([[float(v) for v in p.split(",")] for p in sub.split("L")]) * 2
            t = np.zeros_like(mask)
            cv2.fillPoly(t, [np.round(pts).astype(np.int32)], 1)
            mask ^= t
        count += mask[1:2 * h:2, 1:2 * w:2]
    return count


class SyntheticTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        OUT.mkdir(parents=True, exist_ok=True)
        cls.src = OUT / "synthetique.png"
        synthetic_image(cls.src)
        cls.cfg = Config(width=W, path_eps=0.0)  # contours exacts pour le test de partition
        cls.res = analyse(load_image(cls.src, cls.cfg), cls.cfg)
        cls.out = OUT / "synthetique"
        cls.stats = run(cls.src, cls.out, cls.cfg)
        with open(cls.out / "regions.json") as fh:
            cls.data = json.load(fh)

    def test_fichiers(self):
        for f in ("template.png", "preview.png", "palette.png", "regions.json", "lines.png"):
            self.assertTrue((self.out / f).exists(), f)

    def test_format_json(self):
        d = self.data
        self.assertEqual((d["width"], d["height"]), (W, H))
        self.assertIn("lineart", d)
        self.assertTrue(all(re.fullmatch(r"#[0-9a-f]{6}", v) for v in d["palette"].values()))
        for r in d["regions"]:
            self.assertEqual(set(r), {"id", "color", "label", "path"})
            self.assertEqual(set(r["label"]), {"x", "y", "size"})
            self.assertIn(str(r["color"]), d["palette"])
            self.assertTrue(r["path"].startswith("M") and r["path"].endswith("Z"))
        self.assertEqual(set(d["difficulty"]), {"level", "cells", "median_radius"})

    def test_partition_interne(self):
        """Chaque pixel appartient à exactement une case (filled), ou au trait / à une case (regions)."""
        res = self.res
        self.assertFalse((res.filled == 0).any(), "pixel sans case")
        # hors zones de texture, un pixel est case OU trait, jamais les deux ;
        # dans une zone de texture, le trait est dessiné par-dessus la case (pas une barrière)
        both = (res.regions > 0) & (res.lines > 0)
        self.assertFalse(np.any(both & (res.zone == 0)), "pixel à la fois case et trait hors texture")

    def test_partition_par_les_chemins(self):
        """D'après les seuls contours exportés : chaque pixel est couvert par EXACTEMENT une case."""
        count = rasterize_paths(self.data)
        self.assertEqual(int((count == 0).sum()), 0, "pixels sans case")
        self.assertEqual(int((count > 1).sum()), 0, "pixels dans plusieurs cases")

    def test_partition_contours_simplifies(self):
        """Avec la simplification par défaut (0,8 px), la couverture reste quasi exacte."""
        cfg = Config(width=W)
        out = OUT / "synthetique-simplifie"
        run(self.src, out, cfg)
        with open(out / "regions.json") as fh:
            count = rasterize_paths(json.load(fh))
        self.assertGreater((count == 1).mean(), 0.97)

    def _region_at(self, x, y):
        return int(self.res.filled[y, x])

    def test_pupilles_gardees(self):
        """La pupille est une case à part, plus foncée que le blanc de l'œil autour."""
        pal = self.res.palette
        for (cx, cy) in PUPILS:
            pupil, white = self._region_at(cx, cy), self._region_at(cx + 22, cy)
            self.assertNotEqual(pupil, white)
            self.assertLess(pal.centers_lab[pal.color_of[pupil]][0], 80)       # L foncé
            self.assertGreater(pal.centers_lab[pal.color_of[white]][0], 200)   # L clair

    def test_cheveux_pas_du_trait(self):
        """Le grand aplat noir est une case, pas du trait."""
        self.assertEqual(int(self.res.lines[200, 300]), 0)
        self.assertGreater(self.res.regions[200, 300], 0)

    def test_fissures_filtrees(self):
        """Les fissures en zigzag ne deviennent pas du trait (on en garde < 25 %)."""
        x0, y0, x1, y1 = CRACKS_BOX
        inner = (slice(y0 + 8, y1 - 8), slice(x0 + 8, x1 - 8))
        img = cv2.imread(str(self.src), cv2.IMREAD_GRAYSCALE)
        crack_px = (img[inner] < 140).sum()
        kept = (self.res.lines[inner] > 0).sum()
        self.assertGreater(crack_px, 0)
        self.assertLess(kept / crack_px, 0.25, f"{kept}/{crack_px} pixels de fissure gardés comme trait")

    def test_calligraphie_gardee(self):
        """Les petits traits droits (signatures, caractères) restent du trait (> 80 %)."""
        x0, y0, x1, y1 = GLYPHS_BOX
        inner = (slice(y0 + 8, y1 - 8), slice(x0 + 8, x1 - 8))
        img = cv2.imread(str(self.src), cv2.IMREAD_GRAYSCALE)
        ink = img[inner] < 100
        kept = (self.res.lines[inner] > 0) & ink
        self.assertGreater(kept.sum() / ink.sum(), 0.8)

    def test_ciel_redecoupe(self):
        """Le ciel peint (dégradé sans trait) est redécoupé en plusieurs cases."""
        x0, y0, x1, y1 = SKY_BOX
        ids = np.unique(self.res.filled[y0 + 5:y1 - 5, x0 + 5:x1 - 5])
        self.assertGreaterEqual(len(ids), 3)

    def test_herbe_texture(self):
        """Les hachures denses sont une zone de texture : quelques cases, pas des dizaines."""
        x0, y0, x1, y1 = GRASS_BOX
        inner = (slice(y0 + 6, y1 - 6), slice(x0 + 6, x1 - 6))
        self.assertGreater(self.res.zone[inner].mean(), 0.8, "zone de texture non détectée")
        self.assertGreater(self.res.lines[inner].mean(), 0.1, "le trait doit rester dessiné")
        n_after = len(np.unique(self.res.filled[inner]))
        cfg = Config(width=W, texture_zones=False, merge_thin=False, min_tap=False)
        before = analyse(load_image(self.src, cfg), cfg)
        n_before = len(np.unique(before.filled[inner]))
        self.assertLessEqual(n_after, 4)
        self.assertGreater(n_before, 5 * n_after, f"avant {n_before} cases, après {n_after}")

    def test_jumelles_fusionnees(self):
        """Même couleur de part et d'autre d'un trait de 2 px : une seule case."""
        x0, y0, x1, y1 = TWINS_BOX
        left = self._region_at(x0 + 20, (y0 + y1) // 2)
        right = self._region_at(x1 - 20, (y0 + y1) // 2)
        self.assertEqual(left, right)

    def test_taille_minimale(self):
        """Aucune case au rayon inscrit < MIN_TAP (6 mm au zoom max de l'app)."""
        from pipeline.merge import inscribed_radius
        r = inscribed_radius(self.res.regions)
        ids = np.unique(self.res.filled)
        ids = ids[ids > 0]
        self.assertGreaterEqual(r[ids].min(), self.cfg.min_tap_radius - 1e-6)

    def test_niveau_seuils(self):
        """Les seuils : facile <= 150 cases et rayon >= 12 ; moyen <= 350 et >= 8 ; sinon difficile."""
        from pipeline.labels import difficulty
        cfg = Config()  # 1000 px
        def lv(n, r):
            return difficulty({i: {"r": r} for i in range(n)}, cfg)["level"]
        self.assertEqual(lv(120, 14), "facile")
        self.assertEqual(lv(120, 9), "moyen")
        self.assertEqual(lv(300, 14), "moyen")
        self.assertEqual(lv(300, 6), "difficile")
        self.assertEqual(lv(420, 12), "difficile")

    def test_plafond(self):
        """Une image qui donnerait trop de cases est simplifiée jusqu'au plafond."""
        cfg = Config(width=W, max_cells=40)
        res = analyse(load_image(self.src, cfg), cfg)
        self.assertLessEqual(len(np.unique(res.filled)), 40)

    def test_difficulte(self):
        d = self.data["difficulty"]
        self.assertIn(d["level"], ("facile", "moyen", "difficile"))
        self.assertEqual(d["cells"], len(self.data["regions"]))
        self.assertGreater(d["median_radius"], 0)

    def test_numeros(self):
        """Numéro dans sa case ; pas de numéro (size 0) si la case est trop étroite."""
        for r in self.data["regions"]:
            x, y = r["label"]["x"], r["label"]["y"]
            self.assertEqual(self._region_at(x, y), r["id"])
            if r["label"]["size"] > 0:
                self.assertGreaterEqual(r["label"]["size"], 3.0 * 1.3 - 1e-6)
        sizes = [r["label"]["size"] for r in self.data["regions"]]
        self.assertTrue(any(s > 0 for s in sizes))

    def test_numerotation_clair_vers_fonce(self):
        """Les numéros de couleur vont du plus clair au plus foncé."""
        lum = []
        for k in sorted(self.data["palette"], key=int):
            rgb = np.uint8([[[int(self.data["palette"][k][i:i + 2], 16) for i in (1, 3, 5)]]])
            lum.append(int(cv2.cvtColor(rgb, cv2.COLOR_RGB2LAB)[0, 0, 0]))
        self.assertEqual(lum, sorted(lum, reverse=True))


class LineartOptionTest(unittest.TestCase):
    """--lineart : le calque fourni par l'artiste remplace la détection."""

    def test_calque_fourni(self):
        OUT.mkdir(parents=True, exist_ok=True)
        src = OUT / "calque-couleurs.png"
        layer = OUT / "calque-trait.png"
        img = np.full((H, W, 3), 240, np.uint8)
        alpha = np.zeros((H, W), np.uint8)
        for i, col in enumerate([(230, 120, 100), (120, 180, 220), (140, 200, 140), (240, 210, 120)]):
            x0, y0 = (i % 2) * 300, (i // 2) * 400
            img[y0:y0 + 400, x0:x0 + 300] = col
        # l'intérieur du cercle est d'une autre teinte : 8 cases distinctes attendues
        disk = np.zeros((H, W), np.uint8)
        cv2.circle(disk, (300, 400), 150, 1, -1)
        img[disk > 0] = (img[disk > 0] * 0.55).astype(np.uint8)
        cv2.circle(alpha, (300, 400), 150, 255, 4)
        cv2.line(alpha, (300, 0), (300, H), 255, 4)
        cv2.line(alpha, (0, 400), (W, 400), 255, 4)
        Image.fromarray(img).save(src)
        rgba = np.zeros((H, W, 4), np.uint8)
        rgba[..., 3] = alpha
        Image.fromarray(rgba).save(layer)

        cfg = Config(width=W, shading=False)
        out = OUT / "calque"
        run(src, out, cfg, lineart_path=layer)
        with open(out / "regions.json") as fh:
            data = json.load(fh)
        # 4 quadrants × (dedans / dehors du cercle) = 8 cases
        self.assertEqual(len(data["regions"]), 8)
        lines = np.array(Image.open(out / "lines.png"))[..., 3] > 128
        lines = cv2.resize(lines.astype(np.uint8), (W, H), interpolation=cv2.INTER_NEAREST)
        self.assertGreater(((lines > 0) & (alpha > 0)).sum() / (alpha > 0).sum(), 0.9)


@unittest.skipUnless(os.environ.get("PIPELINE_CC0") and (ROOT / "samples/cc0-sekigahara/source-hd.jpg").exists(),
                     "PIPELINE_CC0=1 pour lancer sur l'estampe CC0 de samples/")
class CC0Test(unittest.TestCase):
    """Sur une vraie estampe CC0 (Paris Musées) : partition exacte, plafond de cases respecté."""

    def test_estampe(self):
        out = OUT / "sekigahara"
        stats = run(ROOT / "samples/cc0-sekigahara/source-hd.jpg", out, Config(path_eps=0.0))
        self.assertLessEqual(stats["cells"], Config().max_cells)
        with open(out / "regions.json") as fh:
            count = rasterize_paths(json.load(fh))
        self.assertTrue(np.all(count == 1))


if __name__ == "__main__":
    unittest.main(verbosity=2)
