import type { RegionsFile } from '../data/types';
import type { Coloring } from './progress';

// Couleurs d'une œuvre coloriée, pondérées par la SURFACE des cases (pas leur nombre) :
// un grand ciel bleu compte plus qu'une pupille. Sert à la galerie (ruban de couleurs,
// mur teinté par la couleur dominante).

const areaCache = new WeakMap<RegionsFile, number[]>();

/** Aire d'un contour « M x,y L x,y … Z » (traceur du pipeline : segments droits uniquement). */
function pathArea(d: string): number {
  const rings: number[] = [];
  for (const sub of d.split('M').filter(Boolean)) {
    const pts = sub
      .replace(/Z/g, '')
      .split('L')
      .map((p) => p.split(',').map(Number));
    let a = 0;
    for (let i = 0; i < pts.length; i++) {
      const [x1, y1] = pts[i];
      const [x2, y2] = pts[(i + 1) % pts.length];
      a += x1 * y2 - x2 * y1;
    }
    rings.push(Math.abs(a / 2));
  }
  if (!rings.length) return 0;
  // le plus grand anneau est le contour extérieur, les autres sont des trous
  const outer = Math.max(...rings);
  return Math.max(0, outer * 2 - rings.reduce((s, r) => s + r, 0));
}

export function regionAreas(data: RegionsFile): number[] {
  let areas = areaCache.get(data);
  if (!areas) {
    areas = data.regions.map((r) => pathArea(r.path));
    areaCache.set(data, areas);
  }
  return areas;
}

export type ColorShare = { hex: string; share: number };

/** Les couleurs posées, de la plus présente à la moins présente (parts en 0..1). */
export function colorShares(data: RegionsFile, coloring: Coloring, minShare = 0.012): ColorShare[] {
  const areas = regionAreas(data);
  const byHex = new Map<string, number>();
  let total = 0;
  data.regions.forEach((r, i) => {
    const hex = coloring[r.id];
    if (!hex) return;
    byHex.set(hex, (byHex.get(hex) ?? 0) + areas[i]);
    total += areas[i];
  });
  if (!total) return [];
  return [...byHex.entries()]
    .map(([hex, a]) => ({ hex, share: a / total }))
    .filter((c) => c.share >= minShare)
    .sort((a, b) => b.share - a.share);
}

/** Mélange `hex` avec `base` (t = part de base, 0..1). */
export function mix(hex: string, base: string, t: number): string {
  const p = (h: string) => {
    const n = parseInt(h.slice(1), 16);
    return [(n >> 16) & 255, (n >> 8) & 255, n & 255];
  };
  const a = p(hex);
  const b = p(base);
  const c = a.map((v, i) => Math.round(v * (1 - t) + b[i] * t));
  return `#${((c[0] << 16) | (c[1] << 8) | c[2]).toString(16).padStart(6, '0')}`;
}

/**
 * Couleur du « mur » derrière une œuvre : sa couleur dominante assez colorée, fondue dans
 * le papier. On saute le blanc, le noir et les gris, qui feraient un mur terne.
 */
export function wallColor(shares: ColorShare[], paper: string): string {
  const colorful = shares.find(({ hex }) => {
    const n = parseInt(hex.slice(1), 16);
    const r = (n >> 16) & 255;
    const g = (n >> 8) & 255;
    const b = n & 255;
    const max = Math.max(r, g, b);
    const min = Math.min(r, g, b);
    return max - min > 28 && max > 60 && min < 235;
  });
  return colorful ? mix(colorful.hex, paper, 0.62) : paper;
}
