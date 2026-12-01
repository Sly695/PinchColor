import { useFocusEffect } from 'expo-router';
import { useCallback, useState } from 'react';
import { CATALOG } from '../data/catalog';
import type { Version } from '../data/types';
import { loadColoring, loadStats, type Coloring } from './progress';

/** L'état d'un coloriage : les couleurs posées, et s'il a été déclaré terminé. */
export type Progress = { coloring: Coloring; count: number; done: boolean; completedAt?: number };
/** Par œuvre puis par version. */
export type ProgressMap = Record<string, Partial<Record<Version, Progress>>>;

async function load(id: string, v: Version): Promise<Progress> {
  const [coloring, stats] = await Promise.all([loadColoring(id, v), loadStats(id, v)]);
  return { coloring, count: Object.keys(coloring).length, done: !!stats.completedAt, completedAt: stats.completedAt };
}

/** Charge la progression de tout le catalogue, et la recharge à chaque retour sur l'écran. */
export function useAllProgress(): ProgressMap {
  const [progress, setProgress] = useState<ProgressMap>({});
  useFocusEffect(
    useCallback(() => {
      let alive = true;
      Promise.all(
        CATALOG.map(async (a) => [a.id, { easy: await load(a.id, 'easy'), detail: await load(a.id, 'detail') }] as const),
      ).then((entries) => alive && setProgress(Object.fromEntries(entries)));
      return () => {
        alive = false;
      };
    }, []),
  );
  return progress;
}

/** Coloriage, ou récap s'il est terminé. */
export function routeFor(id: string, version: Version, finished: boolean) {
  const q = version === 'detail' ? '?v=detail' : '';
  return finished ? `/done/${id}${q}` : `/color/${id}${q}`;
}
