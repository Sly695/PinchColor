import { FillType, Skia, type SkPath } from '@shopify/react-native-skia';
import { useMemo } from 'react';
import type { Region, RegionsFile } from '../data/types';

/** Convertit les contours SVG en SkPath (une fois par coloriage), règle evenodd pour les trous. */
export function useRegionPaths(data: RegionsFile): SkPath[] {
  return useMemo(
    () =>
      data.regions.map((r) => {
        const p = Skia.Path.MakeFromSVGString(r.path);
        if (!p) return Skia.Path.Make();
        return Skia.PathBuilder.MakeFromPath(p).setFillType(FillType.EvenOdd).detach();
      }),
    [data],
  );
}

/**
 * Case touchée au point (x, y) en coordonnées image.
 * Parcours à l'envers : la dernière case dessinée est au-dessus.
 */
export function hitTest(regions: Region[], paths: SkPath[], x: number, y: number): Region | undefined {
  for (let i = regions.length - 1; i >= 0; i--) {
    if (paths[i].contains(x, y)) return regions[i];
  }
  return undefined;
}
