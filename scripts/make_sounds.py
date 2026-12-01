"""Génère les sons de l'app (aucune banque de sons : tout est synthétisé, donc libres de droits).

    python scripts/make_sounds.py app/assets/sounds                       # sons par défaut
    python scripts/make_sounds.py app/assets/sounds --brush marqueur --chime carillon
    python scripts/make_sounds.py <dossier> --preview                     # toutes les variantes + page d'écoute

Famille « cosy » : pas d'aigus agressifs, attaques douces, une petite réverbération de pièce.

- felt_1..4.wav   : un griffonnage de feutre sur papier (4 variantes, jouées au hasard).
    asmr      : une feuille qui effleure le papier, « chhh » lisse et lent (par défaut)
    feutre    : feutre fin, allers-retours rapides, petit couinement discret
    marqueur  : gros marqueur biseauté, traits plus larges, couine plus, plus grave
    doux      : feutre usé, frottement velouté, sans couinement
  (synthèse par grains de friction + couinement de la pointe : voir felt() ;
   les anciens pinceaux soft / pastel / aquarelle restent disponibles via --brush)
- color_done.wav  : une couleur est terminée.
    pop       : bouchon qui se clipse + bulle ronde + souffle de cloche (ASMR)
    bouchon   : le « clic » du bouchon remis sur le feutre (ASMR)
    bulles    : deux bulles qui éclatent, « plop-plip » (ASMR, par défaut)
    kalimba   : deux notes de kalimba, rondes et boisées
    carillon  : petit carillon à vent, trois notes douces
    marimba   : deux notes de marimba feutrée, chaudes et graves
- artwork_done.wav : petit arpège de kalimba, l'œuvre est terminée.
- wrong.wav       : « toc » de bois feutré, mauvaise couleur.
"""
import argparse
import wave
from pathlib import Path

import numpy as np
from scipy.signal import butter, fftconvolve, sosfilt

SR = 44100
RNG = np.random.default_rng(7)


# --- Outils -------------------------------------------------------------------

def write(path: Path, x: np.ndarray, peak: float = 0.5) -> None:
    x = x / (np.max(np.abs(x)) + 1e-9) * peak
    pcm = (np.clip(x, -1, 1) * 32767).astype(np.int16)
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(pcm.tobytes())


def fade(x: np.ndarray, ms_in: float = 4, ms_out: float = 30) -> np.ndarray:
    n_in, n_out = int(SR * ms_in / 1000), int(SR * ms_out / 1000)
    x = x.copy()
    x[:n_in] *= np.linspace(0, 1, n_in)
    x[-n_out:] *= np.linspace(1, 0, n_out)
    return x


def lowpass(x, f, order=2):
    return sosfilt(butter(order, f, btype="low", fs=SR, output="sos"), x)


def highpass(x, f, order=2):
    return sosfilt(butter(order, f, btype="high", fs=SR, output="sos"), x)


def bandpass(x, lo, hi, order=2):
    return sosfilt(butter(order, [lo, hi], btype="bandpass", fs=SR, output="sos"), x)


def room(x: np.ndarray, size: float = 0.5, mix: float = 0.22) -> np.ndarray:
    """Petite réverbération de pièce : bruit à décroissance exponentielle, assourdi."""
    n = int(SR * size)
    t = np.arange(n) / SR
    ir = RNG.standard_normal(n) * np.exp(-t / (size / 5))
    ir = lowpass(ir, 3500)
    ir /= np.sqrt(np.sum(ir**2)) + 1e-9
    dry = np.concatenate([x, np.zeros(n)])
    wet = np.zeros_like(dry)
    conv = fftconvolve(x, ir)[: len(dry)]
    wet[: len(conv)] = conv
    return fade((1 - mix) * dry + mix * wet * np.max(np.abs(x)) / (np.max(np.abs(wet)) + 1e-9), 1, 120)


def strokes_env(n: int, rng, count: int, dur: float) -> np.ndarray:
    """Enveloppe de 1 à 3 passages de pinceau : bosses douces (cosinus), sans attaque sèche."""
    t = np.arange(n) / SR
    env = np.zeros(n)
    centers = np.sort(rng.uniform(0.12, dur - 0.12, count))
    for c in centers:
        w = rng.uniform(0.09, 0.15)
        bump = np.clip(1 - np.abs(t - c) / w, 0, 1)
        env += rng.uniform(0.7, 1.0) * (0.5 - 0.5 * np.cos(np.pi * bump)) ** 1.2
    return env / (env.max() + 1e-9)


# --- Pinceaux -------------------------------------------------------------------
# Un vrai pinceau sur papier n'est pas un « souffle » : c'est une pluie de micro-accrochages
# des poils dans les fibres du papier (des grains de friction), dont la densité et la
# brillance suivent la vitesse du geste. On synthétise donc des grains, pas du bruit filtré.

def swipe_speed(n: int, rng, dur: float) -> np.ndarray:
    """Vitesse d'un coup de pinceau : départ rapide, glisse, ralentit en fin de geste."""
    t = np.arange(n) / SR
    start = rng.uniform(0.02, 0.05)
    end = dur - rng.uniform(0.04, 0.08)
    u = np.clip((t - start) / (end - start), 0, 1)
    peak = rng.uniform(0.3, 0.45)  # moment le plus rapide
    v = np.where(u < peak, np.sin(0.5 * np.pi * u / peak), np.cos(0.5 * np.pi * (u - peak) / (1 - peak)))
    v = np.clip(v, 0, 1) ** 1.3
    v[(t < start) | (t > end)] = 0
    # petites irrégularités de la main
    wobble = 1 + 0.12 * lowpass(rng.standard_normal(n), 12) * 25
    return np.clip(v * wobble, 0, 1.2)


def friction(n: int, rng, speed: np.ndarray, rate: float, grain_ms: float, lo: float, hi: float) -> np.ndarray:
    """Grains de friction : impulsions aléatoires (Poisson) dont la densité suit la vitesse."""
    p = np.clip(speed * rate / SR, 0, 1)
    hits = rng.random(n) < p
    amps = np.where(hits, rng.lognormal(0, 0.6, n), 0)  # quelques grains plus marqués
    g = int(SR * grain_ms / 1000)
    kernel = rng.standard_normal(g) * np.exp(-np.arange(g) / (g / 4))  # grain bref, sans clic
    x = fftconvolve(amps, kernel)[:n]
    return bandpass(x, lo, hi, 2)


def brush(kind: str, seed: int, dur: float = 0.42) -> np.ndarray:
    rng = np.random.default_rng(seed)
    n = int(SR * dur)
    speed = swipe_speed(n, rng, dur)

    if kind == "soft":
        # pinceau souple : grains fins et serrés, bande médium, un voile de souffle léger
        grains = friction(n, rng, speed, rate=5200, grain_ms=0.8, lo=700, hi=3000)
        bed = bandpass(rng.standard_normal(n), 400, 2000, 2) * speed * 0.35
        x = grains + bed
        x = lowpass(x, 3800, 2)
    elif kind == "pastel":
        # crayon gras / pastel : grains plus espacés et plus marqués, plus de « papier »
        grains = friction(n, rng, speed, rate=2400, grain_ms=0.9, lo=700, hi=3600)
        bed = bandpass(rng.standard_normal(n), 400, 2000, 2) * speed * 0.25
        x = lowpass(grains + bed, 4500, 2)
    else:  # aquarelle
        # pinceau mouillé : grains très doux et denses, plus grave, presque liquide
        grains = friction(n, rng, speed, rate=7000, grain_ms=1.4, lo=450, hi=2400)
        bed = bandpass(rng.standard_normal(n), 300, 1400, 2) * speed * 0.5
        x = lowpass(grains + bed, 3200, 2)

    # plus le geste est rapide, plus il est brillant : on mélange une version assourdie
    dull = lowpass(x, 1400, 2)
    s = speed / (speed.max() + 1e-9)
    x = dull * (1 - s) + x * s
    return room(fade(x, 8, 60), size=0.3, mix=0.12)


# --- Feutres --------------------------------------------------------------------
# Un feutre qui colorie, c'est un griffonnage : des allers-retours rapides (~8-10 par
# seconde). À chaque trait, la pointe de feutre frotte le papier (grains de friction fins
# et serrés, plus aigus qu'un pinceau) et « couine » un peu (stick-slip : une petite
# note instable qui monte avec la vitesse). À chaque demi-tour, la pointe s'arrête :
# un silence bref et un minuscule « tic ».

def zigzag_speed(n: int, rng, dur: float, pass_s: float) -> tuple[np.ndarray, list[int]]:
    """Vitesse de la pointe : une bosse par trait, nulle aux demi-tours. Renvoie aussi les demi-tours."""
    speed = np.zeros(n)
    turns = []
    t0 = rng.uniform(0.01, 0.03)
    while True:
        L = pass_s * rng.uniform(0.8, 1.2)
        if t0 + L > dur - 0.03:
            break
        a, b = int(SR * t0), int(SR * (t0 + L))
        u = np.linspace(0, 1, b - a)
        speed[a:b] = np.sin(np.pi * u) ** 0.8 * rng.uniform(0.75, 1.0)
        turns.append(b)
        t0 += L + rng.uniform(0.006, 0.016)  # la pointe s'arrête un instant
    wobble = 1 + 0.08 * lowpass(rng.standard_normal(n), 30) * 20
    return np.clip(speed * wobble, 0, 1.2), turns


def squeak(n: int, rng, speed: np.ndarray, f0: float) -> np.ndarray:
    """Couinement de la pointe : une note instable dont la hauteur suit la vitesse."""
    f = f0 * (0.8 + 0.35 * speed) * (1 + 0.03 * lowpass(rng.standard_normal(n), 40) * 15)
    ph = 2 * np.pi * np.cumsum(f) / SR
    tone = np.sin(ph) + 0.3 * np.sin(2 * ph + 0.7) + 0.1 * np.sin(3 * ph + 1.3)
    gate = np.clip((speed - 0.45) / 0.4, 0, 1) ** 1.5  # seulement quand la pointe va vite
    flutter = np.clip(1 + 0.6 * lowpass(rng.standard_normal(n), 25) * 15, 0, 2)  # accroche / décroche
    return tone * gate * flutter


def felt(kind: str, seed: int, dur: float = 0.5) -> np.ndarray:
    rng = np.random.default_rng(seed)
    n = int(SR * dur)
    if kind == "feutre":
        # feutre fin : traits rapides, frottement clair, petit couinement discret
        speed, turns = zigzag_speed(n, rng, dur, 0.095)
        grains = friction(n, rng, speed, rate=9000, grain_ms=0.45, lo=1300, hi=5000)
        body = bandpass(rng.standard_normal(n), 500, 1800, 2) * speed * 0.25
        x = grains + body + 0.05 * squeak(n, rng, speed, rng.uniform(2100, 2500))
        top = 5500
    elif kind == "marqueur":
        # gros marqueur à pointe biseautée : traits plus lents et plus larges, ça couine plus, plus grave
        speed, turns = zigzag_speed(n, rng, dur, 0.13)
        grains = friction(n, rng, speed, rate=7000, grain_ms=0.6, lo=900, hi=4500)
        body = bandpass(rng.standard_normal(n), 350, 1400, 2) * speed * 0.35
        x = grains + body + 0.09 * squeak(n, rng, speed, rng.uniform(1300, 1600))
        top = 5000
    elif kind == "asmr":
        # une feuille qui effleure une feuille : pas de grains secs (ça, c'est du papier de
        # verre), mais un « chhh » lisse et continu qui gonfle et retombe avec chaque geste
        # lent. Le timbre s'ouvre un peu quand le geste accélère. Les fibres du papier ne sont
        # qu'un frémissement grave, presque inaudible.
        speed, turns = zigzag_speed(n, rng, dur, 0.21)
        speed = lowpass(speed, 12)  # gestes arrondis, sans à-coups
        speed = np.clip(speed / (speed.max() + 1e-9), 0, 1) ** 1.2
        white = rng.standard_normal(n)
        pink = lowpass(white, 900, 1) + 0.5 * lowpass(white, 2500, 1)  # bruit doux, sans sifflement
        smooth = bandpass(pink, 180, 2200, 2)
        bright = bandpass(pink, 600, 2600, 2)
        x = smooth * (1 - 0.5 * speed) + bright * 0.5 * speed
        x *= speed
        fibres = lowpass(friction(n, rng, speed, rate=1500, grain_ms=2.5, lo=250, hi=1200), 1200, 2)
        x += fibres * 0.15 * (np.std(x) / (np.std(fibres) + 1e-9))
        x = lowpass(x, 2400, 4)
        return room(fade(x, 40, 100), size=0.4, mix=0.16)
    else:  # doux
        # feutre usé, presque sec : frottement velouté, sans couinement
        speed, turns = zigzag_speed(n, rng, dur, 0.11)
        grains = friction(n, rng, speed, rate=8000, grain_ms=0.7, lo=1000, hi=4000)
        body = bandpass(rng.standard_normal(n), 400, 1500, 2) * speed * 0.3
        x = grains + body
        top = 4500
    # demi-tours : un « tic » minuscule de la pointe qui repart
    tick_n = int(SR * 0.004)
    tick = lowpass(rng.standard_normal(tick_n), 2500) * np.exp(-np.arange(tick_n) / (tick_n / 4))
    rms = np.sqrt(np.mean(x**2)) + 1e-9
    for b in turns[:-1]:
        if b + tick_n < n:
            x[b:b + tick_n] += tick * rms * 1.2
    x = lowpass(x, top, 2)
    # plus brillant quand la pointe va vite, plus mat aux demi-tours
    dull = lowpass(x, 1800, 2)
    s = speed / (speed.max() + 1e-9)
    x = dull * (1 - s) + x * s
    return room(fade(x, 5, 50), size=0.25, mix=0.1)


def brush_legacy(kind: str, seed: int, dur: float = 0.45) -> np.ndarray:
    """Première version (bruit filtré), gardée pour comparaison."""
    rng = np.random.default_rng(seed)
    n = int(SR * dur)
    t = np.arange(n) / SR
    white = rng.standard_normal(n)
    env = strokes_env(n, rng, rng.integers(1, 3) if kind != "pastel" else rng.integers(2, 4), dur)

    if kind == "soft":
        # bruit « brun » (grave) + un peu de rose : un souffle feutré, sans sifflement
        brown = np.cumsum(white)
        brown = highpass(brown - np.mean(brown), 140)
        body = lowpass(brown / (np.std(brown) + 1e-9) + 0.35 * lowpass(white, 1800), rng.uniform(1300, 1700), 3)
        # les poils du pinceau : légère modulation lente
        bristle = 1 + 0.18 * np.sin(2 * np.pi * rng.uniform(14, 22) * t + rng.uniform(0, 6))
        x = body * env * bristle
    elif kind == "pastel":
        # grain du papier un peu plus présent, mais coupé haut : pas de « scratch »
        body = bandpass(white, rng.uniform(450, 650), rng.uniform(2300, 2800), 2)
        grain = 1 + 0.5 * lowpass(rng.standard_normal(n), 45) * 6
        x = body * env * np.clip(grain, 0.4, 1.6)
        x = lowpass(x, 3000)
    else:  # aquarelle
        # balayage : le filtre s'ouvre pendant le geste (le pinceau mouillé qui glisse)
        chunks = 24
        out = np.zeros(n)
        size = n // chunks
        sweep_from, sweep_to = rng.uniform(350, 500), rng.uniform(1300, 1700)
        for k in range(chunks):
            a, b = k * size, n if k == chunks - 1 else (k + 1) * size
            f = sweep_from + (sweep_to - sweep_from) * (k / (chunks - 1)) ** 0.8
            seg = bandpass(white[max(0, a - 2000):b], f * 0.6, f * 1.6, 2)[-(b - a):]
            out[a:b] = seg
        x = lowpass(out, 2200) * env
    return room(fade(x, 25, 90), size=0.35, mix=0.15)


# --- Carillons ------------------------------------------------------------------

def note(f: float, dur: float, partials, attack_ms: float = 6) -> np.ndarray:
    """Une note : somme de partiels (rapport, amplitude, décroissance en s)."""
    n = int(SR * dur)
    t = np.arange(n) / SR
    x = np.zeros(n)
    for ratio, amp, decay in partials:
        x += amp * np.sin(2 * np.pi * f * ratio * t + RNG.uniform(0, 6)) * np.exp(-t / decay)
    a = int(SR * attack_ms / 1000)
    x[:a] *= np.linspace(0, 1, a) ** 2
    return x


KALIMBA = [(1, 1.0, 0.55), (2.0, 0.12, 0.12), (5.4, 0.18, 0.05)]  # lame de métal sur bois : partiel 5,4 bref
MARIMBA = [(1, 1.0, 0.45), (3.9, 0.22, 0.06), (10.0, 0.05, 0.02)]  # lame de bois, très ronde
BELL = [(1, 1.0, 1.1), (2.76, 0.18, 0.4), (5.4, 0.05, 0.15)]  # petite cloche de verre


def sequence(freqs, spacing: float, partials, dur: float, attack_ms: float = 6, gains=None) -> np.ndarray:
    total = int(SR * (dur + spacing * (len(freqs) - 1)))
    out = np.zeros(total)
    for i, f in enumerate(freqs):
        x = note(f, dur, partials, attack_ms) * (gains[i] if gains else 1)
        a = int(SR * spacing * i)
        out[a:a + len(x)] += x
    return out


# --- Sons ASMR « satisfaisants » ------------------------------------------------
# Des sons tactiles, très proches, sans note de musique : ce qui satisfait, c'est un
# geste qui se referme (un bouchon qui claque, une bulle qui éclate), net mais doux.

def plop(f0: float = 420, f1: float = 980, dur: float = 0.09, seed: int = 3) -> np.ndarray:
    """Bulle qui éclate : sinus dont la hauteur grimpe vite, très bref, tout rond."""
    rng = np.random.default_rng(seed)
    n = int(SR * dur)
    t = np.arange(n) / SR
    f = f0 + (f1 - f0) * (1 - np.exp(-t / 0.012))
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / 0.025)
    a = int(SR * 0.002)
    x[:a] *= np.linspace(0, 1, a)
    # la peau de la bulle qui cède : un souffle minuscule, assourdi
    x += 0.12 * lowpass(rng.standard_normal(n), 2500) * np.exp(-t / 0.004)
    return x


def snap(seed: int = 5) -> np.ndarray:
    """Bouchon de feutre qui se referme : deux micro-clics de plastique + un petit corps grave."""
    rng = np.random.default_rng(seed)
    n = int(SR * 0.08)
    t = np.arange(n) / SR
    x = np.zeros(n)
    for start, amp in ((0.0, 0.6), (0.009, 1.0)):  # le bouchon accroche, puis se clipse
        a = int(SR * start)
        m = n - a
        tt = np.arange(m) / SR
        click = bandpass(rng.standard_normal(m), 1800, 5000, 2) * np.exp(-tt / 0.0018)
        x[a:] += amp * click
    a = int(SR * 0.009)
    tt = np.arange(n - a) / SR
    x[a:] += 0.5 * np.sin(2 * np.pi * 140 * tt) * np.exp(-tt / 0.02)  # le corps du feutre
    return lowpass(x, 5500, 2)


def place(total: float, parts) -> np.ndarray:
    out = np.zeros(int(SR * total))
    for at, x, g in parts:
        a = int(SR * at)
        out[a:a + len(x)] += g * x[: len(out) - a]
    return out


def asmr_done(kind: str) -> np.ndarray:
    if kind == "bouchon":
        # « clic » du bouchon qu'on remet sur le feutre : la couleur est rangée
        x = place(0.15, [(0.0, snap(), 1.0)])
        return room(fade(x, 1, 30), size=0.25, mix=0.1)
    if kind == "bulles":
        # deux bulles qui éclatent, la seconde plus aiguë : « plop-plip »
        x = place(0.3, [(0.0, plop(380, 900, seed=3), 0.9), (0.085, plop(520, 1250, seed=4), 1.0)])
        return room(fade(x, 1, 60), size=0.3, mix=0.12)
    # pop (par défaut) : bouchon qui se clipse puis une bulle ronde, et un souffle de cloche très doux
    bell = lowpass(note(1318.5, 0.9, BELL, attack_ms=12), 4500) * 0.12
    x = place(1.0, [(0.0, snap(), 0.7), (0.06, plop(400, 950, seed=3), 1.0), (0.07, bell, 1.0)])
    return room(fade(x, 1, 250), size=0.5, mix=0.18)


def chime(kind: str) -> np.ndarray:
    if kind in ("pop", "bouchon", "bulles"):
        return asmr_done(kind)
    if kind == "kalimba":
        # sol4 → ré5 : une quinte qui « se pose », comme un petit « voilà »
        x = sequence([392.0, 587.33], 0.11, KALIMBA, 0.9, attack_ms=4, gains=[0.85, 1.0])
        x = lowpass(x, 4000)
        return room(fade(x, 1, 200), size=0.7, mix=0.25)
    if kind == "carillon":
        # trois notes pentatoniques hautes mais très douces, légèrement désaccordées
        x = sequence([1046.5 * 1.002, 1318.5, 1568.0 * 0.998], 0.09, BELL, 1.4, attack_ms=10, gains=[0.7, 0.8, 1.0])
        x = lowpass(x, 5000)
        return room(fade(x, 1, 300), size=0.9, mix=0.3)
    # marimba : mi4 → sol4, grave et chaud
    x = sequence([329.63, 392.0], 0.12, MARIMBA, 0.8, attack_ms=5, gains=[0.9, 1.0])
    return room(fade(lowpass(x, 3200), 1, 200), size=0.6, mix=0.22)


def artwork_done() -> np.ndarray:
    # arpège de kalimba do – mi – sol – do, qui s'éteint lentement
    x = sequence([523.25, 659.25, 783.99, 1046.5], 0.12, KALIMBA, 1.3, attack_ms=4, gains=[0.75, 0.8, 0.9, 1.0])
    return room(fade(lowpass(x, 4500), 1, 300), size=1.0, mix=0.3)


def wrong() -> np.ndarray:
    # « toc » de bois feutré : grave, très court, sans claquement
    n = int(SR * 0.16)
    t = np.arange(n) / SR
    f = 180 * np.exp(-t * 4)
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / 0.04)
    x += 0.15 * lowpass(RNG.standard_normal(n), 900) * np.exp(-t / 0.01)
    return room(fade(x, 2, 30), size=0.25, mix=0.12)


FELTS = ["asmr", "feutre", "marqueur", "doux"]
BRUSHES = ["soft", "pastel", "aquarelle"]
CHIMES = ["pop", "bouchon", "bulles", "carillon", "kalimba", "marimba"]


def stroke(kind: str, seed: int) -> np.ndarray:
    return felt(kind, seed) if kind in FELTS else brush(kind, seed)


def make(out: Path, brush_kind: str, chime_kind: str) -> None:
    out.mkdir(parents=True, exist_ok=True)
    for i in range(1, 5):
        write(out / f"felt_{i}.wav", stroke(brush_kind, seed=40 + i), peak=0.42)
    write(out / "color_done.wav", chime(chime_kind), peak=0.36)
    write(out / "artwork_done.wav", artwork_done(), peak=0.4)
    write(out / "wrong.wav", wrong(), peak=0.32)


def preview(out: Path) -> None:
    """Toutes les variantes + une page HTML pour les écouter et choisir."""
    out.mkdir(parents=True, exist_ok=True)
    rows = []
    for k in FELTS:
        for i in range(1, 4):
            write(out / f"brush_{k}_{i}.wav", stroke(k, seed=40 + i), peak=0.42)
        # en situation : une grande case = plusieurs coups de pinceau enchaînés (toutes les 0,45 s)
        burst = np.zeros(int(SR * 1.8))
        for j in range(3):
            b = stroke(k, seed=60 + j)
            a = int(SR * 0.45 * j)
            burst[a:a + len(b)] += b[: len(burst) - a]
        write(out / f"brush_{k}_grande_case.wav", burst, peak=0.42)
        rows.append(("Feutre", k, [f"brush_{k}_{i}.wav" for i in range(1, 4)] + [f"brush_{k}_grande_case.wav"]))
    for k in CHIMES:
        write(out / f"chime_{k}.wav", chime(k), peak=0.36)
        rows.append(("Couleur terminée", k, [f"chime_{k}.wav"]))
    html = ["<!doctype html><meta charset=utf-8><title>Sons PinchColor</title>",
            "<style>body{font-family:system-ui;background:#FFF7EC;color:#1E1B18;max-width:640px;margin:32px auto;padding:0 16px}"
            "section{border:2.5px solid #1E1B18;border-radius:16px;padding:12px 16px;margin:12px 0;background:#fff;box-shadow:4px 4px 0 #1E1B18}"
            "h2{margin:0 0 8px;font-size:18px}audio{width:100%;margin:4px 0}</style>",
            "<h1>Sons PinchColor : à écouter</h1>"]
    for group, kind, files in rows:
        html.append(f"<section><h2>{group} · {kind}</h2>")
        html += [f"<audio controls src='{f}'></audio>" for f in files]
        html.append("</section>")
    (out / "index.html").write_text("\n".join(html), encoding="utf-8")
    print("page d'écoute :", out / "index.html")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("out", nargs="?", default="app/assets/sounds")
    ap.add_argument("--brush", choices=FELTS + BRUSHES, default="asmr")
    ap.add_argument("--chime", choices=CHIMES, default="bulles")
    ap.add_argument("--preview", action="store_true")
    a = ap.parse_args()
    if a.preview:
        preview(Path(a.out))
    else:
        make(Path(a.out), a.brush, a.chime)
        print(f"sons écrits dans {a.out} (trait {a.brush}, couleur terminée {a.chime})")
