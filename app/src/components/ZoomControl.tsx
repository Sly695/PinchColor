import { useState } from 'react';
import { Pressable, StyleSheet, Text, View } from 'react-native';
import { GestureDetector, usePanGesture } from 'react-native-gesture-handler';
import Animated, { useAnimatedReaction, useAnimatedStyle, type SharedValue } from 'react-native-reanimated';
import { scheduleOnRN } from 'react-native-worklets';
import { BORDER, colors, fonts, pastel, radius } from '../theme';

const TRACK = 150; // hauteur de la réglette
const THUMB = 22;

// Paliers des boutons + / − (en %).
const STEPS = [25, 35, 50, 75, 100, 150, 200, 300, 400, 600, 800, 1000, 1200, 1600];

type Props = {
  /** Zoom courant, 1 = dessin entier à l'écran (100 %). */
  zoom: SharedValue<number>;
  min: number;
  max: number;
  /** Zoom vers `z` autour du centre de l'écran (appelable depuis un worklet). */
  zoomTo: (z: number, animated: boolean) => void;
  onRecenter: () => void;
  /** La commande est utilisée : elle reste visible (appelable depuis un worklet). */
  onActive: () => void;
  /** Fin d'utilisation : elle disparaîtra après un délai (appelable depuis un worklet). */
  onIdle: () => void;
};

/**
 * Commande de zoom verticale : + / réglette / − / pourcentage / recentrer.
 * La réglette est logarithmique : autant de course de 50 à 100 % que de 600 à 1200 %.
 */
export function ZoomControl({ zoom, min, max, zoomTo, onRecenter, onActive, onIdle }: Props) {
  const [pct, setPct] = useState(100);
  const logRange = Math.log(max / min);

  useAnimatedReaction(
    () => Math.round(zoom.value * 100),
    (v, prev) => {
      if (v !== prev) scheduleOnRN(setPct, v);
    },
  );

  const thumbStyle = useAnimatedStyle(() => {
    const t = Math.log(Math.min(Math.max(zoom.value, min), max) / min) / logRange;
    return { transform: [{ translateY: (1 - t) * TRACK - THUMB / 2 }] };
  });

  const fromY = (y: number) => {
    'worklet';
    const t = 1 - Math.min(Math.max(y / TRACK, 0), 1);
    return min * Math.exp(t * logRange);
  };

  const drag = usePanGesture({
    minDistance: 0,
    onBegin: (e) => {
      'worklet';
      onActive();
      zoomTo(fromY(e.y), true);
    },
    onUpdate: (e) => {
      'worklet';
      zoomTo(fromY(e.y), false);
    },
    onFinalize: () => {
      'worklet';
      onIdle();
    },
  });

  /** Un bouton : garde la commande visible, agit, puis relance le délai avant de la cacher. */
  const press = (action: () => void) => () => {
    onActive();
    action();
    onIdle();
  };

  const step = (dir: 1 | -1) => {
    const cur = zoom.value * 100;
    const next = dir > 0 ? STEPS.find((s) => s > cur + 1) : [...STEPS].reverse().find((s) => s < cur - 1);
    if (next !== undefined) zoomTo(next / 100, true);
  };

  return (
    <View style={styles.box}>
      <Btn label="+" onPress={press(() => step(1))} a11y="Zoomer" />
      <GestureDetector gesture={drag}>
        <View style={styles.trackArea} hitSlop={{ left: 12, right: 12 }}>
          <View style={styles.track} />
          <Animated.View style={[styles.thumb, thumbStyle]} />
        </View>
      </GestureDetector>
      <Btn label="−" onPress={press(() => step(-1))} a11y="Dézoomer" />
      <Text style={styles.pct}>{pct} %</Text>
      <View style={styles.sep} />
      <Btn label="⤢" onPress={press(onRecenter)} a11y="Recentrer le dessin" />
    </View>
  );
}

function Btn({ label, onPress, a11y }: { label: string; onPress: () => void; a11y: string }) {
  return (
    <Pressable
      onPress={onPress}
      hitSlop={6}
      accessibilityLabel={a11y}
      style={({ pressed }) => [styles.btn, pressed && styles.btnPressed]}
    >
      <Text style={styles.btnText}>{label}</Text>
    </Pressable>
  );
}

const styles = StyleSheet.create({
  box: {
    alignItems: 'center',
    backgroundColor: colors.surface,
    borderRadius: radius.pill,
    borderWidth: BORDER,
    borderColor: colors.ink,
    paddingVertical: 6,
    paddingHorizontal: 4,
    gap: 4,
  },
  btn: { width: 40, height: 40, borderRadius: 20, alignItems: 'center', justifyContent: 'center' },
  btnPressed: { backgroundColor: pastel.butter },
  btnText: { fontFamily: fonts.display, fontSize: 22, color: colors.ink, lineHeight: 26 },
  trackArea: { width: 40, height: TRACK, alignItems: 'center' },
  track: { position: 'absolute', top: 0, bottom: 0, width: 6, borderRadius: 3, backgroundColor: colors.line, borderWidth: 1.5, borderColor: colors.ink },
  thumb: {
    position: 'absolute',
    top: 0,
    width: THUMB,
    height: THUMB,
    borderRadius: THUMB / 2,
    backgroundColor: pastel.peach,
    borderWidth: BORDER,
    borderColor: colors.ink,
  },
  pct: { fontFamily: fonts.heading, fontSize: 12, color: colors.ink, fontVariant: ['tabular-nums'], minWidth: 40, textAlign: 'center' },
  sep: { width: 22, height: 2, borderRadius: 1, backgroundColor: colors.ink, marginVertical: 2 },
});
