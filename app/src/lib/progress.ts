import AsyncStorage from '@react-native-async-storage/async-storage';
import type { Version } from '../data/types';

// Coloriage par numéros : pour chaque case remplie, sa couleur (hex, celle de son numéro).
// Sauvegarde locale, par œuvre ET par version. Préfixe « num » : les sauvegardes du
// coloriage libre (« pinch:free:… ») sont gardées à part pour quand il reviendra.
const key = (id: string, v: Version) => `pinch:num:${id}:${v}`;
const metaKey = (id: string, v: Version) => `pinch:num-meta:${id}:${v}`;

/** id de case → couleur posée (« #RRGGBB »). Une case absente est encore à colorier. */
export type Coloring = Record<number, string>;

export type ColoringStats = {
  startedAt?: number;
  /** Posé quand la dernière case est remplie. */
  completedAt?: number;
  /** Temps de coloriage actif (les pauses de plus d'une minute ne comptent pas). */
  elapsedMs: number;
  lastAt?: number;
};

export const emptyStats = (): ColoringStats => ({ elapsedMs: 0 });

export async function loadColoring(id: string, v: Version): Promise<Coloring> {
  try {
    const raw = await AsyncStorage.getItem(key(id, v));
    return raw ? (JSON.parse(raw) as Coloring) : {};
  } catch {
    return {};
  }
}

export async function saveColoring(id: string, v: Version, coloring: Coloring): Promise<void> {
  try {
    await AsyncStorage.setItem(key(id, v), JSON.stringify(coloring));
  } catch {
    // Pas bloquant.
  }
}

export async function loadStats(id: string, v: Version): Promise<ColoringStats> {
  try {
    const raw = await AsyncStorage.getItem(metaKey(id, v));
    return raw ? { ...emptyStats(), ...(JSON.parse(raw) as ColoringStats) } : emptyStats();
  } catch {
    return emptyStats();
  }
}

export async function saveStats(id: string, v: Version, stats: ColoringStats): Promise<void> {
  try {
    await AsyncStorage.setItem(metaKey(id, v), JSON.stringify(stats));
  } catch {
    // Pas bloquant.
  }
}

export async function resetProgress(id: string, v: Version): Promise<void> {
  await AsyncStorage.multiRemove([key(id, v), metaKey(id, v)]);
}
