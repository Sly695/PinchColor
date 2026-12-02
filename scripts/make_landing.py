"""Images de la landing page (landing/assets/) : autocollants, image de partage, œuvre de la démo.

Réutilise les autocollants du splash (scripts/make_splash.py) : nos œuvres détourées,
bordure blanche, contour et ombre d'encre.

Usage : python scripts/make_landing.py
Sorties : landing/assets/stickers/<id>.webp   (autocollants de la page)
          landing/assets/og.png                (aperçu des liens partagés, 1200×630)
          landing/assets/demo.json + demo-lines.png (« La sieste » : animation de secours)
          landing/assets/demo.webm + demo-poster.jpg (la vidéo de la démo, depuis media/demo-pot-de-fleurs.mp4)

La vidéo brute (enregistrement d'écran iPhone, ~33 Mo) reste dans media/, hors git et hors site :
on la recadre (sans la barre d'état), on la réduit à 432 px et 20 images/s, en WebM VP9 (~3,5 Mo).
"""
import json
import shutil

import cv2
from pathlib import Path

from PIL import Image

import make_splash as ms

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "landing" / "assets"
(OUT / "stickers").mkdir(parents=True, exist_ok=True)

# 1) autocollants
stickers = {}
for art in ["chat", "tasse", "fleurs", "montgolfiere", "poisson", "maison"]:
    im = ms.sticker(art, bridge=26 if art == "montgolfiere" else 20)
    stickers[art] = im
    small = im.copy()
    small.thumbnail((420, 420), Image.LANCZOS)
    small.save(OUT / "stickers" / f"{art}.webp", quality=88, method=6)

# 2) image de partage (Open Graph) : titre + autocollants sur fond pêche à pois
W, H = 1200, 630
og = Image.new("RGBA", (W, H), (*ms.BG, 255))
d = ms.ImageDraw.Draw(og)
for j, y in enumerate(range(16, H, 48)):
    for x in range(16 + (24 if j % 2 else 0), W, 48):
        d.ellipse((x - 5, y - 5, x + 5, y + 5), fill=ms.DOT)
ms.place(og, stickers["chat"], 1000, 420, 330, -6)
ms.place(og, stickers["tasse"], 175, 450, 210, 8)
ms.place(og, stickers["montgolfiere"], 1080, 130, 170, 8)
ms.place(og, stickers["fleurs"], 120, 150, 170, -8)
ms.place(og, ms.title([("INKY", None), ("COLOR", ms.LETTERS)], size=230), W / 2 - 20, 245, 600, -2)
ms.place(og, ms.pill("coloriage par numéros · sans pub", 46, (255, 226, 120)), W / 2 - 20, 520, 600, 1)
og.convert("RGB").save(OUT / "og.png", optimize=True)

# 3) l'œuvre de la démo, allégée (seulement ce que la page utilise)
src = json.load(open(ROOT / "app" / "src" / "data" / "artworks" / "sieste.json"))
demo = {
    "width": src["width"],
    "height": src["height"],
    "palette": src["palette"],
    "regions": [{"color": r["color"], "label": r["label"], "path": r["path"]} for r in src["regions"]],
}
(OUT / "demo.json").write_text(json.dumps(demo, separators=(",", ":")), encoding="utf-8")
shutil.copy(ROOT / "app" / "assets" / "artworks" / "sieste-lines.png", OUT / "demo-lines.png")
# 4) la vidéo de la démo
VIDEO = ROOT / "media" / "demo-pot-de-fleurs.mp4"
if VIDEO.exists():
    TOP, VW, STEP = 150, 432, 3        # barre d'état iPhone (en px), largeur, 1 image sur 3 (60 → 20 i/s)
    cap = cv2.VideoCapture(str(VIDEO))
    sw, sh, fps = int(cap.get(3)), int(cap.get(4)), cap.get(5)
    VH = int((sh - TOP) * VW / sw) // 2 * 2
    out = cv2.VideoWriter(str(OUT / "demo.webm"), cv2.VideoWriter_fourcc(*"VP90"), fps / STEP, (VW, VH))
    frames, i = [], 0
    while True:
        ok, f = cap.read()
        if not ok:
            break
        if i % STEP == 0:
            f = cv2.resize(f[TOP:], (VW, VH), interpolation=cv2.INTER_AREA)
            out.write(f)
            frames.append(i)
            if len(frames) == 1 or i // STEP == int(cap.get(7) * 0.55) // STEP:
                poster = f
        i += 1
    out.release()
    cv2.imwrite(str(OUT / "demo-poster.jpg"), poster, [cv2.IMWRITE_JPEG_QUALITY, 82])
print("écrit :", OUT)
