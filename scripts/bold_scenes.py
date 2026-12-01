"""Scènes cosy de la collection Bold & Easy : intérieurs chargés d'objets, gros trait noir,
personnages et animaux mignons aux yeux fermés, détails à l'encre (étincelles, veinures,
lignes de texte). Illustrations originales dessinées par code (aucune image source).

Utilisé par make_bold.py ; chaque fonction rend un Drawing 1000 × 1250.
"""
import math

from make_bold import Drawing

INK_FINE = 4


def arc_pts(c, r, a0, a1, n=24):
    """Points d'un arc de cercle (degrés, sens horaire écran)."""
    return [(c[0] + r * math.cos(math.radians(a0 + (a1 - a0) * i / n)),
             c[1] + r * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]


def sleeping_eyes(d, left, right, w=22):
    d.ink_arc(left, (w, w // 2), 10, 170, 7)
    d.ink_arc(right, (w, w // 2), 10, 170, 7)


def leaf(d, c, axes, angle, color="#6DBA6A", vein=True):
    k = d.ellipse(c, axes, color, angle=angle)
    if vein:  # nervure centrale
        a = math.radians(angle)
        dx, dy = axes[0] * 0.7 * math.cos(a), axes[0] * 0.7 * math.sin(a)
        d.ink_line([(c[0] - dx, c[1] - dy), (c[0] + dx, c[1] + dy)], INK_FINE)
    return k


def cat(d, body_c, facing_left=True, fur="#F2A65A", belly="#F8D7A8", inner="#F7C6C0", stripes=True):
    """Chat roulé en boule, endormi."""
    bx, by = body_c
    s = -1 if facing_left else 1
    tail = [(bx - s * 40 + 150 * math.cos(math.radians(a)) * -s, by + 30 + 55 * math.sin(math.radians(a))) for a in range(20, 170, 10)]
    d.stroke(tail, 34, fur)
    d.ellipse((bx, by), (135, 72), fur)                                 # corps
    hx, hy = bx + s * 115, by + 5
    d.poly([(hx - 62, hy - 10), (hx - 52, hy - 118), (hx + 2, hy - 52)], fur)   # oreilles
    d.poly([(hx - 2, hy - 52), (hx + 52, hy - 118), (hx + 62, hy - 10)], fur)
    d.poly([(hx - 44, hy - 58), (hx - 40, hy - 98), (hx - 14, hy - 62)], inner)
    d.poly([(hx + 14, hy - 62), (hx + 40, hy - 98), (hx + 44, hy - 58)], inner)
    d.circle((hx, hy), 62, fur)                                         # tête
    d.ellipse((hx, hy + 28), (34, 20), belly)                           # museau
    sleeping_eyes(d, (hx - 25, hy - 2), (hx + 25, hy - 2), 17)
    d.ink_line([(hx - 6, hy + 18), (hx + 6, hy + 18)], 6)               # nez
    for dy in (-6, 8):                                                   # moustaches
        d.ink_line([(hx - 40, hy + 26 + dy), (hx - 85, hy + 20 + 2 * dy)], INK_FINE)
        d.ink_line([(hx + 40, hy + 26 + dy), (hx + 85, hy + 20 + 2 * dy)], INK_FINE)
    if stripes:
        for off in (-50, -5, 40):                                        # rayures
            d.ink_line([(bx - s * off, by - 70), (bx - s * off - s * 8, by - 38)], 7)


# ------------------------------------------------------------------ 1. coin lecture
def lecture():
    """Une lectrice au casque, devant la fenêtre, un dimanche après-midi."""
    d = Drawing()
    d.rect(0, 0, 1000, 1250, "#F3E3D3")                                 # mur
    d.rect(60, 70, 580, 610, "#FFFFFF", r=24)                           # fenêtre
    panes = [d.rect(x0, y0, x0 + 215, y0 + 225, "#CFE8F5") for x0 in (92, 333) for y0 in (102, 352)]
    d.clip_to(panes)
    d.circle((480, 180), 58, "#FFE38A")                                 # soleil
    for cx, cy, r in ((165, 220, 44), (225, 190, 58), (285, 225, 40)):  # nuage
        d.circle((cx, cy), r, "#FFFFFF")
    d.ellipse((200, 620), (300, 150), "#9CC79A")                        # collines
    d.ellipse((520, 650), (260, 190), "#7FB07D")
    d.clip_to(None)
    d.ink_spark((540, 300), 16)

    d.rect(660, 80, 920, 340, "#FFFFFF", r=10)                          # affiche
    d.rect(685, 105, 895, 315, "#F7C6A3")
    d.circle((740, 165), 30, "#FFD166")
    d.poly([(685, 315), (760, 200), (805, 255), (845, 215), (895, 315)], "#8DB3A8")
    d.rect(640, 450, 950, 478, "#B9805A")                               # étagère
    x = 662
    for wdt, h, c in ((44, 120, "#E86A6A"), (38, 100, "#5B8DB8"), (48, 132, "#FFD166"), (36, 92, "#7FB5A8")):
        d.rect(x, 450 - h, x + wdt, 450, c)                             # livres
        x += wdt
    d.poly([(845, 380), (925, 380), (912, 450), (858, 450)], "#D9734E")  # petit pot
    leaf(d, (865, 345), (36, 20), -55, vein=False)
    leaf(d, (905, 340), (36, 20), 55, vein=False)

    # la lectrice
    d.ellipse((380, 610), (158, 180), "#6B4226")                       # cheveux (arrière)
    d.poly([(160, 1010), (190, 800), (270, 728), (490, 728), (570, 800), (600, 1010)], "#9BB7D4")  # pull
    d.rect(325, 655, 435, 745, "#86A6C8", r=22)                         # col roulé
    d.circle((380, 560), 115, "#F6D2B8")                                # visage
    d.ellipse((380, 488), (130, 70), "#6B4226")                         # frange
    d.ink_arc((330, 470), (60, 40), 20, 80, INK_FINE)                   # mèches
    d.ink_arc((440, 470), (60, 40), 100, 160, INK_FINE)
    sleeping_eyes(d, (335, 596), (425, 596))
    d.ink_arc((380, 636), (14, 8), 10, 170, 6)                          # sourire
    d.circle((318, 628), 19, "#F4A6A0")                                 # joues
    d.circle((442, 628), 19, "#F4A6A0")
    d.stroke(arc_pts((380, 545), 158, 190, 350), 30, "#E86A6A")        # casque
    d.rect(218, 515, 272, 640, "#E86A6A", r=22)
    d.rect(488, 515, 542, 640, "#E86A6A", r=22)
    d.ellipse((250, 905), (70, 120), "#9BB7D4", angle=-18)             # manches
    d.ellipse((510, 905), (70, 120), "#9BB7D4", angle=18)

    d.rect(0, 1010, 1000, 1250, "#C98B6B")                              # table
    d.ink_line([(40, 1110), (300, 1105), (420, 1120)], INK_FINE)        # veinures
    d.ink_line([(560, 1180), (820, 1170), (960, 1185)], INK_FINE)
    d.poly([(230, 945), (380, 972), (530, 945), (540, 1030), (380, 1055), (220, 1030)], "#5B8DB8")  # livre
    d.poly([(245, 932), (380, 960), (380, 1040), (238, 1012)], "#FFFFFF")
    d.poly([(380, 960), (515, 932), (522, 1012), (380, 1040)], "#FFFFFF")
    for i in range(3):                                                   # lignes de texte
        d.ink_line([(272, 966 + 20 * i), (355, 982 + 20 * i)], INK_FINE)
        d.ink_line([(405, 982 + 20 * i), (490, 966 + 20 * i)], INK_FINE)
    d.ellipse((262, 1000), (40, 28), "#F6D2B8", angle=-20)              # mains
    d.ellipse((498, 1000), (40, 28), "#F6D2B8", angle=20)

    d.ellipse((745, 1085), (42, 50), "#E8A0A8")                         # mug
    d.ellipse((745, 1085), (20, 28), "#C98B6B")
    d.rect(610, 1020, 735, 1160, "#E8A0A8", r=20)
    d.ellipse((672, 1024), (62, 16), "#6B4226")
    d.circle((672, 1100), 26, "#FFFFFF")
    for xx in (640, 705):                                                # vapeur
        d.stroke([(xx + 16 * math.sin(i / 1.4), 985 - i * 16) for i in range(7)], 22, "#FFFFFF")

    d.rect(790, 870, 950, 905, "#E08A63", r=10)                         # plante
    d.poly([(805, 905), (935, 905), (915, 1015), (825, 1015)], "#D9734E")
    for (lx, ly), ax, ang in (((815, 760), (62, 30), -40), ((925, 735), (62, 30), 40), ((870, 655), (34, 66), 0),
                              ((800, 830), (52, 26), -20), ((950, 815), (52, 26), 25)):
        d.ink_line([(870, 870), (lx, ly)], 8)
        leaf(d, (lx, ly), ax, ang)
    return d


# ------------------------------------------------------------------ 2. la serre
def serre():
    """Une serre douillette : escalier, plantes, thé et chat endormi sur son coussin."""
    d = Drawing()
    d.rect(0, 0, 1000, 1250, "#E9E4F2")                                 # mur
    d.rect(0, 720, 1000, 990, "#D6CBE6")                                # soubassement
    d.arch(270, 60, 750, 720, "#FFFFFF")                                # verrière
    glass = [d.arch(300, 90, 720, 720, "#CDE9F5")]
    d.clip_to(glass)
    for cx, cy, r, c in ((360, 640, 120, "#8CC084"), (520, 680, 150, "#A8D5A2"), (680, 630, 110, "#8CC084")):
        d.circle((cx, cy), r, c)                                        # jardin dehors
    d.clip_to(None)
    d.rect(496, 90, 524, 720, "#FFFFFF")                                # montants
    d.rect(300, 380, 720, 408, "#FFFFFF")
    for p in ((350, 200), (660, 260), (430, 300)):
        d.ink_spark(p, 18)

    d.rect(0, 990, 1000, 1250, "#D9C9B5")                               # sol en damier
    floor = int(d.lab[1100, 500])
    d.grid(floor, (200, 400, 600, 800), (1120,), ("#D9C9B5", "#EADCC8"))

    for i in range(6):                                                   # escalier
        x1, y0 = 290 - 38 * i, 990 - 72 * (i + 1)
        d.rect(20, y0 + 26, x1, y0 + 72, "#B9805A")
        d.rect(20, y0, x1 + 12, y0 + 26, "#F3E1C7")
    rail = [(305 - 38 * i, 990 - 72 * i - 110) for i in range(6)]
    d.ink_line(rail, 9)
    for i in range(6):
        d.ink_line([(rail[i][0], rail[i][1]), (rail[i][0], 990 - 72 * (i + 1))], 6)

    d.rect(318, 860, 462, 892, "#E08A63", r=8)                          # grande plante
    d.poly([(330, 892), (450, 892), (432, 990), (348, 990)], "#D9734E")
    for (lx, ly), ax, ang in (((330, 700), (70, 34), -50), ((450, 680), (70, 34), 50), ((390, 600), (38, 76), 0),
                              ((300, 790), (60, 28), -15), ((480, 790), (60, 28), 15)):
        d.ink_line([(390, 860), (lx, ly)], 8)
        leaf(d, (lx, ly), ax, ang, "#5E9E5A")

    d.ink_line([(880, 0), (880, 170)], 6)                               # suspension
    for (lx, ly), ang in (((830, 270), 70), ((860, 330), 85), ((905, 300), 100), ((935, 250), 110)):
        leaf(d, (lx, ly), (40, 20), ang, "#6DBA6A", vein=False)
    d.pie((880, 175), (80, 55), 0, 180, "#F4A261")

    d.rect(735, 855, 775, 985, "#B9805A")                               # guéridon
    d.ellipse((755, 985), (70, 16), "#B9805A")
    d.ellipse((755, 852), (150, 34), "#C98B6B")
    d.ellipse((805, 790), (30, 36), "#7FB5A8")                          # théière
    d.ellipse((805, 790), (14, 20), "#E9E4F2")
    d.poly([(690, 795), (640, 745), (658, 738), (705, 775)], "#7FB5A8")
    d.ellipse((740, 795), (66, 52), "#7FB5A8")
    d.pie((740, 752), (36, 24), 180, 360, "#5B8DB8")
    d.circle((740, 722), 16, "#5B8DB8")
    d.rect(830, 795, 885, 845, "#F28FAD", r=8)                          # tasse

    d.rect(860, 905, 980, 990, "#D9734E", r=8)                          # champignons
    d.rect(890, 855, 912, 905, "#F3E1C7")
    d.rect(944, 835, 966, 905, "#F3E1C7")
    d.pie((900, 860), (48, 38), 180, 360, "#E86A6A")
    d.pie((955, 840), (40, 34), 180, 360, "#B18FD8")
    for c in ((885, 840), (918, 835), (950, 822)):
        d.circle(c, 12, "#FFFFFF")

    for i, (c, wdt) in enumerate((("#5B8DB8", 170), ("#FFD166", 150), ("#E86A6A", 160))):  # livres
        x0 = 40 + 10 * (i % 2)
        d.rect(x0, 1170 - 42 * (i + 1), x0 + wdt, 1170 - 42 * i, c, r=6)
        d.ink_line([(x0 + 20, 1170 - 42 * i - 21), (x0 + wdt - 20, 1170 - 42 * i - 21)], INK_FINE)

    d.ellipse((540, 1110), (200, 62), "#E8A0A8")                       # coussin
    d.ellipse((540, 1100), (160, 40), "#F2B5B5")
    cat(d, (560, 1050), facing_left=True, fur="#A7A9C2", belly="#E3E4EE", inner="#F7C6C0")
    return d


# ------------------------------------------------------------------ 3. cuisine du dimanche
def cuisine():
    """Cuisine du dimanche : bocaux, pain frais, corbeille de fruits."""
    d = Drawing()
    d.rect(0, 0, 1000, 1250, "#FFF1DC")                                 # mur
    d.rect(330, 60, 670, 360, "#FFFFFF", r=16)                          # fenêtre
    sky = [d.rect(355, 85, 645, 335, "#CFE8F5")]
    d.clip_to(sky)
    d.circle((560, 170), 50, "#FFE38A")
    d.ellipse((450, 360), (200, 90), "#9CC79A")
    d.clip_to(None)
    d.rect(487, 85, 513, 335, "#FFFFFF")
    for x0, c in ((370, "#E86A6A"), (560, "#F28FAD")):                  # pots sur le rebord
        d.rect(x0, 300, x0 + 70, 360, "#D9734E", r=6)
        d.circle((x0 + 35, 275), 30, c)

    d.circle((150, 170), 85, "#FFFFFF")                                 # horloge
    d.ink_line([(150, 170), (150, 115)], 7)
    d.ink_line([(150, 170), (190, 190)], 7)
    d.ink_line([(800, 60), (950, 60)], 8)                               # barre à ustensiles
    d.ink_line([(830, 60), (830, 120)], 5)
    d.circle((830, 190), 70, "#5B8DB8")                                 # poêle
    d.circle((830, 190), 45, "#4E7499")
    d.ink_line([(920, 60), (920, 250)], 12)                             # louche
    d.pie((920, 250), (36, 30), 0, 180, "#F6C85F")

    d.rect(50, 460, 950, 488, "#B9805A")                                # étagère
    for x0, h, body, lid, label in ((80, 120, "#FFF7E6", "#E86A6A", "#FFD166"), (230, 100, "#FFF7E6", "#7FB5A8", "#F28FAD"),
                                     (370, 135, "#FFF7E6", "#FFD166", "#B18FD8"), (650, 110, "#FFF7E6", "#B18FD8", "#7FB5A8"),
                                     (800, 125, "#FFF7E6", "#5B8DB8", "#FFD166")):
        d.rect(x0, 460 - h, x0 + 110, 460, body, r=14)                  # bocaux
        d.rect(x0 + 8, 460 - h - 28, x0 + 102, 460 - h + 6, lid, r=6)
        d.ellipse((x0 + 55, 460 - h // 2), (34, 24), label)
    d.ellipse((560, 420), (58, 40), "#F4A261")                          # théière
    d.pie((560, 385), (28, 18), 180, 360, "#F4A261")

    d.rect(0, 488, 1000, 720, "#FFFFFF")                                # crédence
    tiles = int(d.lab[600, 500])
    d.grid(tiles, (125, 250, 375, 500, 625, 750, 875), (604,), ("#BFE3F2", "#FFFFFF"))

    d.rect(0, 740, 1000, 1140, "#7FB5A8")                               # placards
    for x0 in (60, 530):
        d.rect(x0, 775, x0 + 410, 850, "#8CC2B5", r=10)                 # tiroirs
        d.rect(x0 + 165, 802, x0 + 245, 824, "#F6C85F", r=8)
        d.rect(x0, 880, x0 + 410, 1110, "#8CC2B5", r=12)                # portes
    towel = d.poly([(530, 1000), (620, 1000), (610, 1120), (540, 1120)], "#FFFFFF")  # torchon
    d.grid(towel, (), (1040, 1070), ("#FFFFFF", "#E86A6A"))
    d.circle((430, 995), 20, "#F6C85F")
    d.circle((575, 995), 20, "#F6C85F")
    d.rect(0, 1140, 1000, 1250, "#E9D8C4")                              # carrelage du sol
    floor = int(d.lab[1200, 500])
    d.grid(floor, (166, 333, 500, 666, 833), (), ("#E9D8C4", "#C9B8A4"))
    d.ellipse((230, 1195), (90, 30), "#F28FAD")                         # gamelle du chat
    d.pie((230, 1185), (62, 22), 180, 360, "#9C6744")
    d.rect(0, 700, 1000, 745, "#E9D8C4")                                # plan de travail

    d.rect(90, 640, 400, 705, "#D9A35F", r=14)                          # planche
    d.circle((420, 672), 26, "#D9A35F")
    d.circle((420, 672), 10, "#E9D8C4")
    d.pie((240, 645), (125, 70), 180, 360, "#E0A35A")                   # pain
    for xx in (190, 240, 290):
        d.ink_line([(xx - 15, 610), (xx + 15, 590)], 6)
    for c, r, col in (((690, 615), 48, "#F4A261"), ((770, 590), 52, "#E86A6A"), ((850, 620), 46, "#9CC79A")):
        d.circle(c, r, col)                                             # fruits
    d.ink_line([(770, 540), (780, 515)], 6)
    leaf(d, (805, 525), (24, 12), -20, "#5E9E5A", vein=False)
    d.pie((770, 640), (150, 68), 0, 180, "#5B8DB8")                     # corbeille
    d.ink_arc((770, 655), (110, 30), 20, 160, INK_FINE)
    return d


# ------------------------------------------------------------------ 4. la sieste
def sieste():
    """La sieste du chat sur la couette en patchwork, un soir de pleine lune."""
    d = Drawing()
    d.rect(0, 0, 1000, 1250, "#DCE3F5")                                 # mur
    d.rect(0, 1010, 1000, 1250, "#C98B6B")                              # parquet
    for y in (1090, 1170):
        d.ink_line([(0, y), (1000, y)], INK_FINE)
    for x, y in ((300, 1010), (700, 1090), (150, 1170), (550, 1170)):
        d.ink_line([(x, y), (x, y + 80)], INK_FINE)

    d.rect(600, 90, 930, 440, "#FFFFFF", r=14)                          # fenêtre de nuit
    night = [d.rect(625, 115, 905, 415, "#34407A")]
    d.clip_to(night)
    d.circle((800, 210), 58, "#FFE38A")
    d.circle((828, 190), 50, "#34407A")
    for c in ((680, 180), (700, 330), (860, 350)):
        d.star(c, 30, "#FFE38A")
    d.clip_to(None)

    garland = [(40 + i * 46, 70 + 40 * math.sin(i / 3.2)) for i in range(13)]  # guirlande
    d.ink_line(garland, 5)
    for i, (gx, gy) in enumerate(garland[1::2]):
        d.circle((int(gx), int(gy) + 22), 18, ("#FFD166", "#F28FAD", "#7FB5A8")[i % 3])

    d.rect(50, 470, 580, 820, "#B9805A", r=70)                          # tête de lit
    d.rect(95, 515, 535, 760, "#C98B6B", r=40)
    d.rect(70, 960, 110, 1060, "#9C6744")                               # pieds
    d.rect(520, 960, 560, 1060, "#9C6744")
    quilt = d.rect(30, 730, 600, 990, "#F2B5B5", r=24)                  # couette en patchwork
    d.grid(quilt, (172, 315, 458), (860,), ("#F2B5B5", "#FFF3B0"))
    d.ellipse((190, 700), (130, 58), "#FFFFFF")                         # oreiller
    cat(d, (390, 745), facing_left=True)

    d.rect(650, 790, 870, 1010, "#E0C3A0", r=10)                        # table de nuit
    d.ink_line([(650, 890), (870, 890)], 7)
    d.circle((760, 845), 15, "#B9805A")
    d.circle((760, 950), 15, "#B9805A")
    d.rect(700, 770, 820, 795, "#9C6744", r=6)                          # lampe
    d.rect(748, 650, 772, 772, "#9C6744")
    d.poly([(680, 655), (840, 655), (805, 545), (715, 545)], "#FFD166")
    for p in ((680, 560), (850, 600)):
        d.ink_spark(p, 14)
    d.rect(800, 740, 860, 790, "#E86A6A", r=8)                          # tasse

    d.ellipse((520, 1145), (330, 75), "#B18FD8")                        # tapis
    d.ellipse((520, 1145), (240, 45), "#D6C3F0")
    d.ellipse((860, 1150), (60, 30), "#F28FAD")                         # chaussons
    d.ellipse((900, 1200), (60, 30), "#F28FAD")
    return d


SCENES = {"lecture": lecture, "serre": serre, "cuisine": cuisine, "sieste": sieste}
