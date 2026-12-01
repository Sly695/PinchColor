// Format produit par le pipeline et les générateurs (scripts/make_bold.py) : regions.json.

export type Region = {
  id: number;
  /** Numéro de couleur, clé de `palette`. */
  color: number;
  /** Le numéro : position et taille conseillée du chiffre en px image (0 = pas de numéro). */
  label: { x: number; y: number; size: number };
  /** Contour SVG ("M.. L.. Z"), trous inclus (règle evenodd). */
  path: string;
};

/** Niveau calculé (nombre de cases + taille médiane des cases, pondérée par l'aire). */
export type Level = 'facile' | 'moyen' | 'difficile';

/** Les deux versions d'une œuvre : Bold & Easy (gros trait, grandes cases) ou détaillée. */
export type Version = 'easy' | 'detail';

export type RegionsFile = {
  width: number;
  height: number;
  lineart?: string;
  palette: Record<string, string>;
  difficulty?: { level: Level; cells: number; median_radius: number };
  regions: Region[];
};

export type Artist = {
  name: string;
  bio: string;
  link?: string;
  linkLabel?: string;
};

export type Theme = 'cosy' | 'animaux' | 'nature' | 'vitraux';

export type Artwork = {
  id: string;
  title: string;
  artist: Artist;
  themes: Theme[];
  /** Version Bold & Easy. */
  data: RegionsFile;
  lineart?: number;
  /** Version détaillée (accès à vie). */
  detail?: RegionsFile;
  detailLineart?: number;
  /** Toujours gratuite (en Bold & Easy), même sans accès à vie. */
  free?: boolean;
  /** L'œuvre originale, pour la comparaison du récap (œuvres d'après un tableau). */
  original?: number;
  credit?: string;
};
