import Ionicons from '@expo/vector-icons/Ionicons';
import { useEffect, useRef } from 'react';
import { Pressable, ScrollView, StyleSheet, Text, View, type ScrollViewInstance } from 'react-native';
import { BORDER, colors, fonts } from '../theme';

/** Une couleur de la palette : son numéro, et combien de cases il reste à remplir. */
export type PaletteEntry = { num: number; hex: string; total: number; left: number };

type Props = {
  entries: PaletteEntry[];
  selected: number;
  onSelect: (num: number) => void;
};

/** Texte lisible sur la pastille : foncé sur couleur claire, blanc sur couleur foncée. */
function inkFor(hex: string) {
  const n = parseInt(hex.slice(1), 16);
  const r = (n >> 16) & 255;
  const g = (n >> 8) & 255;
  const b = n & 255;
  return 0.299 * r + 0.587 * g + 0.114 * b > 150 ? colors.ink : '#FFFFFF';
}

const SW = 48;
const GAP = 10;
const ITEM = SW + GAP + 4; // pastille + espace + ombre

export function Palette({ entries, selected, onSelect }: Props) {
  const scroll = useRef<ScrollViewInstance>(null);

  // la couleur choisie (y compris quand elle change toute seule) reste visible
  useEffect(() => {
    const i = entries.findIndex((e) => e.num === selected);
    if (i >= 0) scroll.current?.scrollTo({ x: Math.max(0, i * ITEM - ITEM * 2), animated: true });
  }, [selected, entries]);

  return (
    <ScrollView ref={scroll} horizontal showsHorizontalScrollIndicator={false} contentContainerStyle={styles.row}>
      {entries.map((e) => {
        const isSel = e.num === selected;
        const done = e.left === 0;
        const ink = inkFor(e.hex);
        return (
          <Pressable
            key={e.num}
            onPress={() => onSelect(e.num)}
            disabled={done}
            style={styles.item}
            hitSlop={4}
            accessibilityLabel={`Couleur ${e.num}${done ? ', terminée' : `, ${e.left} cases restantes`}`}
          >
            {/* la couleur choisie se soulève : ombre d'encre décalée, comme un autocollant */}
            <View style={[styles.lift, isSel && styles.liftOn]}>
              {isSel && <View style={styles.liftShadow} />}
              <View style={[styles.swatch, { backgroundColor: e.hex }, done && styles.swatchDone]}>
                {done ? (
                  <Ionicons name="checkmark" size={24} color={ink} />
                ) : (
                  <Text style={[styles.num, { color: ink }]}>{e.num}</Text>
                )}
              </View>
            </View>
            <View style={styles.track}>
              <View style={[styles.bar, { width: `${((e.total - e.left) / e.total) * 100}%` }]} />
            </View>
          </Pressable>
        );
      })}
    </ScrollView>
  );
}

const styles = StyleSheet.create({
  row: { paddingHorizontal: 16, paddingTop: 16, paddingBottom: 10, gap: GAP },
  item: { alignItems: 'center', gap: 7 },
  lift: { width: SW + 4, height: SW + 4, paddingTop: 2, paddingLeft: 2 },
  liftOn: { paddingTop: 0, paddingLeft: 0 },
  liftShadow: { position: 'absolute', left: 4, top: 4, width: SW, height: SW, borderRadius: SW / 2, backgroundColor: colors.ink },
  swatch: {
    width: SW,
    height: SW,
    borderRadius: SW / 2,
    borderWidth: BORDER,
    borderColor: colors.ink,
    alignItems: 'center',
    justifyContent: 'center',
  },
  swatchDone: { opacity: 0.5 },
  num: { fontFamily: fonts.display, fontSize: 18 },
  track: { width: SW - 8, height: 8, borderRadius: 4, borderWidth: 1.5, borderColor: colors.ink, backgroundColor: colors.surface, overflow: 'hidden' },
  bar: { height: '100%', backgroundColor: colors.ink },
});
