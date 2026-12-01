import Ionicons from '@expo/vector-icons/Ionicons';
import { router } from 'expo-router';
import { StyleSheet, Text, View } from 'react-native';
import { canPlay } from '../data/catalog';
import type { Artwork } from '../data/types';
import { routeFor, type ProgressMap } from '../lib/useProgress';
import { BORDER, colors, fonts, OFFSET, pastel, radius, themeColor } from '../theme';
import { ArtworkView } from './ArtworkView';
import { PressBox, Sticker } from './ui';

/** Ouvrir une œuvre en Bold & Easy : coloriage, récap si terminée, ou accès à vie si verrouillée. */
export function openArtwork(artwork: Artwork, progress: ProgressMap, unlocked: boolean) {
  if (!canPlay(artwork, 'easy', unlocked)) {
    router.push(`/unlock?from=${artwork.id}`);
    return;
  }
  const done = !!progress[artwork.id]?.easy?.done;
  router.push(routeFor(artwork.id, 'easy', done));
}

type Props = {
  artwork: Artwork;
  progress: ProgressMap;
  unlocked: boolean;
  width: number;
  onPress: () => void;
  /** Mention en haut de la carte (« Gratuit aujourd'hui »…). */
  ribbon?: string;
};

/**
 * Carte d'une œuvre, façon couverture de cahier : vignette sur fond pastel (celui de son
 * thème), contour d'encre, ombre décalée qui s'enfonce au toucher.
 */
export function ArtworkCard({ artwork, progress, unlocked, width, onPress, ribbon }: Props) {
  const p = progress[artwork.id]?.easy;
  const ratio = (p?.count ?? 0) / artwork.data.regions.length;
  const done = !!p?.done;
  const locked = !canPlay(artwork, 'easy', unlocked);
  const bg = themeColor[artwork.themes[0]] ?? pastel.peach;
  const boxW = width - OFFSET; // l'ombre décalée prend OFFSET à droite
  const inner = boxW - 2 * BORDER - 16; // largeur utile de la vignette
  // Même cadre pour toutes les œuvres : une page au format 4:5 qu'elles remplissent entièrement
  // (les plus étroites sont à peine recadrées en haut et en bas).
  const pageW = inner - THUMB_PAD * 2;
  const pageH = pageW / PAGE_RATIO;
  const { width: w, height: h } = artwork.data;
  const fill = w / h > PAGE_RATIO ? pageH / h : pageW / w; // échelle « remplir »
  const size = fill * Math.max(w, h);

  return (
    <PressBox
      onPress={onPress}
      style={{ width: boxW }}
      color={colors.surface}
      r={radius.md}
      innerStyle={styles.card}
      accessibilityLabel={`${artwork.title}${locked ? ', verrouillé' : done ? ', terminé' : ''}`}
    >
      <View style={[styles.thumb, { backgroundColor: bg, height: pageH + THUMB_PAD * 2 }]}>
        <View style={[styles.page, { width: pageW, height: pageH }]}>
          <ArtworkView data={artwork.data} lineart={artwork.lineart} coloring={p?.coloring} size={size} />
        </View>
        {locked && (
          <View style={styles.lock}>
            <Ionicons name="lock-closed" size={15} color={colors.ink} />
          </View>
        )}
        {/* coloriage en cours : pastille pourcentage en bas à droite de la vignette */}
        {!done && ratio > 0 && (
          <View style={styles.pct} accessibilityLabel={`${Math.round(ratio * 100)} % colorié`}>
            <Text style={styles.pctText}>{Math.max(1, Math.round(ratio * 100))} %</Text>
          </View>
        )}
      </View>
      {ribbon ? (
        <Sticker label={ribbon} color={pastel.butter} style={styles.badge} />
      ) : done ? (
        <Sticker label="Terminé ✓" color={pastel.mint} style={styles.badge} />
      ) : artwork.free && !unlocked ? (
        <Sticker label="Gratuit" color={pastel.butter} style={styles.badge} />
      ) : null}
      <View style={styles.info}>
        <Text style={styles.title} numberOfLines={1}>{artwork.title}</Text>
        <Text style={styles.meta} numberOfLines={1}>
          {artwork.data.regions.length} cases{artwork.detail ? ` · détaillé ${artwork.detail.regions.length}` : ''}
        </Text>
      </View>
    </PressBox>
  );
}

const PAGE_RATIO = 4 / 5;
const THUMB_PAD = 8;

const styles = StyleSheet.create({
  card: { padding: 8 },
  page: {
    overflow: 'hidden',
    alignItems: 'center',
    justifyContent: 'center',
    borderRadius: 4,
    borderWidth: 1.5,
    borderColor: colors.ink,
    backgroundColor: colors.surface,
  },
  thumb: {
    alignItems: 'center',
    justifyContent: 'center',
    borderRadius: radius.sm,
    borderWidth: 2,
    borderColor: colors.ink,
    overflow: 'hidden',
  },
  lock: {
    position: 'absolute',
    top: 6,
    right: 6,
    width: 30,
    height: 30,
    borderRadius: 15,
    backgroundColor: colors.surface,
    borderWidth: 2,
    borderColor: colors.ink,
    alignItems: 'center',
    justifyContent: 'center',
  },
  badge: { position: 'absolute', top: 2, left: 2 },
  pct: {
    position: 'absolute',
    right: 6,
    bottom: 6,
    backgroundColor: pastel.butter,
    borderWidth: 2,
    borderColor: colors.ink,
    borderRadius: radius.pill,
    paddingHorizontal: 9,
    paddingVertical: 2,
  },
  pctText: { fontFamily: fonts.heading, fontSize: 13, color: colors.ink, fontVariant: ['tabular-nums'] },
  info: { paddingHorizontal: 2, paddingTop: 8, paddingBottom: 2 },
  title: { fontFamily: fonts.heading, fontSize: 16, color: colors.ink },
  meta: { fontFamily: fonts.body, fontSize: 12, color: colors.muted },
});
