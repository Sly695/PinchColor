import Ionicons from '@expo/vector-icons/Ionicons';
import { Tabs } from 'expo-router';
import { useEffect } from 'react';
import { StyleSheet, Text, View } from 'react-native';
import Animated, { Easing, useAnimatedStyle, useSharedValue, withSpring, withTiming } from 'react-native-reanimated';
import { BORDER, colors, fonts, pastel, radius } from '../../theme';

type IconName = React.ComponentProps<typeof Ionicons>['name'];

/**
 * Icône d'onglet. L'onglet actif est posé dans une bulle pastel cernée d'encre qui
 * « se détache » : elle jaillit avec un rebond, se soulève et laisse apparaître son ombre
 * d'encre décalée, comme un autocollant qu'on décolle. L'onglet quitté voit sa bulle se
 * rétracter et se recoller à plat.
 */
function TabIcon({ name, focused, bubble }: { name: IconName; focused: boolean; bubble: string }) {
  const t = useSharedValue(focused ? 1 : 0);
  useEffect(() => {
    t.value = focused
      ? withSpring(1, { damping: 11, stiffness: 220, mass: 0.7 }) // rebond : la bulle jaillit
      : withTiming(0, { duration: 160, easing: Easing.in(Easing.quad) }); // rétractation rapide
  }, [focused, t]);

  // la bulle grandit depuis l'icône (largeur + échelle), en se soulevant
  const bubbleStyle = useAnimatedStyle(() => ({
    opacity: Math.min(1, t.value * 1.6),
    transform: [
      { translateX: -LIFT * t.value },
      { translateY: -LIFT * t.value },
      { scaleX: 0.35 + 0.65 * t.value },
      { scaleY: 0.55 + 0.45 * t.value },
    ],
  }));
  // l'ombre reste collée à la barre : elle apparaît à mesure que la bulle se décolle
  const shadowStyle = useAnimatedStyle(() => ({
    opacity: Math.min(1, t.value * 1.6),
    transform: [{ scaleX: 0.35 + 0.65 * t.value }, { scaleY: 0.55 + 0.45 * t.value }],
  }));
  // l'icône suit la bulle et fait un petit saut au moment où elle se détache
  const iconStyle = useAnimatedStyle(() => ({
    transform: [
      { translateX: -LIFT * t.value },
      { translateY: -LIFT * t.value },
      { scale: 1 + 0.08 * Math.sin(Math.min(1, t.value) * Math.PI) },
    ],
  }));

  return (
    <View style={styles.slot}>
      <Animated.View style={[styles.bubbleShape, styles.bubbleShadow, shadowStyle]} />
      <Animated.View style={[styles.bubbleShape, { backgroundColor: bubble }, bubbleStyle]} />
      <Animated.View style={iconStyle}>
        <Ionicons name={focused ? (name.replace('-outline', '') as IconName) : name} size={22} color={colors.ink} />
      </Animated.View>
    </View>
  );
}

const LIFT = 2.5; // de combien la bulle se soulève (pt), en diagonale vers le haut-gauche

/** Barre de navigation du bas : Catalogue, Ma galerie, Compte (grisé, à venir). */
export default function TabsLayout() {
  return (
    <Tabs
      screenOptions={{
        headerShown: false,
        tabBarActiveTintColor: colors.ink,
        tabBarInactiveTintColor: colors.muted,
        tabBarStyle: {
          backgroundColor: colors.paper,
          borderTopWidth: BORDER,
          borderTopColor: colors.ink,
          height: 72,
          paddingTop: 8,
          elevation: 0,
        },
        tabBarLabelStyle: { fontFamily: fonts.heading, fontSize: 12, marginTop: 2 },
        sceneStyle: { backgroundColor: colors.paper },
      }}
    >
      <Tabs.Screen
        name="index"
        options={{ title: 'Catalogue', tabBarIcon: ({ focused }) => <TabIcon name="grid-outline" focused={focused} bubble={pastel.butter} /> }}
      />
      <Tabs.Screen
        name="mine"
        options={{ title: 'Ma galerie', tabBarIcon: ({ focused }) => <TabIcon name="images-outline" focused={focused} bubble={pastel.pink} /> }}
      />
      <Tabs.Screen
        name="account"
        options={{
          title: 'Compte',
          // Grisé et inactif : le compte arrive après la v1.
          tabBarIcon: () => (
            <View style={styles.bubble}>
              <Ionicons name="person-circle-outline" size={22} color="#B9B0A4" />
              <View style={styles.soon}>
                <Text style={styles.soonText}>bientôt</Text>
              </View>
            </View>
          ),
          tabBarLabelStyle: { fontFamily: fonts.heading, fontSize: 12, marginTop: 2, color: '#9C9388' },
          tabBarAccessibilityLabel: 'Compte, bientôt disponible',
        }}
        listeners={{ tabPress: (e) => e.preventDefault() }}
      />
    </Tabs>
  );
}

const styles = StyleSheet.create({
  slot: { width: 56, height: 34, alignItems: 'center', justifyContent: 'center' },
  bubbleShape: {
    position: 'absolute',
    top: 1,
    left: 2,
    width: 52,
    height: 32,
    borderRadius: radius.pill,
    borderWidth: 2,
    borderColor: colors.ink,
  },
  bubbleShadow: { backgroundColor: colors.ink },
  bubble: {
    width: 52,
    height: 32,
    borderRadius: radius.pill,
    borderWidth: 2,
    borderColor: 'transparent',
    alignItems: 'center',
    justifyContent: 'center',
  },
  soon: {
    position: 'absolute',
    top: -8,
    right: -18,
    backgroundColor: pastel.lavender,
    borderRadius: 6,
    paddingHorizontal: 4,
    borderWidth: 1.5,
    borderColor: colors.ink,
    transform: [{ rotate: '6deg' }],
  },
  soonText: { fontFamily: fonts.heading, fontSize: 9, color: colors.ink },
});
