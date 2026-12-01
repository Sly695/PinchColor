"""Aucune couleur imperceptible dans les palettes : le blanc et les teintes quasi blanches.

    python scripts/fix_pale_colors.py app/src/data/artworks/*.json

Une case vide est blanche : la colorier en blanc (ou presque) ne se voit pas. Pour chaque
couleur trop proche du blanc (ΔE76 < PALE), on garde sa teinte mais on l'assombrit juste
assez pour qu'elle se voie (ΔE ≈ TARGET ; le blanc pur devient un ivoire doux). Si elle
tombe alors trop près d'une autre couleur de la palette, les deux fusionnent. Ces couleurs
pâles (ΔE < LAST) prennent ensuite les DERNIERS numéros (les autres restent du clair au foncé).
Idempotent : à relancer après chaque régénération des œuvres.
"""
import json
import math
import sys

PALE = 10.0  # en dessous : imperceptible sur un écran, sur fond blanc
TARGET = 11.0  # écart visé avec le blanc après correction
LAST = 11.5  # couleurs encore très pâles (corrigées ou non) : derniers numéros
MERGE = 5.0  # deux couleurs plus proches que ça : indiscernables, on fusionne
IVORY = (0.5, 6.0)  # (a, b) Lab donnés au blanc pur : un ivoire chaud


def _lin(c):
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def _gam(c):
    c = max(0.0, min(1.0, c))
    return 12.92 * c if c <= 0.0031308 else 1.055 * c ** (1 / 2.4) - 0.055


def hex_to_lab(h):
    r, g, b = (_lin(int(h[i:i + 2], 16) / 255) for i in (1, 3, 5))
    x = (0.4124 * r + 0.3576 * g + 0.1805 * b) / 0.95047
    y = 0.2126 * r + 0.7152 * g + 0.0722 * b
    z = (0.0193 * r + 0.1192 * g + 0.9505 * b) / 1.08883
    f = lambda t: t ** (1 / 3) if t > 0.008856 else 7.787 * t + 16 / 116
    return (116 * f(y) - 16, 500 * (f(x) - f(y)), 200 * (f(y) - f(z)))


def lab_to_hex(L, a, b):
    fy = (L + 16) / 116
    fx, fz = fy + a / 500, fy - b / 200
    inv = lambda t: t**3 if t**3 > 0.008856 else (t - 16 / 116) / 7.787
    x, y, z = inv(fx) * 0.95047, inv(fy), inv(fz) * 1.08883
    r = 3.2406 * x - 1.5372 * y - 0.4986 * z
    g = -0.9689 * x + 1.8758 * y + 0.0415 * z
    bl = 0.0557 * x - 0.2040 * y + 1.0570 * z
    return "#" + "".join(f"{round(_gam(c) * 255):02X}" for c in (r, g, bl))


WHITE = hex_to_lab("#FFFFFF")


def visible(h):
    """Même teinte, assombrie (et un peu plus colorée) jusqu'à ΔE ≈ TARGET du blanc."""
    L, a, b = hex_to_lab(h)
    c = math.hypot(a, b)
    if c < 3:  # blanc ou gris très clair : ivoire chaud
        a, b = IVORY
    elif c < 8:
        a, b = a * 8 / c, b * 8 / c
    lo, hi = 70.0, 100.0
    for _ in range(30):  # dichotomie sur L
        mid = (lo + hi) / 2
        if math.dist((mid, a, b), WHITE) > TARGET:
            lo = mid
        else:
            hi = mid
    return lab_to_hex(lo, a, b)


def fix(path):
    d = json.load(open(path, encoding="utf-8"))
    pal = {int(k): v.upper() for k, v in d["palette"].items()}
    remap_hex = {}
    for k, v in pal.items():
        if math.dist(hex_to_lab(v), WHITE) < PALE:
            remap_hex[k] = visible(v)
    new_hex = {k: remap_hex.get(k, v) for k, v in pal.items()}

    # fusion : une couleur corrigée trop proche d'une autre rejoint celle-ci
    alias = {}
    for k in remap_hex:
        for o, ov in new_hex.items():
            if o != k and o not in alias and math.dist(hex_to_lab(new_hex[k]), hex_to_lab(ov)) < MERGE:
                alias[k] = o
                break
    for k in alias:  # fusions en chaîne (a → b → c) : on va jusqu'au bout
        while alias[k] in alias:
            alias[k] = alias[alias[k]]
    keys = [k for k in pal if k not in alias]

    # numérotation : couleurs normales du clair au foncé, puis les pâles corrigées
    # « pâle » = moins de LAST du blanc après correction : même résultat si on relance le script
    pale = {k for k in keys if math.dist(hex_to_lab(new_hex[k]), WHITE) < LAST}
    L = lambda k: -hex_to_lab(new_hex[k])[0]
    order = sorted([k for k in keys if k not in pale], key=L) + sorted([k for k in keys if k in pale], key=L)
    num = {old: i + 1 for i, old in enumerate(order)}
    for k, target in alias.items():
        num[k] = num[target]

    d["palette"] = {str(num[k]): new_hex[k] for k in order}
    for r in d["regions"]:
        r["color"] = num[r["color"]]
    json.dump(d, open(path, "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
    moved = [f"{pal[k]}→{new_hex[k]} (n°{num[k]})" for k in remap_hex]
    print(f"{path}: {len(pal)}→{len(order)} couleurs" + (f" · {', '.join(moved)}" if moved else ""))


if __name__ == "__main__":
    for p in sys.argv[1:]:
        fix(p)
