"""Prépare la boucle de feutre de l'app à partir d'un enregistrement réel.

    python scripts/make_marker_loop.py app/assets/sounds/marker_sound.mp3 app/assets/sounds/marker_loop.wav

L'enregistrement contient plusieurs tracés de feutre séparés par des silences. On isole les
tracés, on les enchaîne avec de courts fondus (la pointe ne quitte presque pas la feuille),
et on fond la fin dans le début : la boucle tourne sans couture audible.
Dépendances : numpy, scipy, soundfile (libsndfile ≥ 1.1 pour lire le mp3).
"""
import sys

import numpy as np
import soundfile as sf
from scipy.signal import butter, sosfilt

SR_OUT = 44100
XFADE = 0.07  # fondu entre deux tracés (s)
THRESH = 0.25  # seuil de détection, relatif au niveau moyen d'un tracé


def strokes(x: np.ndarray, sr: int) -> list[np.ndarray]:
    w = int(sr * 0.02)
    env = np.sqrt(np.convolve(x**2, np.ones(w) / w, mode="same"))
    on = env > THRESH * np.median(env[env > env.max() * 0.1])
    out, i = [], 0
    while i < len(on):
        if on[i]:
            j = i
            while j < len(on) and (on[j] or np.any(on[j:j + int(sr * 0.08)])):
                j += 1
            if j - i > sr * 0.2:  # on ignore les petits bruits
                out.append(x[max(0, i - int(sr * 0.01)):j])
            i = j
        else:
            i += 1
    return out


def main(src: str, dst: str) -> None:
    x, sr = sf.read(src)
    if x.ndim > 1:
        x = x.mean(axis=1)
    x = sosfilt(butter(2, 90, btype="high", fs=sr, output="sos"), x)  # pas de grondement
    # rééchantillonnage linéaire vers 44,1 kHz (suffisant pour un frottement)
    t = np.arange(int(len(x) * SR_OUT / sr)) / SR_OUT
    x = np.interp(t, np.arange(len(x)) / sr, x)
    parts = strokes(x, SR_OUT)
    print(f"{len(parts)} tracés :", ", ".join(f"{len(p) / SR_OUT:.2f} s" for p in parts))
    # chaque tracé au même niveau : la boucle ne « pompe » pas
    parts = [p / (np.sqrt(np.mean(p**2)) + 1e-9) for p in parts]

    n = int(SR_OUT * XFADE)
    fade_in = np.sin(np.linspace(0, np.pi / 2, n)) ** 2  # fondu à puissance constante
    fade_out = fade_in[::-1]
    loop = parts[0].copy()
    for p in parts[1:] + [parts[0][:n]]:
        loop[-n:] = loop[-n:] * fade_out + p[:n] * fade_in
        loop = np.concatenate([loop, p[n:]])
    # la fin (qui contient le début du 1er tracé) remplace le début : couture invisible
    loop[:n] = loop[-n:]
    loop = loop[:-n]
    loop = loop / (np.abs(loop).max() + 1e-9) * 0.5
    sf.write(dst, loop, SR_OUT, subtype="PCM_16")
    print(f"boucle : {len(loop) / SR_OUT:.2f} s -> {dst}")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
