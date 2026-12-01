import Ionicons from '@expo/vector-icons/Ionicons';
import { Redirect, router, Stack, useLocalSearchParams } from 'expo-router';
import { useEffect, useMemo, useRef, useState } from 'react';
import { Pressable, StyleSheet, Text, View } from 'react-native';
import { useSafeAreaInsets } from 'react-native-safe-area-context';
import { ColoringCanvas } from '../../components/ColoringCanvas';
import { Palette, type PaletteEntry } from '../../components/Palette';
import { canPlay, getArtwork, versionData } from '../../data/catalog';
import type { Region, Version } from '../../data/types';
import { isUnlocked } from '../../lib/access';
import { feelArtworkDone, feelColorDone, feelSelect, feelWrong, initFeel } from '../../lib/feel';
import {
  emptyStats,
  loadColoring,
  loadStats,
  saveColoring,
  saveStats,
  type Coloring,
  type ColoringStats,
} from '../../lib/progress';
import { BORDER, colors, fonts, pastel, radius } from '../../theme';

/** Cumule le temps actif dans `st` : les pauses de plus d'une minute ne comptent pas. Renvoie l'heure. */
function tick(st: ColoringStats) {
  const now = Date.now();
  st.startedAt ??= now;
  if (st.lastAt) st.elapsedMs += Math.min(now - st.lastAt, 60_000);
  st.lastAt = now;
  return now;
}

// Fin d'œuvre : la dernière encre sèche, un court silence (la suspension), l'arpège, puis l'écran de fin.
const FINISH_SILENCE = 300;
const FINISH_NAVIGATE = 900; // après le début de l'arpège : il résonne pendant la transition
const FINISH_FALLBACK = 2600; // si l'animation n'a pas signalé sa fin

/** Écran coloriage par numéros : on choisit un numéro, on tape les cases qui le portent. */
export default function ColoringScreen() {
  const params = useLocalSearchParams<{ id: string; v?: string }>();
  const id = params.id;
  const version: Version = params.v === 'detail' ? 'detail' : 'easy';
  const artwork = getArtwork(id);
  const { data, lineart } = artwork ? versionData(artwork, version) : { data: null, lineart: undefined };
  // accès : null = en cours de vérification
  const [allowed, setAllowed] = useState<boolean | null>(null);
  const insets = useSafeAreaInsets();
  const [coloring, setColoring] = useState<Coloring | null>(null);
  const [selected, setSelected] = useState<number | null>(null);
  const stats = useRef(emptyStats());
  // source de vérité entre deux rendus (taps rapprochés)
  const coloringRef = useRef<Coloring | null>(null);
  const finishing = useRef(false);
  const navigated = useRef(false);
  // cases dont le séchage déclenche un son : dernière case d'une couleur, dernière case de l'œuvre
  const colorDoneOn = useRef(new Set<number>());
  const finalRegion = useRef<number | null>(null);

  useEffect(() => {
    initFeel();
    if (artwork) isUnlocked().then((u) => setAllowed(canPlay(artwork, version, u)));
    loadColoring(id, version).then((c) => {
      coloringRef.current = c;
      setColoring(c);
    });
    loadStats(id, version).then((st) => {
      stats.current = { ...st, lastAt: undefined }; // nouvelle séance : pas de temps compté depuis la dernière
    });
  }, [id, version, artwork]);

  // Par numéro : nombre de cases au total et restantes.
  const entries = useMemo<PaletteEntry[]>(() => {
    if (!data || !coloring) return [];
    const total = new Map<number, number>();
    const left = new Map<number, number>();
    for (const r of data.regions) {
      total.set(r.color, (total.get(r.color) ?? 0) + 1);
      if (!coloring[r.id]) left.set(r.color, (left.get(r.color) ?? 0) + 1);
    }
    return [...total.keys()]
      .sort((a, b) => a - b)
      .map((num) => ({ num, hex: data.palette[num], total: total.get(num)!, left: left.get(num) ?? 0 }));
  }, [data, coloring]);

  if (!artwork || !data) return <Text style={{ padding: 20 }}>Coloriage introuvable.</Text>;
  if (allowed === false) return <Redirect href={`/unlock?from=${artwork.id}`} />;
  if (!coloring || allowed === null) return null;

  // Par défaut : le premier numéro qui a encore des cases.
  const current = selected ?? entries.find((e) => e.left > 0)?.num ?? entries[0]?.num ?? 1;
  const count = data.regions.length;
  const nColored = Object.keys(coloring).length;
  const pct = Math.round((nColored / count) * 100);
  const q = version === 'detail' ? '?v=detail' : '';

  const goDone = () => {
    if (navigated.current) return;
    navigated.current = true;
    router.replace(`/done/${artwork.id}${q}`);
  };

  const celebrate = () => {
    if (navigated.current) return;
    setTimeout(() => {
      feelArtworkDone();
      setTimeout(goDone, FINISH_NAVIGATE);
    }, FINISH_SILENCE);
  };

  const finish = (region: Region) => {
    if (finishing.current) return;
    finishing.current = true;
    finalRegion.current = region.id;
    stats.current.completedAt = tick(stats.current);
    saveStats(artwork.id, version, stats.current);
    setTimeout(goDone, FINISH_FALLBACK);
  };

  // L'encre d'une case a séché : c'est là que tombent les sons de récompense, pile sur l'image.
  const onFillDone = (region: Region) => {
    if (region.id === finalRegion.current) {
      finalRegion.current = null;
      celebrate();
    } else if (colorDoneOn.current.delete(region.id)) {
      feelColorDone();
    }
  };

  const onTapRegion = (region: Region) => {
    const cur = coloringRef.current ?? coloring;
    if (cur[region.id]) return false;
    if (region.color !== current) {
      feelWrong();
      return false;
    }
    const next = { ...cur, [region.id]: data.palette[region.color] };
    coloringRef.current = next;
    setColoring(next);
    saveColoring(artwork.id, version, next);
    tick(stats.current);
    saveStats(artwork.id, version, stats.current);

    const filled = Object.keys(next).length;
    if (filled === count) {
      finish(region);
      return true;
    }
    // Couleur terminée : bulles quand son encre aura séché ; on passe tout de suite au numéro suivant.
    const leftForColor = data.regions.some((r) => r.color === region.color && !next[r.id]);
    if (!leftForColor) {
      colorDoneOn.current.add(region.id);
      const nums = entries.map((e) => e.num);
      const i = nums.indexOf(region.color);
      const order = [...nums.slice(i + 1), ...nums.slice(0, i)];
      const nextNum = order.find((n) => data.regions.some((r) => r.color === n && !next[r.id]));
      if (nextNum !== undefined) setSelected(nextNum);
    }
    return true;
  };

  return (
    <View style={{ flex: 1 }}>
      <Stack.Screen
        options={{
          title: artwork.title,
          headerRight: () => (
            <View style={styles.headerRight}>
              <Pressable
                onPress={() => router.push('/settings')}
                hitSlop={8}
                style={styles.gear}
                accessibilityLabel="Réglages sons et vibrations"
              >
                <Ionicons name="musical-notes-outline" size={18} color={colors.ink} />
              </Pressable>
              <Text style={styles.pct}>{pct} %</Text>
            </View>
          ),
        }}
      />
      <ColoringCanvas
        data={data}
        lineart={lineart}
        coloring={coloring}
        selected={current}
        onTapRegion={onTapRegion}
        onFillDone={onFillDone}
      />
      <View style={[styles.sheet, { paddingBottom: insets.bottom + 4 }]}>
        <Palette
          entries={entries}
          selected={current}
          onSelect={(n) => {
            feelSelect();
            setSelected(n);
          }}
        />
      </View>
    </View>
  );
}

const styles = StyleSheet.create({
  // la palette est une feuille posée sur le dessin : contour d'encre en haut
  sheet: {
    backgroundColor: colors.paper,
    borderTopLeftRadius: radius.lg,
    borderTopRightRadius: radius.lg,
    marginTop: -radius.lg,
    borderWidth: BORDER,
    borderBottomWidth: 0,
    borderColor: colors.ink,
  },
  headerRight: { flexDirection: 'row', alignItems: 'center', gap: 8 },
  gear: {
    width: 36,
    height: 36,
    borderRadius: 18,
    borderWidth: 2,
    borderColor: colors.ink,
    backgroundColor: colors.surface,
    alignItems: 'center',
    justifyContent: 'center',
  },
  pct: {
    fontFamily: fonts.heading,
    fontSize: 13,
    color: colors.ink,
    backgroundColor: pastel.butter,
    borderWidth: 2,
    borderColor: colors.ink,
    borderRadius: radius.pill,
    paddingHorizontal: 10,
    paddingVertical: 3,
    overflow: 'hidden',
    fontVariant: ['tabular-nums'],
  },
});
