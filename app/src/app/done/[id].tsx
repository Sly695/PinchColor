import { router, useLocalSearchParams } from 'expo-router';
import { useEffect, useState } from 'react';
import { Image, Linking, Pressable, ScrollView, StyleSheet, Text, useWindowDimensions, View } from 'react-native';
import Animated, { FadeIn, FadeInDown, ZoomIn } from 'react-native-reanimated';
import { useSafeAreaInsets } from 'react-native-safe-area-context';
import { ArtworkView } from '../../components/ArtworkView';
import { BoldBox, BoldButton, Doodle, OutlineText, PressBox, riseIn } from '../../components/ui';
import { canPlay, CATALOG, getArtwork, LEVEL_LABEL, levelOf, VERSION_LABEL, versionData } from '../../data/catalog';
import type { Version } from '../../data/types';
import { isUnlocked } from '../../lib/access';
import { loadColoring, loadStats, resetProgress, type Coloring, type ColoringStats } from '../../lib/progress';
import { colorShares, wallColor } from '../../lib/colorStats';
import { BORDER, colors, fonts, OFFSET, pastel, radius } from '../../theme';

function formatDuration(ms: number) {
  const min = Math.round(ms / 60_000);
  if (min < 1) return '< 1 min';
  if (min < 60) return `${min} min`;
  return `${Math.floor(min / 60)} h ${String(min % 60).padStart(2, '0')}`;
}

function formatDate(ts: number) {
  return new Date(ts).toLocaleDateString('fr-FR', { day: 'numeric', month: 'long', year: 'numeric' });
}

/**
 * Récap d'une œuvre terminée : ton coloriage vs l'original, tes statistiques,
 * la fiche artiste. Affiché à la fin du coloriage, et à chaque fois qu'on
 * rouvre une œuvre terminée depuis le catalogue.
 */
export default function RecapScreen() {
  const params = useLocalSearchParams<{ id: string; v?: string }>();
  const id = params.id;
  const version: Version = params.v === 'detail' ? 'detail' : 'easy';
  const artwork = getArtwork(id);
  const [unlocked, setUnlockedState] = useState(false);
  const { width } = useWindowDimensions();
  const insets = useSafeAreaInsets();
  const [stats, setStats] = useState<ColoringStats | null>(null);
  const [view, setView] = useState<'mine' | 'original'>('mine');
  const [coloring, setColoring] = useState<Coloring>({});

  useEffect(() => {
    loadStats(id, version).then(setStats);
    loadColoring(id, version).then(setColoring);
    isUnlocked().then(setUnlockedState);
  }, [id, version]);

  if (!artwork) return null;
  const { data, lineart } = versionData(artwork, version);
  const { artist } = artwork;
  // « Encore un ? » : la version détaillée de cette œuvre, ou la suivante qu'on peut colorier
  const offerDetail = version === 'easy' && !!artwork.detail;
  const idx = CATALOG.findIndex((a) => a.id === artwork.id);
  const next = [...CATALOG.slice(idx + 1), ...CATALOG.slice(0, idx)].find((a) => canPlay(a, 'easy', unlocked));
  const initials = artist.name.split(' ').map((w) => w[0]).slice(0, 2).join('').toUpperCase();
  const levelLabel = LEVEL_LABEL[levelOf(data)];

  // Cadre de l'image : même taille pour « ton œuvre » et « l'original ».
  const frameW = width - 48 - OFFSET - BORDER * 2 - 36 - 4 - 16;
  const frameH = (frameW * data.height) / data.width;

  const cases = Object.keys(coloring).length;
  const nColors = new Set(Object.values(coloring)).size;
  const wall = wallColor(colorShares(data, coloring), colors.paper);
  const TILE_COLORS = [pastel.peach, pastel.sky, pastel.mint, pastel.lavender, pastel.butter];

  const tiles: { label: string; value: string }[] = [
    { label: 'Version', value: VERSION_LABEL[version] },
    { label: 'Niveau', value: levelLabel },
    { label: 'Cases coloriées', value: `${cases}/${data.regions.length}` },
    { label: 'Couleurs utilisées', value: String(nColors) },
    ...(stats?.elapsedMs ? [{ label: 'Temps', value: formatDuration(stats.elapsedMs) }] : []),
  ];

  return (
    <ScrollView
      contentContainerStyle={[styles.container, { paddingTop: insets.top + 28, paddingBottom: insets.bottom + 24 }]}
    >
      <Animated.View entering={ZoomIn.springify().damping(12)} style={styles.bravo}>
        <Doodle name="sparkles" size={26} rotate={-14} style={{ position: 'absolute', left: -30, top: 4 }} />
        <Doodle name="heart" size={20} rotate={16} color={colors.accent} style={{ position: 'absolute', right: -26, top: 0 }} />
        <Doodle name="star" size={16} rotate={8} color={pastel.butter} style={{ position: 'absolute', right: -40, top: 34 }} />
        <OutlineText size={46} fill={pastel.butter}>Bravo !</OutlineText>
      </Animated.View>
      <Animated.Text entering={FadeInDown.delay(80).duration(400)} style={styles.title}>
        {artwork.title}
      </Animated.Text>
      {stats?.completedAt && (
        <Animated.Text entering={FadeInDown.delay(120).duration(400)} style={styles.date}>
          le {formatDate(stats.completedAt)}
        </Animated.Text>
      )}

      {/* Ton œuvre / l'original */}
      {artwork.original && (
        <Animated.View entering={FadeIn.delay(150)} style={styles.segment}>
          {(['mine', 'original'] as const).map((v) => (
            <Pressable
              key={v}
              onPress={() => setView(v)}
              style={[styles.segmentBtn, view === v && styles.segmentBtnOn]}
            >
              <Text style={[styles.segmentText, view === v && styles.segmentTextOn]}>
                {v === 'mine' ? 'Ton œuvre' : 'L’original'}
              </Text>
            </Pressable>
          ))}
        </Animated.View>
      )}

      <Animated.View entering={ZoomIn.delay(180).springify().damping(14)}>
        <BoldBox color={wall} innerStyle={styles.wall}>
          <View style={styles.mat}>
        <View style={{ width: frameW, height: frameH }}>
          {view === 'mine' || !artwork.original ? (
            <ArtworkView data={data} lineart={lineart} coloring={coloring} size={Math.max(frameW, frameH)} />
          ) : (
            <Animated.View entering={FadeIn.duration(250)}>
              <Image source={artwork.original} style={{ width: frameW, height: frameH }} resizeMode="cover" />
            </Animated.View>
          )}
        </View>
          </View>
        </BoldBox>
      </Animated.View>
      {artwork.original && (
        <Text style={styles.caption}>
          {view === 'mine'
            ? 'Ta version, case après case.'
            : `L’estampe originale de ${artist.name}.`}
        </Text>
      )}

      {/* Ce que tu as fait */}
      <Animated.View entering={FadeInDown.delay(300).duration(400)} style={styles.stretch}>
        <BoldBox innerStyle={styles.card}>
        <Text style={styles.cardTitle}>Ton coloriage</Text>
        <View style={styles.tiles}>
          {tiles.map((t, i) => (
            <View key={t.label} style={[styles.tile, { backgroundColor: TILE_COLORS[i % TILE_COLORS.length] }]}>
              <Text style={styles.tileValue}>{t.value}</Text>
              <Text style={styles.tileLabel}>{t.label}</Text>
            </View>
          ))}
        </View>
        </BoldBox>
      </Animated.View>

      {/* Fiche artiste */}
      <Animated.View entering={FadeInDown.delay(380).duration(400)} style={styles.stretch}>
        <BoldBox innerStyle={styles.card}>
        <View style={styles.artistRow}>
          <View style={styles.avatar}>
            <Text style={styles.avatarText}>{initials}</Text>
          </View>
          <View style={{ flex: 1 }}>
            <Text style={styles.label}>Illustration de</Text>
            <Text style={styles.artistName}>{artist.name}</Text>
          </View>
        </View>
        <Text style={styles.bio}>{artist.bio}</Text>
        {artist.link && (
          <Pressable style={styles.secondaryBtn} onPress={() => Linking.openURL(artist.link!)}>
            <Text style={styles.secondaryBtnText}>{artist.linkLabel ?? 'Découvrir son travail'} →</Text>
          </Pressable>
        )}
        {artwork.credit && <Text style={styles.credit}>{artwork.credit}</Text>}
        </BoldBox>
      </Animated.View>

      {/* Encore un ? */}
      <Animated.View entering={riseIn(420, 400)} style={styles.stretch}>
        <BoldBox color={pastel.sky} innerStyle={styles.card}>
        <Text style={styles.cardTitle}>Encore un ?</Text>
        {offerDetail && (
          <PressBox
            r={radius.md}
            offset={3}
            innerStyle={styles.moreRow}
            accessibilityLabel="Colorier la version détaillée"
            onPress={() =>
              unlocked ? router.replace(`/color/${artwork.id}?v=detail`) : router.push(`/unlock?from=${artwork.id}`)
            }
          >
            <View style={styles.moreThumb}>
              <ArtworkView data={artwork.detail!} lineart={artwork.detailLineart} size={64} reference />
            </View>
            <View style={{ flex: 1 }}>
              <Text style={styles.moreTitle}>La version détaillée</Text>
              <Text style={styles.moreText}>
                {artwork.detail!.regions.length} cases, pour un vrai défi{unlocked ? '' : ' · accès à vie'}
              </Text>
            </View>
            <Text style={styles.moreArrow}>→</Text>
          </PressBox>
        )}
        {next && (
          <PressBox
            r={radius.md}
            offset={3}
            innerStyle={styles.moreRow}
            accessibilityLabel={`Colorier ${next.title}`}
            onPress={() => router.replace(`/color/${next.id}`)}
          >
            <View style={styles.moreThumb}>
              <ArtworkView data={next.data} lineart={next.lineart} size={64} reference />
            </View>
            <View style={{ flex: 1 }}>
              <Text style={styles.moreTitle}>{next.title}</Text>
              <Text style={styles.moreText}>Bold & Easy · {next.data.regions.length} cases</Text>
            </View>
            <Text style={styles.moreArrow}>→</Text>
          </PressBox>
        )}
        </BoldBox>
      </Animated.View>

      <Animated.View entering={FadeInDown.delay(450).duration(400)} style={styles.actions}>
        <BoldButton
          label="Retour au catalogue"
          style={{ alignSelf: 'stretch' }}
          onPress={() => (router.canDismiss() ? router.dismissTo('/') : router.replace('/'))}
        />
        <Pressable
          hitSlop={8}
          onPress={async () => {
            await resetProgress(artwork.id, version);
            router.replace(`/color/${artwork.id}${version === 'detail' ? '?v=detail' : ''}`);
          }}
        >
          <Text style={styles.link}>Recommencer ce coloriage</Text>
        </Pressable>
      </Animated.View>
    </ScrollView>
  );
}

const styles = StyleSheet.create({
  container: { paddingHorizontal: 24, alignItems: 'center', gap: 16 },
  stretch: { alignSelf: 'stretch' },
  bravo: { alignItems: 'center' },
  title: { fontFamily: fonts.display, fontSize: 28, color: colors.ink, marginTop: -10, textAlign: 'center' },
  date: { fontFamily: fonts.body, fontSize: 14, color: colors.muted, marginTop: -12 },
  segment: { flexDirection: 'row', backgroundColor: colors.surface, borderRadius: radius.pill, padding: 3, borderWidth: 2, borderColor: colors.ink },
  segmentBtn: { minHeight: 36, justifyContent: 'center', paddingHorizontal: 16, borderRadius: radius.pill },
  segmentBtnOn: { backgroundColor: pastel.butter },
  segmentText: { fontFamily: fonts.heading, fontSize: 14, color: colors.muted },
  segmentTextOn: { color: colors.ink },
  wall: { padding: 18 },
  mat: { padding: 8, backgroundColor: colors.surface, borderRadius: 6, borderWidth: 2, borderColor: colors.ink },
  caption: { fontFamily: fonts.body, fontSize: 13, color: colors.muted, marginTop: -6 },
  card: { padding: 16, gap: 12 },
  cardTitle: { fontFamily: fonts.display, fontSize: 20, color: colors.ink },
  tiles: { flexDirection: 'row', flexWrap: 'wrap', gap: 8 },
  tile: {
    flexGrow: 1,
    flexBasis: '28%',
    borderRadius: radius.md,
    borderWidth: 2,
    borderColor: colors.ink,
    paddingVertical: 10,
    paddingHorizontal: 6,
    alignItems: 'center',
    justifyContent: 'center',
  },
  tileValue: { fontFamily: fonts.display, fontSize: 20, lineHeight: 23, color: colors.ink, textAlign: 'center' },
  tileLabel: { fontFamily: fonts.body, fontSize: 12, color: colors.ink, opacity: 0.8, marginTop: 1, textAlign: 'center' },
  artistRow: { flexDirection: 'row', alignItems: 'center', gap: 12 },
  avatar: {
    width: 52,
    height: 52,
    borderRadius: 26,
    backgroundColor: pastel.pink,
    borderWidth: BORDER,
    borderColor: colors.ink,
    alignItems: 'center',
    justifyContent: 'center',
  },
  avatarText: { fontFamily: fonts.display, color: colors.ink, fontSize: 18 },
  label: { fontFamily: fonts.heading, fontSize: 12, color: colors.muted },
  artistName: { fontFamily: fonts.display, fontSize: 20, color: colors.ink },
  bio: { fontFamily: fonts.body, fontSize: 15, color: colors.ink, lineHeight: 21, opacity: 0.85 },
  secondaryBtn: { alignSelf: 'flex-start', minHeight: 44, justifyContent: 'center' },
  secondaryBtnText: { fontFamily: fonts.heading, fontSize: 15, color: colors.accentText },
  credit: { fontFamily: fonts.body, fontSize: 12, color: colors.muted },
  actions: { alignSelf: 'stretch', alignItems: 'center', gap: 14, marginTop: 4 },
  link: { fontFamily: fonts.heading, fontSize: 14, color: colors.muted, textDecorationLine: 'underline', paddingVertical: 10 },
  moreRow: { flexDirection: 'row', alignItems: 'center', gap: 12, padding: 8 },
  moreThumb: {
    width: 60,
    height: 60,
    borderRadius: radius.sm,
    borderWidth: 2,
    borderColor: colors.ink,
    overflow: 'hidden',
    alignItems: 'center',
    justifyContent: 'center',
    backgroundColor: pastel.peach,
  },
  moreTitle: { fontFamily: fonts.heading, fontSize: 16, color: colors.ink },
  moreText: { fontFamily: fonts.body, fontSize: 13, color: colors.muted, marginTop: 1 },
  moreArrow: { fontFamily: fonts.display, fontSize: 22, color: colors.ink },
});
