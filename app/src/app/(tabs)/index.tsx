import Ionicons from '@expo/vector-icons/Ionicons';
import { router } from 'expo-router';
import { useState } from 'react';
import { Pressable, ScrollView, StyleSheet, Text, useWindowDimensions, View } from 'react-native';
import Animated from 'react-native-reanimated';
import { useSafeAreaInsets } from 'react-native-safe-area-context';
import { ArtworkCard, openArtwork } from '../../components/ArtworkCard';
import { ArtworkView } from '../../components/ArtworkView';
import { BoldButton, Doodle, OutlineText, PressBox, riseIn, Sticker } from '../../components/ui';
import { artworksOf, CATALOG, dailyArtwork, LIFETIME_PRICE, THEMES } from '../../data/catalog';
import type { Artwork, Theme } from '../../data/types';
import { useUnlocked } from '../../lib/access';
import { feelSelect } from '../../lib/feel';
import { useAllProgress } from '../../lib/useProgress';
import { BORDER, colors, fonts, pastel, radius, themeColor } from '../../theme';

const GAP = 14;
const PAD = 20;

/** Onglet Catalogue : le coloriage du jour, l'accès à vie, puis les œuvres par thème. */
export default function CatalogScreen() {
  const { width } = useWindowDimensions();
  const insets = useSafeAreaInsets();
  const cardWidth = (width - PAD * 2 - GAP) / 2;
  const progress = useAllProgress();
  const unlocked = useUnlocked();
  const open = (a: Artwork) => openArtwork(a, progress, unlocked);
  const [filter, setFilter] = useState<Theme | 'all'>('all');
  const daily = dailyArtwork();
  const dailyProgress = progress[daily.id]?.easy;
  const dailyDone = !!dailyProgress?.done;
  const dailyStarted = !dailyDone && (dailyProgress?.count ?? 0) > 0;

  // une œuvre terminée (quelle que soit sa version) quitte le catalogue : elle est dans Ma galerie
  const isDone = (a: Artwork) => !!(progress[a.id]?.easy?.done || progress[a.id]?.detail?.done);
  const toColor = (t: Theme) => artworksOf(t).filter((a) => !isDone(a));
  const nDone = CATALOG.filter(isDone).length;
  const themes = THEMES.filter((t) => toColor(t.key).length > 0);
  // thème filtré vidé (sa dernière œuvre vient d'être terminée) : retour à « Tous »
  const active = themes.some((t) => t.key === filter) ? filter : 'all';
  // « Tous » : chaque œuvre une seule fois, dans son thème principal (le premier de sa liste) ;
  // un filtre de thème montre toutes ses œuvres, même celles dont c'est le thème secondaire
  const listFor = (t: Theme) => (active === 'all' ? toColor(t).filter((a) => a.themes[0] === t) : toColor(t));
  const shown = (active === 'all' ? themes : themes.filter((t) => t.key === active)).filter((t) => listFor(t.key).length > 0);

  return (
    <ScrollView contentContainerStyle={{ paddingTop: insets.top + 18, paddingBottom: 32 }}>
      {/* Titre façon couverture */}
      <View style={styles.header}>
        <Doodle name="sparkles" size={22} rotate={-12} style={{ position: 'absolute', left: PAD - 4, top: -4 }} />
        <Doodle name="heart" size={16} rotate={14} color={colors.accent} style={{ position: 'absolute', right: PAD + 8, top: 6 }} />
        <Doodle name="flower-outline" size={20} rotate={8} style={{ position: 'absolute', right: PAD + 34, top: 44 }} />
        <OutlineText size={44}>InkyColor</OutlineText>
        <Text style={styles.tagline}>Coloriages par numéros, tout en douceur · sans pub</Text>
      </View>

      {/* Le coloriage du jour : toujours gratuit */}
      <Animated.View entering={riseIn()} style={styles.block}>
        <PressBox onPress={() => open(daily)} color={pastel.peach} innerStyle={styles.daily} accessibilityLabel={`Coloriage du jour : ${daily.title}`}>
          <View style={styles.dailyThumb}>
            <ArtworkView data={daily.data} lineart={daily.lineart} coloring={dailyProgress?.coloring} size={112} />
          </View>
          <View style={{ flex: 1, gap: 4 }}>
            <Sticker label="Coloriage du jour" color={pastel.butter} />
            <Text style={styles.dailyTitle} numberOfLines={2}>{daily.title}</Text>
            <Text style={styles.dailyMeta}>{daily.data.regions.length} cases · gratuit</Text>
            <BoldButton
              small
              label={dailyDone ? 'Revoir' : dailyStarted ? 'Reprendre' : 'Colorier'}
              icon="arrow-forward"
              onPress={() => open(daily)}
              style={{ alignSelf: 'flex-start', marginTop: 6 }}
            />
          </View>
        </PressBox>
      </Animated.View>

      {/* Accès à vie */}
      {!unlocked && (
        <Animated.View entering={riseIn(80)} style={styles.block}>
          <PressBox onPress={() => router.push('/unlock')} color={pastel.butter} r={radius.md} innerStyle={styles.lifetime} accessibilityLabel="Accès à vie">
            <View style={styles.lifetimeIcon}>
              <Ionicons name="infinite" size={24} color={colors.ink} />
            </View>
            <View style={{ flex: 1 }}>
              <Text style={styles.lifetimeTitle}>Tout InkyColor, pour toujours</Text>
              <Text style={styles.lifetimeText}>Tout le catalogue + les versions détaillées · {LIFETIME_PRICE}, une fois</Text>
            </View>
            <Ionicons name="chevron-forward" size={22} color={colors.ink} />
          </PressBox>
        </Animated.View>
      )}

      {/* Filtres par thème : chaque thème a son pastel */}
      <ScrollView horizontal showsHorizontalScrollIndicator={false} contentContainerStyle={styles.chips}>
        <Chip label="Tous" color={pastel.sky} active={active === 'all'} onPress={() => setFilter('all')} />
        {themes.map((t) => (
          <Chip key={t.key} label={t.label} color={themeColor[t.key]} active={active === t.key} onPress={() => setFilter(t.key)} />
        ))}
      </ScrollView>

      {nDone > 0 && (
        <Pressable onPress={() => router.navigate('/mine')} style={styles.doneLink} accessibilityRole="link">
          <Ionicons name="images-outline" size={18} color={colors.ink} />
          <Text style={styles.doneText}>
            {nDone} œuvre{nDone > 1 ? 's' : ''} terminée{nDone > 1 ? 's' : ''} · dans Ma galerie
          </Text>
          <Ionicons name="chevron-forward" size={16} color={colors.ink} />
        </Pressable>
      )}

      {themes.length === 0 && (
        <View style={styles.block}>
          <Text style={styles.sectionTitle}>Tout est colorié !</Text>
          <Text style={styles.description}>Bravo : retrouve toutes tes œuvres dans Ma galerie.</Text>
        </View>
      )}

      {shown.map((t) => (
        <View key={t.key} style={styles.section}>
          <View style={styles.sectionHead}>
            <View style={[styles.sectionDot, { backgroundColor: themeColor[t.key] }]} />
            <Text style={styles.sectionTitle}>{t.label}</Text>
            <Text style={styles.count}>{listFor(t.key).length}</Text>
          </View>
          <Text style={styles.description}>{t.description}</Text>
          <View style={styles.grid}>
            {listFor(t.key).map((a, i) => (
              <Animated.View key={a.id} entering={riseIn(40 * i, 350)}>
                <ArtworkCard
                  artwork={a}
                  progress={progress}
                  unlocked={unlocked}
                  width={cardWidth}
                  onPress={() => open(a)}
                  ribbon={a.id === daily.id && !unlocked ? 'Gratuit aujourd’hui' : undefined}
                />
              </Animated.View>
            ))}
          </View>
        </View>
      ))}
    </ScrollView>
  );
}

function Chip({ label, color, active, onPress }: { label: string; color: string; active: boolean; onPress: () => void }) {
  return (
    <Pressable
      onPress={() => {
        feelSelect();
        onPress();
      }}
      hitSlop={{ top: 6, bottom: 6 }}
      style={[styles.chip, active ? { backgroundColor: color, transform: [{ translateY: -1 }] } : null]}
      accessibilityRole="button"
      accessibilityState={{ selected: active }}
    >
      <Text style={styles.chipText}>{label}</Text>
    </Pressable>
  );
}

const styles = StyleSheet.create({
  header: { paddingHorizontal: PAD, paddingTop: 10, alignItems: 'flex-start' },
  tagline: { fontFamily: fonts.bodyMedium, fontSize: 15, color: colors.muted, marginTop: -2 },
  block: { marginHorizontal: PAD, marginTop: 18 },
  daily: { flexDirection: 'row', gap: 14, padding: 12 },
  dailyThumb: {
    width: 120,
    height: 120,
    borderRadius: radius.md,
    borderWidth: 2,
    borderColor: colors.ink,
    backgroundColor: colors.surface,
    alignItems: 'center',
    justifyContent: 'center',
    alignSelf: 'center',
    overflow: 'hidden',
  },
  dailyTitle: { fontFamily: fonts.display, fontSize: 22, color: colors.ink, lineHeight: 26, marginTop: 4 },
  dailyMeta: { fontFamily: fonts.body, fontSize: 13, color: colors.ink, opacity: 0.8 },
  lifetime: { flexDirection: 'row', alignItems: 'center', gap: 12, padding: 12 },
  lifetimeIcon: {
    width: 44,
    height: 44,
    borderRadius: 22,
    borderWidth: 2,
    borderColor: colors.ink,
    backgroundColor: colors.surface,
    alignItems: 'center',
    justifyContent: 'center',
  },
  lifetimeTitle: { fontFamily: fonts.heading, fontSize: 16, color: colors.ink },
  lifetimeText: { fontFamily: fonts.body, fontSize: 12, color: colors.ink, opacity: 0.8, marginTop: 1 },
  chips: { paddingHorizontal: PAD, paddingTop: 22, paddingBottom: 4, gap: 8 },
  chip: {
    minHeight: 38,
    paddingHorizontal: 14,
    justifyContent: 'center',
    borderRadius: radius.pill,
    borderWidth: 2,
    borderColor: colors.ink,
    backgroundColor: colors.surface,
  },
  chipText: { fontFamily: fonts.heading, fontSize: 14, color: colors.ink },
  section: { marginTop: 26, paddingHorizontal: PAD },
  sectionHead: { flexDirection: 'row', alignItems: 'center', gap: 8 },
  sectionDot: { width: 18, height: 18, borderRadius: 9, borderWidth: BORDER, borderColor: colors.ink },
  sectionTitle: { fontFamily: fonts.display, fontSize: 24, color: colors.ink },
  count: {
    fontFamily: fonts.heading,
    fontSize: 12,
    color: colors.ink,
    borderWidth: 2,
    borderColor: colors.ink,
    borderRadius: radius.pill,
    paddingHorizontal: 7,
    overflow: 'hidden',
  },
  description: { fontFamily: fonts.body, fontSize: 14, color: colors.muted, marginTop: 2 },
  doneLink: { flexDirection: 'row', alignItems: 'center', gap: 6, marginHorizontal: PAD, marginTop: 14, minHeight: 44 },
  doneText: { fontFamily: fonts.bodyMedium, fontSize: 14, color: colors.ink, textDecorationLine: 'underline' },
  grid: { flexDirection: 'row', flexWrap: 'wrap', gap: GAP, marginTop: 14 },
});
