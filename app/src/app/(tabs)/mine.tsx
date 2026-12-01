import { router } from 'expo-router';
import { useMemo } from 'react';
import { ScrollView, StyleSheet, Text, useWindowDimensions, View } from 'react-native';
import Animated from 'react-native-reanimated';
import { useSafeAreaInsets } from 'react-native-safe-area-context';
import { ArtworkView } from '../../components/ArtworkView';
import { BoldButton, Doodle, OutlineText, PressBox, ProgressBar, riseIn, Sticker } from '../../components/ui';
import { CATALOG, VERSION_LABEL, versionData } from '../../data/catalog';
import type { Artwork, RegionsFile, Version } from '../../data/types';
import { colorShares, wallColor, type ColorShare } from '../../lib/colorStats';
import type { Coloring } from '../../lib/progress';
import { routeFor, useAllProgress } from '../../lib/useProgress';
import { BORDER, colors, fonts, OFFSET, pastel, radius } from '../../theme';

type Entry = {
  artwork: Artwork;
  version: Version;
  data: RegionsFile;
  lineart?: number;
  coloring: Coloring;
  ratio: number;
  done: boolean;
  completedAt?: number;
  shares: ColorShare[];
  wall: string;
};

const PAD = 20;
const GAP = 14;

const formatDate = (t: number) => new Date(t).toLocaleDateString('fr-FR', { day: 'numeric', month: 'long' });

/**
 * Onglet Mes œuvres : une galerie. Les œuvres terminées sont encadrées sous passe-partout,
 * sur un mur teinté par leur couleur dominante, avec leur ruban de couleurs ; la dernière
 * terminée est à l'honneur. Les coloriages en cours attendent dans « À reprendre ».
 */
export default function MineScreen() {
  const insets = useSafeAreaInsets();
  const { width } = useWindowDimensions();
  const progress = useAllProgress();

  const entries = useMemo<Entry[]>(
    () =>
      CATALOG.flatMap((artwork) =>
        (['easy', 'detail'] as Version[]).flatMap((version) => {
          const p = progress[artwork.id]?.[version];
          if (!p?.count && !p?.done) return [];
          const { data, lineart } = versionData(artwork, version);
          const shares = colorShares(data, p.coloring);
          return [
            {
              artwork,
              version,
              data,
              lineart,
              coloring: p.coloring,
              ratio: p.count / data.regions.length,
              done: p.done,
              completedAt: p.completedAt,
              shares,
              wall: wallColor(shares, colors.paper),
            },
          ];
        }),
      ),
    [progress],
  );

  const finished = entries.filter((e) => e.done).sort((a, b) => (b.completedAt ?? 0) - (a.completedAt ?? 0));
  const inProgress = entries.filter((e) => !e.done).sort((a, b) => b.ratio - a.ratio);
  const [hero, ...rest] = finished;
  const nColors = new Set(finished.flatMap((e) => e.shares.map((s) => s.hex))).size;

  // mosaïque sur deux colonnes : chaque œuvre va dans la colonne la moins haute
  const colW = (width - PAD * 2 - GAP) / 2;
  const columns: Entry[][] = [[], []];
  const heights = [0, 0];
  for (const e of rest) {
    const c = heights[0] <= heights[1] ? 0 : 1;
    columns[c].push(e);
    heights[c] += (e.data.height / e.data.width) * colW + 70;
  }

  const open = (e: Entry) => router.push(routeFor(e.artwork.id, e.version, e.done));

  return (
    <ScrollView contentContainerStyle={{ paddingTop: insets.top + 24, paddingBottom: 32 }}>
      <View style={styles.header}>
        <Doodle name="star" size={18} rotate={-10} color={pastel.butter} style={{ position: 'absolute', right: PAD + 10, top: 4 }} />
        <Doodle name="sparkles-outline" size={22} rotate={12} style={{ position: 'absolute', right: PAD + 40, top: 30 }} />
        <OutlineText size={40} shadowColor={pastel.pink}>Ma galerie</OutlineText>
        {finished.length > 0 && (
          <Text style={styles.subtitle}>
            {finished.length} œuvre{finished.length > 1 ? 's' : ''} terminée{finished.length > 1 ? 's' : ''} · {nColors} couleurs posées
          </Text>
        )}
      </View>

      {entries.length === 0 && (
        <View style={styles.empty}>
          <Text style={styles.emptyTitle}>Ta galerie t’attend</Text>
          <Text style={styles.emptyText}>
            Chaque œuvre que tu termines viendra s’accrocher ici, avec ses couleurs. Le coloriage du jour est un bon début.
          </Text>
          <BoldButton label="Voir le catalogue" icon="arrow-forward" onPress={() => router.navigate('/')} style={{ marginTop: 8 }} />
        </View>
      )}

      {inProgress.length > 0 && (
        <View style={styles.section}>
          <Text style={[styles.sectionTitle, { paddingHorizontal: PAD }]}>À reprendre</Text>
          <ScrollView horizontal showsHorizontalScrollIndicator={false} contentContainerStyle={styles.resumeRow}>
            {inProgress.map((e) => (
              <PressBox
                key={`${e.artwork.id}-${e.version}`}
                onPress={() => open(e)}
                r={radius.md}
                innerStyle={styles.resume}
                accessibilityLabel={`Reprendre ${e.artwork.title}, ${Math.round(e.ratio * 100)} %`}
              >
                <View style={styles.resumeThumb}>
                  <ArtworkView data={e.data} lineart={e.lineart} coloring={e.coloring} size={104} />
                </View>
                <Text style={styles.resumeTitle} numberOfLines={1}>{e.artwork.title}</Text>
                <ProgressBar ratio={e.ratio} height={8} />
                <Text style={styles.resumeMeta}>{Math.round(e.ratio * 100)} %</Text>
              </PressBox>
            ))}
          </ScrollView>
        </View>
      )}

      {hero && (
        <Animated.View entering={riseIn(0, 450)} style={[styles.section, { paddingHorizontal: PAD }]}>
          <Sticker label="Dernière œuvre" color={pastel.butter} tilt={-3} style={{ marginBottom: 10 }} />
          <Framed entry={hero} width={width - PAD * 2} big onPress={() => open(hero)} />
        </Animated.View>
      )}

      {rest.length > 0 && (
        <View style={[styles.section, { paddingHorizontal: PAD }]}>
          <Text style={styles.sectionTitle}>Toutes mes œuvres</Text>
          <View style={styles.masonry}>
            {columns.map((col, c) => (
              <View key={c} style={{ width: colW, gap: GAP }}>
                {col.map((e, i) => (
                  <Animated.View key={`${e.artwork.id}-${e.version}`} entering={riseIn(80 * (i * 2 + c), 400)}>
                    <Framed entry={e} width={colW} onPress={() => open(e)} />
                  </Animated.View>
                ))}
              </View>
            ))}
          </View>
        </View>
      )}
    </ScrollView>
  );
}

/** Une œuvre accrochée : mur teinté, passe-partout, puis titre et ruban de couleurs. */
function Framed({ entry, width, big, onPress }: { entry: Entry; width: number; big?: boolean; onPress: () => void }) {
  const wallPad = big ? 20 : 10;
  const matPad = big ? 10 : 6;
  // largeur moins l'ombre décalée, les contours du mur et du passe-partout, et les marges
  const inner = width - OFFSET - BORDER * 2 - wallPad * 2 - 2 * 2 - matPad * 2;
  const { data } = entry;
  const size = (inner * Math.max(data.width, data.height)) / data.width; // largeur imposée

  return (
    <View>
      <PressBox
        onPress={onPress}
        color={entry.wall}
        r={big ? radius.lg : radius.md}
        innerStyle={[styles.wall, { padding: wallPad }]}
        accessibilityLabel={`${entry.artwork.title}, ${entry.shares.length} couleurs`}
      >
        <View style={[styles.mat, { padding: matPad }]}>
          <ArtworkView data={data} lineart={entry.lineart} coloring={entry.coloring} size={size} />
        </View>
      </PressBox>
      <View style={[styles.caption, big && { marginTop: 14 }]}>
        <Text style={[styles.cardTitle, big && styles.heroTitle]} numberOfLines={1}>{entry.artwork.title}</Text>
        <Text style={styles.cardMeta} numberOfLines={1}>
          {big && entry.completedAt ? `Terminée le ${formatDate(entry.completedAt)} · ` : ''}
          {entry.shares.length} couleurs{entry.version === 'detail' ? ` · ${VERSION_LABEL.detail}` : ''}
        </Text>
        <ColorRibbon shares={entry.shares} height={big ? 12 : 7} />
        {big && <Swatches shares={entry.shares} />}
      </View>
    </View>
  );
}

/** Le ruban : chaque couleur occupe la place qu'elle prend dans l'œuvre. */
function ColorRibbon({ shares, height }: { shares: ColorShare[]; height: number }) {
  return (
    <View style={[styles.ribbon, { height, borderRadius: height / 2 }]}>
      {shares.map((s) => (
        <View key={s.hex} style={{ flex: s.share, backgroundColor: s.hex }} />
      ))}
    </View>
  );
}

/** Les couleurs principales en pastilles, de la plus présente à la moins présente. */
function Swatches({ shares }: { shares: ColorShare[] }) {
  const top = shares.slice(0, 8);
  const more = shares.length - top.length;
  return (
    <View style={styles.swatches}>
      {top.map((s) => (
        <View key={s.hex} style={[styles.swatch, { backgroundColor: s.hex }]} />
      ))}
      {more > 0 && <Text style={styles.more}>+{more}</Text>}
    </View>
  );
}

const styles = StyleSheet.create({
  header: { paddingHorizontal: PAD, paddingTop: 8 },
  subtitle: { fontFamily: fonts.bodyMedium, fontSize: 15, color: colors.muted, marginTop: -2 },
  section: { marginTop: 26 },
  sectionTitle: { fontFamily: fonts.display, fontSize: 24, color: colors.ink, marginBottom: 12 },

  // œuvre encadrée
  wall: { alignItems: 'center' },
  mat: { backgroundColor: colors.surface, borderRadius: 6, borderWidth: 2, borderColor: colors.ink },
  caption: { marginTop: 8, gap: 6, paddingRight: OFFSET },
  cardTitle: { fontFamily: fonts.heading, fontSize: 16, color: colors.ink },
  heroTitle: { fontFamily: fonts.display, fontSize: 26 },
  cardMeta: { fontFamily: fonts.body, fontSize: 13, color: colors.muted, marginTop: -4 },
  ribbon: { flexDirection: 'row', overflow: 'hidden', backgroundColor: colors.line, borderWidth: 2, borderColor: colors.ink },
  swatches: { flexDirection: 'row', alignItems: 'center', gap: 6, marginTop: 4, flexWrap: 'wrap' },
  swatch: { width: 26, height: 26, borderRadius: 13, borderWidth: 2, borderColor: colors.ink },
  more: { fontFamily: fonts.heading, fontSize: 13, color: colors.ink, marginLeft: 2 },
  masonry: { flexDirection: 'row', gap: GAP, alignItems: 'flex-start' },

  // à reprendre
  resumeRow: { paddingHorizontal: PAD, gap: 10, paddingBottom: 4 },
  resume: { width: 132, padding: 8, gap: 6 },
  resumeThumb: {
    height: 108,
    borderRadius: radius.sm,
    borderWidth: 2,
    borderColor: colors.ink,
    overflow: 'hidden',
    alignItems: 'center',
    justifyContent: 'center',
    backgroundColor: pastel.sky,
  },
  resumeTitle: { fontFamily: fonts.heading, fontSize: 14, color: colors.ink },
  resumeMeta: { fontFamily: fonts.heading, fontSize: 12, color: colors.accentText, marginTop: -2 },

  // vide
  empty: { marginTop: 48, alignItems: 'center', gap: 10, paddingHorizontal: 32 },
  emptyTitle: { fontFamily: fonts.display, fontSize: 24, color: colors.ink },
  emptyText: { fontFamily: fonts.body, fontSize: 15, color: colors.muted, textAlign: 'center', lineHeight: 21 },
});
