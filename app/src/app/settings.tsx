import Ionicons from '@expo/vector-icons/Ionicons';
import { router } from 'expo-router';
import { useEffect, useState } from 'react';
import { Pressable, ScrollView, StyleSheet, Text, View } from 'react-native';
import Animated, { useAnimatedStyle, withSpring } from 'react-native-reanimated';
import { useSafeAreaInsets } from 'react-native-safe-area-context';
import { BoldBox, BoldButton, Doodle, OutlineText } from '../components/ui';
import { feelColorDone, feelFill, initFeel, loadFeel, saveFeel, type FeelSettings } from '../lib/feel';
import { BORDER, colors, fonts, pastel, radius } from '../theme';

type IconName = React.ComponentProps<typeof Ionicons>['name'];

/** Réglages de la « sensation feutre » : sons et vibrations (clé `pinch:feel`). */
export default function SettingsScreen() {
  const insets = useSafeAreaInsets();
  const [feel, setFeel] = useState<FeelSettings | null>(null);

  useEffect(() => {
    initFeel();
    loadFeel().then((f) => setFeel({ ...f }));
  }, []);

  const update = (patch: Partial<FeelSettings>) => {
    if (!feel) return;
    const next = { ...feel, ...patch };
    setFeel(next);
    saveFeel(next);
  };

  // un petit essai : une case coloriée au feutre, puis les bulles d'une couleur terminée
  const tryIt = () => {
    feelFill(700, 6, 180);
    setTimeout(feelColorDone, 900);
  };

  return (
    <ScrollView contentContainerStyle={[styles.container, { paddingTop: 20, paddingBottom: insets.bottom + 24 }]}>
      <Pressable style={styles.close} onPress={() => router.back()} hitSlop={10} accessibilityLabel="Fermer">
        <Ionicons name="close" size={22} color={colors.ink} />
      </Pressable>

      <View>
        <Doodle name="musical-notes" size={22} rotate={-12} style={{ position: 'absolute', left: -30, top: 2 }} />
        <Doodle name="sparkles" size={18} rotate={10} color={pastel.butter} style={{ position: 'absolute', right: -26, top: 0 }} />
        <OutlineText size={36} fill={pastel.mint}>Réglages</OutlineText>
      </View>
      <Text style={styles.subtitle}>La sensation feuille et feutre, à ton goût.</Text>

      <BoldBox style={styles.stretch} innerStyle={styles.card}>
        <Row
          icon="volume-medium"
          color={pastel.peach}
          title="Sons"
          text="Le feutre sur le papier, les bulles quand une couleur est finie."
          on={feel?.sound ?? true}
          onToggle={() => update({ sound: !feel?.sound })}
        />
        <View style={styles.sep} />
        <Row
          icon="phone-portrait-outline"
          color={pastel.sky}
          title="Vibrations"
          text="De petites vibrations quand la pointe change de sens."
          on={feel?.haptics ?? true}
          onToggle={() => update({ haptics: !feel?.haptics })}
        />
      </BoldBox>

      <BoldButton label="Essayer" icon="brush" color={pastel.butter} onPress={tryIt} style={{ marginTop: 8 }} />
      <Text style={styles.hint}>Les sons suivent le mode silencieux de ton téléphone.</Text>
    </ScrollView>
  );
}

function Row({
  icon,
  color,
  title,
  text,
  on,
  onToggle,
}: {
  icon: IconName;
  color: string;
  title: string;
  text: string;
  on: boolean;
  onToggle: () => void;
}) {
  return (
    <Pressable
      onPress={onToggle}
      style={styles.row}
      accessibilityRole="switch"
      accessibilityState={{ checked: on }}
      accessibilityLabel={title}
    >
      <View style={[styles.icon, { backgroundColor: color }]}>
        <Ionicons name={icon} size={20} color={colors.ink} />
      </View>
      <View style={{ flex: 1 }}>
        <Text style={styles.rowTitle}>{title}</Text>
        <Text style={styles.rowText}>{text}</Text>
      </View>
      <Toggle on={on} />
    </Pressable>
  );
}

/** Interrupteur « autocollant » : contour d'encre, pastille qui glisse. */
function Toggle({ on }: { on: boolean }) {
  const knob = useAnimatedStyle(() => ({
    transform: [{ translateX: withSpring(on ? 22 : 0, { damping: 14, stiffness: 260 }) }],
  }));
  return (
    <View style={[styles.track, { backgroundColor: on ? pastel.mint : colors.line }]}>
      <Animated.View style={[styles.knob, knob]} />
    </View>
  );
}

const styles = StyleSheet.create({
  container: { paddingHorizontal: 24, alignItems: 'center', gap: 12, backgroundColor: colors.paper, flexGrow: 1 },
  close: {
    alignSelf: 'flex-end',
    width: 44,
    height: 44,
    borderRadius: 22,
    borderWidth: 2,
    borderColor: colors.ink,
    backgroundColor: colors.surface,
    alignItems: 'center',
    justifyContent: 'center',
  },
  subtitle: { fontFamily: fonts.bodyMedium, fontSize: 15, color: colors.muted, textAlign: 'center', marginBottom: 8 },
  stretch: { alignSelf: 'stretch' },
  card: { paddingVertical: 6, paddingHorizontal: 14 },
  row: { flexDirection: 'row', alignItems: 'center', gap: 12, minHeight: 72, paddingVertical: 10 },
  sep: { height: 2, backgroundColor: colors.line, borderRadius: 1 },
  icon: {
    width: 40,
    height: 40,
    borderRadius: 20,
    borderWidth: 2,
    borderColor: colors.ink,
    alignItems: 'center',
    justifyContent: 'center',
  },
  rowTitle: { fontFamily: fonts.heading, fontSize: 17, color: colors.ink },
  rowText: { fontFamily: fonts.body, fontSize: 13, color: colors.muted, lineHeight: 18, marginTop: 1 },
  track: {
    width: 54,
    height: 32,
    borderRadius: radius.pill,
    borderWidth: BORDER,
    borderColor: colors.ink,
    padding: 2,
    justifyContent: 'center',
  },
  knob: {
    width: 23,
    height: 23,
    borderRadius: 12,
    backgroundColor: colors.surface,
    borderWidth: 2,
    borderColor: colors.ink,
  },
  hint: { fontFamily: fonts.body, fontSize: 13, color: colors.muted, textAlign: 'center' },
});
