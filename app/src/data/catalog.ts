import type { Artwork, Level, RegionsFile, Theme, Version } from './types';
import lecture from './artworks/lecture.json';
import lectureD from './artworks/lecture-detail.json';
import serre from './artworks/serre.json';
import serreD from './artworks/serre-detail.json';
import cuisine from './artworks/cuisine.json';
import cuisineD from './artworks/cuisine-detail.json';
import sieste from './artworks/sieste.json';
import siesteD from './artworks/sieste-detail.json';
import chat from './artworks/chat.json';
import chatD from './artworks/chat-detail.json';
import tasse from './artworks/tasse.json';
import tasseD from './artworks/tasse-detail.json';
import maison from './artworks/maison.json';
import maisonD from './artworks/maison-detail.json';
import fleurs from './artworks/fleurs.json';
import fleursD from './artworks/fleurs-detail.json';
import montgolfiere from './artworks/montgolfiere.json';
import montgolfiereD from './artworks/montgolfiere-detail.json';
import poisson from './artworks/poisson.json';
import poissonD from './artworks/poisson-detail.json';
import vitrail from './artworks/vitrail.json';
import vitrailD from './artworks/vitrail-detail.json';
import mandala from './artworks/mandala.json';
import mandalaD from './artworks/mandala-detail.json';
import vagues from './artworks/vagues.json';
import vaguesD from './artworks/vagues-detail.json';
import arabesques from './artworks/arabesques.json';
import arabesquesD from './artworks/arabesques-detail.json';

// La collection Bold & Easy de PinchColor (scripts/make_bold.py) : chaque œuvre en version
// Bold & Easy (gros trait, grandes cases) et en version détaillée (accès à vie).

export const LEVEL_LABEL: Record<Level, string> = { facile: 'Facile', moyen: 'Moyen', difficile: 'Difficile' };
export const VERSION_LABEL: Record<Version, string> = { easy: 'Bold & Easy', detail: 'Détaillé' };

/** Prix affiché de l'accès à vie (démo : pas de paiement réel dans le MVP). */
export const LIFETIME_PRICE = '4,99 €';

export const THEMES: { key: Theme; label: string; description: string }[] = [
  { key: 'cosy', label: 'Scènes cosy', description: 'Une tasse, un plaid, la maison : de quoi ralentir.' },
  { key: 'animaux', label: 'Chats & animaux', description: 'Des bêtes douces, des formes rondes.' },
  { key: 'vitraux', label: 'Vitraux & mandalas', description: 'Des motifs à remplir sans réfléchir.' },
  { key: 'nature', label: 'Nature & évasion', description: 'Fleurs, ciel et grand large.' },
];

const ATELIER = {
  name: 'Atelier PinchColor',
  bio: 'Des illustrations originales dessinées pour PinchColor, en gros traits et grandes cases : faciles à toucher du doigt, faites pour se détendre.',
};

function bold(
  id: string,
  title: string,
  themes: Theme[],
  easy: unknown,
  detail: unknown,
  lineart: number,
  detailLineart: number,
  free = false,
): Artwork {
  return {
    id,
    title,
    themes,
    artist: ATELIER,
    data: easy as RegionsFile,
    detail: detail as RegionsFile,
    lineart,
    detailLineart,
    free,
    credit: 'Création originale PinchColor',
  };
}

export const CATALOG: Artwork[] = [
  bold('lecture', 'Le coin lecture', ['cosy'], lecture, lectureD,
    require('../../assets/artworks/lecture-lines.png'), require('../../assets/artworks/lecture-detail-lines.png'), true),
  bold('serre', 'La serre', ['nature', 'cosy'], serre, serreD,
    require('../../assets/artworks/serre-lines.png'), require('../../assets/artworks/serre-detail-lines.png')),
  bold('sieste', 'La sieste', ['animaux', 'cosy'], sieste, siesteD,
    require('../../assets/artworks/sieste-lines.png'), require('../../assets/artworks/sieste-detail-lines.png')),
  bold('cuisine', 'La cuisine gourmande', ['cosy'], cuisine, cuisineD,
    require('../../assets/artworks/cuisine-lines.png'), require('../../assets/artworks/cuisine-detail-lines.png')),
  bold('chat', 'Le chat endormi', ['animaux', 'cosy'], chat, chatD,
    require('../../assets/artworks/chat-lines.png'), require('../../assets/artworks/chat-detail-lines.png'), true),
  bold('tasse', 'La tasse du dimanche', ['cosy'], tasse, tasseD,
    require('../../assets/artworks/tasse-lines.png'), require('../../assets/artworks/tasse-detail-lines.png')),
  bold('maison', 'La maisonnette', ['cosy', 'nature'], maison, maisonD,
    require('../../assets/artworks/maison-lines.png'), require('../../assets/artworks/maison-detail-lines.png')),
  bold('fleurs', 'Le pot de fleurs', ['nature', 'cosy'], fleurs, fleursD,
    require('../../assets/artworks/fleurs-lines.png'), require('../../assets/artworks/fleurs-detail-lines.png')),
  bold('montgolfiere', 'La montgolfière', ['nature'], montgolfiere, montgolfiereD,
    require('../../assets/artworks/montgolfiere-lines.png'), require('../../assets/artworks/montgolfiere-detail-lines.png'), true),
  bold('poisson', 'Le poisson des tropiques', ['animaux', 'nature'], poisson, poissonD,
    require('../../assets/artworks/poisson-lines.png'), require('../../assets/artworks/poisson-detail-lines.png')),
  bold('vitrail', 'Vitrail', ['vitraux'], vitrail, vitrailD,
    require('../../assets/artworks/vitrail-lines.png'), require('../../assets/artworks/vitrail-detail-lines.png'), true),
  bold('mandala', 'Mandala', ['vitraux'], mandala, mandalaD,
    require('../../assets/artworks/mandala-lines.png'), require('../../assets/artworks/mandala-detail-lines.png')),
  bold('vagues', 'Vagues au couchant', ['nature', 'vitraux'], vagues, vaguesD,
    require('../../assets/artworks/vagues-lines.png'), require('../../assets/artworks/vagues-detail-lines.png')),
  bold('arabesques', 'Arabesques', ['vitraux'], arabesques, arabesquesD,
    require('../../assets/artworks/arabesques-lines.png'), require('../../assets/artworks/arabesques-detail-lines.png')),
];

export function getArtwork(id: string): Artwork | undefined {
  return CATALOG.find((a) => a.id === id);
}

export function artworksOf(theme: Theme): Artwork[] {
  return CATALOG.filter((a) => a.themes.includes(theme));
}

/** Le coloriage d'une version (la détaillée si elle existe et qu'on la demande). */
export function versionData(artwork: Artwork, version: Version) {
  if (version === 'detail' && artwork.detail) return { data: artwork.detail, lineart: artwork.detailLineart };
  return { data: artwork.data, lineart: artwork.lineart };
}

export function levelOf(data: RegionsFile): Level {
  return data.difficulty?.level ?? 'moyen';
}

/** Le coloriage du jour : un par jour, à tour de rôle dans le catalogue. */
export function dailyArtwork(date = new Date()): Artwork {
  const day = Math.floor(Date.UTC(date.getFullYear(), date.getMonth(), date.getDate()) / 86_400_000);
  return CATALOG[day % CATALOG.length];
}

/** Peut-on colorier cette version ? Gratuit : le coloriage du jour et les œuvres « free », en Bold & Easy. */
export function canPlay(artwork: Artwork, version: Version, unlocked: boolean): boolean {
  if (unlocked) return true;
  if (version === 'detail') return false;
  return !!artwork.free || dailyArtwork().id === artwork.id;
}
