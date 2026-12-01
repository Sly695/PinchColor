import AsyncStorage from '@react-native-async-storage/async-storage';
import { createAudioPlayer, setAudioModeAsync, type AudioPlayer } from 'expo-audio';
import * as Haptics from 'expo-haptics';

// « Sensation feuille et feutre » : sons et vibrations du coloriage.
// Sons : scripts/make_sounds.py (synthétisés) et scripts/make_marker_loop.py (feutre réel).

export type FeelSettings = { sound: boolean; haptics: boolean };
const KEY = 'pinch:feel';
let settings: FeelSettings = { sound: true, haptics: true };

export async function loadFeel(): Promise<FeelSettings> {
  try {
    const raw = await AsyncStorage.getItem(KEY);
    if (raw) settings = { ...settings, ...(JSON.parse(raw) as Partial<FeelSettings>) };
  } catch {
    // réglages par défaut
  }
  return settings;
}

export async function saveFeel(next: FeelSettings): Promise<void> {
  settings = next;
  try {
    await AsyncStorage.setItem(KEY, JSON.stringify(next));
  } catch {
    // pas bloquant
  }
}

// --- Sons -------------------------------------------------------------------
// Principe : UN seul feutre qui colorie, jamais un son par case. Une boucle tirée d'un
// vrai enregistrement (marker_loop.wav, scripts/make_marker_loop.py) tourne tant qu'au
// moins une case est en train d'être hachurée : son volume monte en 60 ms au premier
// tap, continue sans repartir aux taps suivants (à peine plus présent), puis retombe en
// ~220 ms quand la dernière hachure se termine. Pendant que l'encre « sèche » : silence.
// Les sons de récompense font baisser le feutre (ducking) pour se faire entendre sans
// monter le volume.

const LOOP = require('../../assets/sounds/marker_loop.wav');
const LOOP_SECONDS = 2.7; // si la durée réelle n'est pas encore connue
const INK_VOLUME = 0.55;
const ATTACK_MS = 60;
const RELEASE_MS = 220;
const TICK_MS = 25;
/** Part de l'animation consacrée aux hachures (le reste : l'encre sèche, en silence). */
export const HATCH_PART = 0.78;

let loop: AudioPlayer | null = null;
// deux lecteurs par son, utilisés à tour de rôle : un son qui se rejoue ne coupe pas le précédent
let colorDone: AudioPlayer[] = [];
let artworkDone: AudioPlayer[] = [];
let wrongSound: AudioPlayer[] = [];

/** À appeler à l'ouverture de l'écran de coloriage. */
export function initFeel() {
  loadFeel();
  if (loop) return;
  setAudioModeAsync({ playsInSilentMode: false, interruptionMode: 'mixWithOthers' }).catch(() => {});
  loop = createAudioPlayer(LOOP);
  loop.loop = true;
  loop.volume = 0;
  const pair = (src: number) => [createAudioPlayer(src), createAudioPlayer(src)];
  colorDone = pair(require('../../assets/sounds/color_done.wav'));
  artworkDone = pair(require('../../assets/sounds/artwork_done.wav'));
  wrongSound = pair(require('../../assets/sounds/wrong.wav'));
}

const rand = (a: number, b: number) => a + Math.random() * (b - a);

// --- Le feutre en continu ------------------------------------------------------

let inkEnds: number[] = []; // fin des hachures en cours (horodatage ms)
let level = 0; // volume actuel de la boucle
let playing = false;
let mixer: ReturnType<typeof setInterval> | null = null;
let duckUntil = 0;
let duckTo = 1;
let lastOffset = -1;

function startLoop() {
  const p = loop;
  if (!p || playing) return;
  playing = true;
  // jamais deux fois le même passage de suite : l'oreille ne repère pas la boucle
  const total = p.duration > 0 ? p.duration : LOOP_SECONDS;
  let from = Math.random() * total;
  if (lastOffset >= 0 && Math.abs(from - lastOffset) < total * 0.25) from = (from + total / 2) % total;
  lastOffset = from;
  p.seekTo(from)
    .then(() => {
      if (playing) p.play();
    })
    .catch(() => {});
}

function stopLoop() {
  if (!loop || !playing) return;
  playing = false;
  try {
    loop.pause();
  } catch {
    // rien
  }
}

/** Fait suivre au volume de la boucle l'activité du feutre (montée, palier, retombée, ducking). */
function mix() {
  const now = Date.now();
  inkEnds = inkEnds.filter((e) => e > now);
  const active = inkEnds.length;
  const duck = now < duckUntil ? duckTo : 1;
  const target = active && settings.sound ? INK_VOLUME * (active > 1 ? 1.1 : 1) * duck : 0;
  if (level < target) level = Math.min(target, level + (INK_VOLUME * TICK_MS) / ATTACK_MS);
  else level = Math.max(target, level - (INK_VOLUME * TICK_MS) / RELEASE_MS);
  try {
    if (loop) loop.volume = level;
  } catch {
    // rien
  }
  if (level <= 0 && !active) {
    stopLoop();
    if (mixer) clearInterval(mixer);
    mixer = null;
  }
}

function ensureMixer() {
  if (!mixer) mixer = setInterval(mix, TICK_MS);
}

/** Baisse le feutre pendant `ms` (0..1 : part du volume gardée). */
function duckInk(to: number, ms: number) {
  duckTo = to;
  duckUntil = Date.now() + ms;
}

// --- Sons ponctuels ------------------------------------------------------------

let turn = 0;

/**
 * Rejoue un son depuis le début. `seekTo` est asynchrone : il faut l'attendre avant `play`,
 * sinon un lecteur arrivé au bout du son repart de la fin et s'arrête aussitôt (le son ne
 * sortait qu'une fois sur deux).
 */
function play(players: AudioPlayer[], volume = 1, rate = 1) {
  if (!players.length || !settings.sound) return;
  const p = players[turn++ % players.length];
  (async () => {
    try {
      p.pause();
      p.volume = volume;
      p.shouldCorrectPitch = false;
      p.setPlaybackRate(rate);
      await p.seekTo(0);
      p.play();
    } catch {
      // un son raté n'empêche jamais de colorier
    }
  })();
}

// --- Vibrations : une limite commune ---------------------------------------------

let lastHaptic = 0;

/** Petite vibration, jamais plus d'une toutes les `gap` ms, quel que soit le nombre de cases. */
function tick(gap = 80) {
  const now = Date.now();
  if (!settings.haptics || now - lastHaptic < gap) return;
  lastHaptic = now;
  Haptics.selectionAsync();
}

// --- Retours ----------------------------------------------------------------

/**
 * Une case se remplit pendant `durationMs` en `strokes` traits de feutre. `sizePt` : taille
 * de la case à l'écran (racine de l'aire, pt) : une grande case sonne un peu plus lent et grave.
 */
export function feelFill(durationMs: number, strokes = 4, sizePt = 120) {
  const hatchMs = durationMs * HATCH_PART;
  const wasIdle = inkEnds.filter((e) => e > Date.now()).length === 0;
  inkEnds.push(Date.now() + hatchMs);
  if (settings.sound && loop) {
    try {
      loop.shouldCorrectPitch = false;
      const k = Math.min(1, Math.max(0, (sizePt - 60) / 340)); // 60 pt → 0, 400 pt → 1
      loop.setPlaybackRate((1.06 - 0.13 * k) * rand(0.97, 1.03));
    } catch {
      // rien
    }
    startLoop();
    ensureMixer();
  }

  if (!settings.haptics) return;
  if (wasIdle) {
    Haptics.impactAsync(Haptics.ImpactFeedbackStyle.Light);
    lastHaptic = Date.now();
  }
  // une petite vibration à chaque demi-tour de la pointe ; plus espacées si plusieurs cases
  const ticks = Math.max(1, Math.min(strokes - 1, 7));
  for (let i = 1; i <= ticks; i++) {
    setTimeout(() => tick(inkEnds.length > 1 ? 140 : 80), (hatchMs * i) / (ticks + 1));
  }
}

/** Toutes les cases d'une couleur sont remplies (appelé quand l'encre de la dernière a séché). */
export function feelColorDone() {
  duckInk(0.5, 600);
  ensureMixer();
  play(colorDone, 0.8, rand(0.98, 1.02));
  if (settings.haptics) Haptics.notificationAsync(Haptics.NotificationFeedbackType.Success);
}

/** L'œuvre est terminée. */
export function feelArtworkDone() {
  duckInk(0, 2500);
  ensureMixer();
  play(artworkDone, 0.9);
  if (settings.haptics) Haptics.notificationAsync(Haptics.NotificationFeedbackType.Success);
}

let lastWrong = 0;

/** Case d'un autre numéro (un « toc » toutes les 150 ms au plus). */
export function feelWrong() {
  const now = Date.now();
  if (now - lastWrong < 150) return;
  lastWrong = now;
  play(wrongSound, 0.7, rand(0.96, 1.04));
  if (settings.haptics) Haptics.impactAsync(Haptics.ImpactFeedbackStyle.Rigid);
}

export function feelSelect() {
  if (settings.haptics) Haptics.selectionAsync();
}
