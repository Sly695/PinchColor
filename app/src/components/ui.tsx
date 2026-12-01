import Ionicons from '@expo/vector-icons/Ionicons';
import type { ReactNode } from 'react';
import { Pressable, StyleSheet, Text, View, type StyleProp, type TextStyle, type ViewStyle } from 'react-native';
import { Easing, withDelay, withTiming, type EntryExitAnimationFunction } from 'react-native-reanimated';
import { feelSelect } from '../lib/feel';
import { BORDER, colors, fonts, OFFSET, radius } from '../theme';

// Briques du style « Bold & Easy » : contours d'encre, ombres décalées, lettres contourées.

type IconName = React.ComponentProps<typeof Ionicons>['name'];

/**
 * Boîte à contour d'encre, posée sur une ombre pleine décalée (comme un autocollant).
 * L'ombre est une vraie forme et non une ombre système : même rendu sur iOS et Android.
 */
export function BoldBox({
  children,
  color = colors.surface,
  r = radius.lg,
  offset = OFFSET,
  style,
  innerStyle,
}: {
  children?: ReactNode;
  color?: string;
  r?: number;
  offset?: number;
  style?: StyleProp<ViewStyle>;
  innerStyle?: StyleProp<ViewStyle>;
}) {
  return (
    <View style={[{ marginRight: offset, marginBottom: offset }, style]}>
      <View style={[StyleSheet.absoluteFill, { borderRadius: r, backgroundColor: colors.ink, transform: [{ translateX: offset }, { translateY: offset }] }]} />
      <View style={[{ borderRadius: r, borderWidth: BORDER, borderColor: colors.ink, backgroundColor: color }, innerStyle]}>{children}</View>
    </View>
  );
}

/**
 * Carte ou bouton qui s'enfonce dans son ombre quand on appuie : le retour tactile
 * principal du style (avec une petite vibration).
 */
export function PressBox({
  children,
  onPress,
  color = colors.surface,
  r = radius.lg,
  offset = OFFSET,
  style,
  innerStyle,
  disabled,
  accessibilityLabel,
  haptic = true,
}: {
  children?: ReactNode;
  onPress?: () => void;
  color?: string;
  r?: number;
  offset?: number;
  style?: StyleProp<ViewStyle>;
  innerStyle?: StyleProp<ViewStyle>;
  disabled?: boolean;
  accessibilityLabel?: string;
  haptic?: boolean;
}) {
  return (
    <Pressable
      onPress={() => {
        if (haptic) feelSelect();
        onPress?.();
      }}
      disabled={disabled}
      accessibilityRole="button"
      accessibilityLabel={accessibilityLabel}
      style={[{ marginRight: offset, marginBottom: offset }, disabled && { opacity: 0.5 }, style]}
    >
      {({ pressed }) => (
        <>
          <View style={[StyleSheet.absoluteFill, { borderRadius: r, backgroundColor: colors.ink, transform: [{ translateX: offset }, { translateY: offset }] }]} />
          <View
            style={[
              { borderRadius: r, borderWidth: BORDER, borderColor: colors.ink, backgroundColor: color },
              pressed && { transform: [{ translateX: offset - 1 }, { translateY: offset - 1 }] },
              innerStyle,
            ]}
          >
            {children}
          </View>
        </>
      )}
    </Pressable>
  );
}

/** Bouton pilule : texte en encre sur une couleur vive ou pastel. 48 pt de haut au minimum. */
export function BoldButton({
  label,
  onPress,
  color = colors.accent,
  icon,
  sub,
  small,
  style,
  disabled,
}: {
  label: string;
  onPress: () => void;
  color?: string;
  icon?: IconName;
  sub?: string;
  small?: boolean;
  style?: StyleProp<ViewStyle>;
  disabled?: boolean;
}) {
  return (
    <PressBox
      onPress={onPress}
      color={color}
      r={radius.pill}
      offset={small ? 3 : OFFSET}
      style={style}
      disabled={disabled}
      accessibilityLabel={label}
      innerStyle={[styles.btn, small && styles.btnSmall]}
    >
      <View style={styles.btnRow}>
        <Text style={[styles.btnText, small && { fontSize: 14 }]}>{label}</Text>
        {icon && <Ionicons name={icon} size={small ? 15 : 18} color={colors.ink} />}
      </View>
      {sub && <Text style={styles.btnSub}>{sub}</Text>}
    </PressBox>
  );
}

/**
 * Titre en lettres contourées, comme sur les couvertures : lettres pleines (blanches ou
 * pastel) cernées d'encre, avec une ombre décalée. Réservé aux titres courts.
 */
export function OutlineText({
  children,
  size = 40,
  fill = colors.surface,
  stroke = colors.ink,
  shadowColor = colors.accent,
  style,
}: {
  children: string;
  size?: number;
  fill?: string;
  stroke?: string;
  shadowColor?: string;
  style?: StyleProp<TextStyle>;
}) {
  const w = Math.max(2, Math.round(size / 14)); // épaisseur du contour
  const base: TextStyle = { fontFamily: fonts.display, fontSize: size, lineHeight: size * 1.18, letterSpacing: 0.5 };
  const dirs: [number, number][] = [];
  for (let a = 0; a < 16; a++) dirs.push([Math.cos((a / 16) * Math.PI * 2) * w, Math.sin((a / 16) * Math.PI * 2) * w]);
  return (
    // marge (et non padding) : les calques absolus restent alignés sur le texte du dessus
    <View accessible accessibilityRole="header" accessibilityLabel={children} style={{ margin: w, marginBottom: w * 3.5 }}>
      {/* ombre décalée, elle aussi cernée d'encre */}
      {dirs.map(([dx, dy], i) => (
        <Text key={`s${i}`} numberOfLines={1} style={[base, styles.layer, { color: stroke, transform: [{ translateX: w * 2.2 + dx }, { translateY: w * 2.4 + dy }] }, style]} importantForAccessibility="no">
          {children}
        </Text>
      ))}
      <Text numberOfLines={1} style={[base, styles.layer, { color: shadowColor, transform: [{ translateX: w * 2.2 }, { translateY: w * 2.4 }] }, style]} importantForAccessibility="no">
        {children}
      </Text>
      {/* contour : le texte répété tout autour */}
      {dirs.map(([dx, dy], i) => (
        <Text key={i} numberOfLines={1} style={[base, styles.layer, { color: stroke, transform: [{ translateX: dx }, { translateY: dy }] }, style]} importantForAccessibility="no">
          {children}
        </Text>
      ))}
      <Text numberOfLines={1} style={[base, { color: fill }, style]} importantForAccessibility="no">
        {children}
      </Text>
    </View>
  );
}

/** Pastille autocollant (« Gratuit », « Coloriage du jour »…), légèrement penchée. */
export function Sticker({ label, color = colors.accent, tilt = -4, style }: { label: string; color?: string; tilt?: number; style?: StyleProp<ViewStyle> }) {
  return (
    <View style={[styles.sticker, { backgroundColor: color, transform: [{ rotate: `${tilt}deg` }] }, style]}>
      <Text style={styles.stickerText}>{label}</Text>
    </View>
  );
}

/** Petit dessin décoratif à l'encre (étincelle, cœur, fleur…), purement décoratif. */
export function Doodle({ name, size = 18, rotate = 0, color = colors.ink, style }: { name: IconName; size?: number; rotate?: number; color?: string; style?: StyleProp<ViewStyle> }) {
  return (
    <View style={[{ transform: [{ rotate: `${rotate}deg` }] }, style]} importantForAccessibility="no-hide-descendants" pointerEvents="none">
      <Ionicons name={name} size={size} color={color} />
    </View>
  );
}

/**
 * Entrée d'un bloc : il monte de quelques points, SANS fondu. Les fondus (FadeIn…) partent
 * d'une opacité nulle, et un dessin Skia posé dans une vue transparente peut rester blanc
 * sur Android : à utiliser pour tout bloc qui contient une œuvre (ArtworkView, Canvas).
 */
export function riseIn(delay = 0, duration = 380): EntryExitAnimationFunction {
  return () => {
    'worklet';
    return {
      initialValues: { transform: [{ translateY: 18 }] },
      animations: {
        transform: [{ translateY: withDelay(delay, withTiming(0, { duration, easing: Easing.out(Easing.cubic) })) }],
      },
    };
  };
}

/** Barre de progression à contour. */
export function ProgressBar({ ratio, color = colors.accent, height = 10 }: { ratio: number; color?: string; height?: number }) {
  return (
    <View style={[styles.track, { height, borderRadius: height }]}>
      <View style={{ width: `${Math.max(0, Math.min(1, ratio)) * 100}%`, height: '100%', backgroundColor: color }} />
    </View>
  );
}

const styles = StyleSheet.create({
  btn: { minHeight: 48, paddingHorizontal: 22, paddingVertical: 10, alignItems: 'center', justifyContent: 'center' },
  btnSmall: { minHeight: 40, paddingHorizontal: 16, paddingVertical: 6 },
  btnRow: { flexDirection: 'row', alignItems: 'center', gap: 8 },
  btnText: { fontFamily: fonts.heading, fontSize: 17, color: colors.ink },
  btnSub: { fontFamily: fonts.body, fontSize: 12, color: colors.ink, opacity: 0.75, marginTop: -1 },
  layer: { position: 'absolute', top: 0, left: 0 },
  sticker: {
    alignSelf: 'flex-start',
    borderWidth: BORDER,
    borderColor: colors.ink,
    borderRadius: radius.pill,
    paddingHorizontal: 10,
    paddingVertical: 3,
  },
  stickerText: { fontFamily: fonts.heading, fontSize: 12, color: colors.ink },
  track: { borderWidth: 2, borderColor: colors.ink, backgroundColor: colors.surface, overflow: 'hidden' },
});
