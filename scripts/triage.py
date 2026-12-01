"""Tri des œuvres candidates : lesquelles passent PARFAITEMENT dans le pipeline actuel ?

On ne touche pas au pipeline. Pour chaque image, on lance scripts/paint_hybrid.py,
puis on mesure des critères objectifs sur ses sorties :

  - luminosité   : moyenne de L (Lab) de l'image source. Trop sombre = cases noires indiscernables.
  - aplats noirs : part des pixels très sombres. Fond ou cheveux noirs = mauvais pour le coloriage.
  - densité trait: part de pixels de trait. Trop haute = texture (herbe, motifs) prise pour du trait.
  - cases        : nombre de cases (plafonné à 500 par le pipeline). Visé : 90 à 350.
  - niveau       : facile / moyen / difficile, calculé par le pipeline (affiché, non noté).
  - couleurs     : nombre de couleurs de la palette.

Chaque critère donne une note de 0 à 1 ; le score est la moyenne pondérée, sur 100.
Étalonnage : Sekigahara (cc0-sekigahara, bien converti) doit sortir « parfait ».
« Parfait » = score >= 75 ET aucun critère éliminatoire.

On lance le pipeline (module pipeline/) sur chaque image.
Usage : python scripts/triage.py samples/kisokaido/src samples/kisokaido/out
Sorties : <out>/<image>/... (sorties du pipeline), <out>/triage.csv, <out>/triage.md,
          <out>/planche.jpg (vignettes des meilleures, original | colorié)
"""
import csv
import json
import subprocess
import sys
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

SRC, OUT = Path(sys.argv[1]), Path(sys.argv[2])
PIPELINE = Path(__file__).resolve().parent / "paint_hybrid.py"  # ligne de commande du module pipeline/
OUT.mkdir(parents=True, exist_ok=True)


def ramp(x, bad, good):
    """0 à `bad`, 1 à `good`, linéaire entre les deux (marche dans les deux sens)."""
    t = (x - bad) / (good - bad)
    return float(min(max(t, 0.0), 1.0))


def measure(img_path: Path, out_dir: Path):
    if not (out_dir / "regions.json").exists():
        r = subprocess.run([sys.executable, str(PIPELINE), str(img_path), str(out_dir)],
                           capture_output=True, text=True)
        if r.returncode != 0:
            return {"erreur": r.stderr.strip().splitlines()[-1] if r.stderr else "échec"}

    im = Image.open(img_path).convert("RGB")
    im.thumbnail((600, 600))  # assez pour des statistiques globales
    src = np.array(im)
    lab = cv2.cvtColor(src, cv2.COLOR_RGB2LAB)
    lum = float(lab[..., 0].mean() / 255 * 100)
    gray = cv2.cvtColor(src, cv2.COLOR_RGB2GRAY)
    dark = float((gray < 45).mean())

    lines = np.array(Image.open(out_dir / "lines.png"))[..., 3]
    line_density = float((lines > 128).mean())

    with open(out_dir / "regions.json") as fh:
        data = json.load(fh)
    n_cells = len(data["regions"])
    n_colors = len(data["palette"])
    level = data.get("difficulty", {}).get("level", "?")

    notes = {
        "luminosite": ramp(lum, 25, 45),          # < 25 trop sombre, > 45 parfait (estampes : fonds souvent sombres)
        "aplats_noirs": ramp(dark, 0.30, 0.10),   # > 30 % mauvais, < 10 % parfait
        "densite_trait": ramp(line_density, 0.25, 0.12),  # > 25 % texture, < 12 % net
        "cases": min(ramp(n_cells, 40, 90), ramp(n_cells, 500, 350)),  # 90 à 350 idéal
        "couleurs": min(ramp(n_colors, 6, 10), ramp(n_colors, 24, 18)),
    }
    poids = {"luminosite": 2, "aplats_noirs": 2, "densite_trait": 2, "cases": 1.5, "couleurs": 0.5}
    score = 100 * sum(notes[k] * poids[k] for k in notes) / sum(poids.values())
    elimine = [k for k, v in notes.items() if v == 0.0]
    return {
        "luminosite": round(lum, 1), "aplats_noirs_%": round(100 * dark, 1),
        "densite_trait_%": round(100 * line_density, 1), "cases": n_cells, "niveau": level, "couleurs": n_colors,
        "score": round(score), "eliminatoire": ", ".join(elimine),
        "verdict": "parfait" if score >= 75 and not elimine else ("à revoir" if score >= 55 else "écarter"),
    }


images = sorted(p for p in SRC.iterdir() if p.suffix.lower() in (".jpg", ".jpeg", ".png"))
meta = {}
series = SRC.parent / "series.json"
if series.exists():
    meta = {Path(o["file"]).name: o for o in json.load(open(series, encoding="utf-8"))}

rows = []
for i, p in enumerate(images, 1):
    m = measure(p, OUT / p.stem)
    row = {"image": p.name, "titre": meta.get(p.name, {}).get("label", ""), **m}
    rows.append(row)
    print(f"[{i}/{len(images)}] {p.stem[:40]:40s} {m.get('score', '-'):>4} {m.get('verdict', m.get('erreur'))}",
          flush=True)

rows.sort(key=lambda r: -r.get("score", -1))
keys = ["image", "titre", "score", "verdict", "eliminatoire", "luminosite", "aplats_noirs_%", "densite_trait_%",
        "cases", "niveau", "couleurs", "erreur"]
with open(OUT / "triage.csv", "w", newline="", encoding="utf-8") as fh:
    w = csv.DictWriter(fh, fieldnames=keys, extrasaction="ignore")
    w.writeheader()
    w.writerows(rows)

# planche contact : original | facile colorié, pour les 24 meilleures
best = [r for r in rows if "score" in r][:24]
TW, TH = 220, 300
font = ImageFont.truetype("C:/Windows/Fonts/arial.ttf", 18) if Path("C:/Windows/Fonts/arial.ttf").exists() \
    else ImageFont.load_default()
cols = 4
sheet = Image.new("RGB", (cols * (2 * TW + 30), -(-len(best) // cols) * (TH + 40)), "white")
d = ImageDraw.Draw(sheet)
for k, r in enumerate(best):
    x0, y0 = (k % cols) * (2 * TW + 30), (k // cols) * (TH + 40)
    a = Image.open(SRC / r["image"]).convert("RGB"); a.thumbnail((TW, TH))
    b = Image.open(OUT / Path(r["image"]).stem / "preview.png").convert("RGB"); b.thumbnail((TW, TH))
    sheet.paste(a, (x0 + 5, y0 + 5)); sheet.paste(b, (x0 + TW + 10, y0 + 5))
    d.text((x0 + 5, y0 + TH + 10), f"#{k + 1}  {r['score']}  {r['verdict']}  {r['cases']} cases  {r['niveau']}",
           fill="black", font=font)
sheet.save(OUT / "planche.jpg", quality=85)

n_ok = sum(r.get("verdict") == "parfait" for r in rows)
with open(OUT / "triage.md", "w", encoding="utf-8") as fh:
    fh.write(f"# Tri pipeline : {len(rows)} œuvres, {n_ok} « parfaites »\n\n")
    fh.write("| # | score | verdict | titre | cases | niveau | lum. | noir % | trait % |\n")
    fh.write("| ---: | ---: | --- | --- | ---: | --- | ---: | ---: | ---: |\n")
    for k, r in enumerate(rows, 1):
        if "score" not in r:
            fh.write(f"| {k} | — | erreur | {r['titre']} | {r.get('erreur', '')} | | | | |\n")
            continue
        fh.write(f"| {k} | {r['score']} | {r['verdict']} | {r['titre'][:60]} | "
                 f"{r['cases']} | {r['niveau']} | {r['luminosite']} | "
                 f"{r['aplats_noirs_%']} | {r['densite_trait_%']} |\n")
print(f"\n{n_ok} parfaites sur {len(rows)}. Voir {OUT / 'triage.md'} et {OUT / 'planche.jpg'}")
