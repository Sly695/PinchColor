// Direction visuelle « Bold & Easy » : l'univers des cahiers de coloriage bold & easy.
// Gros contours d'encre noire, ombres décalées comme des autocollants, fonds pastel,
// typographie ronde et épaisse (Fredoka), petits doodles. Tout le texte reste lisible
// (contrastes ≥ 4,5:1) et toutes les zones tactiles font au moins 44 pt.

import type { Theme } from './data/types';

export const colors = {
  paper: '#FFF7EC', // fond crème, comme une couverture
  surface: '#FFFFFF',
  ink: '#1E1B18', // contours ET texte principal
  muted: '#5E5750', // texte secondaire (≥ 6:1 sur papier)
  line: '#EADFCF', // séparateurs discrets, pistes vides
  // Corail : boutons principaux (texte en encre dessus : 7:1).
  accent: '#FF8A65',
  // Corail foncé : texte d'accent sur papier ou blanc (≥ 4,5:1).
  accentText: '#B3432A',
  accentSoft: '#FFE1D6',
  outline: '#1E1B18', // contours des cases sans calque de trait
  number: '#8C8378', // numéros des cases
};

/** Les pastels des couvertures : fonds de cartes, de pastilles, de murs. Texte en encre dessus. */
export const pastel = {
  peach: '#FFD9C4',
  sky: '#C4E6F8',
  mint: '#CDEFD9',
  lavender: '#E0D5F7',
  butter: '#FFEFA6',
  pink: '#FFD3DE',
};

/** Un pastel par thème du catalogue. */
export const themeColor: Record<Theme, string> = {
  cosy: pastel.peach,
  animaux: pastel.butter,
  vitraux: pastel.lavender,
  nature: pastel.mint,
};

/** Fredoka (OFL), chargée dans app/_layout.tsx. Avec une police chargée, ne pas utiliser fontWeight. */
export const fonts = {
  display: 'Fredoka_700Bold', // titres, gros chiffres
  heading: 'Fredoka_600SemiBold', // titres de cartes, boutons
  body: 'Fredoka_400Regular',
  bodyMedium: 'Fredoka_500Medium',
};

export const radius = { sm: 10, md: 16, lg: 22, pill: 999 };

/** Épaisseur des contours d'encre et décalage de l'ombre « autocollant ». */
export const BORDER = 2.5;
export const OFFSET = 4;

/** Ombre douce, pour ce qui n'a pas de contour (rare dans ce style). */
export const shadow = {
  shadowColor: '#1E1B18',
  shadowOpacity: 0.12,
  shadowRadius: 10,
  shadowOffset: { width: 0, height: 4 },
  elevation: 3,
};
