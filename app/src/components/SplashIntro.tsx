import * as SplashScreen from 'expo-splash-screen';
import { useEffect, useState } from 'react';
import { Image, Pressable, StyleSheet, useWindowDimensions } from 'react-native';
import Animated, {
  Easing,
  useAnimatedStyle,
  useSharedValue,
  withDelay,
  withTiming,
} from 'react-native-reanimated';
import { scheduleOnRN } from 'react-native-worklets';

// Le splash natif (logo sur fond papier) reste affiché jusqu'à ce que le collage
// soit chargé : pas de flash blanc entre les deux.
SplashScreen.preventAutoHideAsync().catch(() => {});

const COLLAGE = require('../../assets/splash/collage.jpg');
const SHOW_MS = 1600; // durée d'affichage du collage
const FADE_MS = 450;

/**
 * Écran de démarrage plein écran : cartes « bold & easy » de nos œuvres en cours
 * de coloriage (générées par scripts/make_splash.py), avec « PinchColor » au centre.
 * Il zoome doucement puis s'efface. Un tap le passe.
 */
export function SplashIntro() {
  const [done, setDone] = useState(false);
  // taille explicite : sur iOS, absoluteFill seul laissait l'image à sa taille en pixels (×3)
  const { width, height } = useWindowDimensions();
  const opacity = useSharedValue(1);
  const scale = useSharedValue(1.03);

  const finish = () => {
    opacity.value = withTiming(0, { duration: FADE_MS }, (ok) => {
      if (ok) scheduleOnRN(setDone, true);
    });
  };

  const onLoad = () => {
    SplashScreen.hideAsync().catch(() => {});
    scale.value = withTiming(1, { duration: SHOW_MS + FADE_MS, easing: Easing.out(Easing.cubic) });
    opacity.value = withDelay(SHOW_MS, withTiming(0, { duration: FADE_MS }, (ok) => {
      if (ok) scheduleOnRN(setDone, true);
    }));
  };

  // Filet de sécurité : si l'image ne se charge pas, on ne bloque pas l'app.
  useEffect(() => {
    const t = setTimeout(() => {
      SplashScreen.hideAsync().catch(() => {});
      setDone(true);
    }, 5000);
    return () => clearTimeout(t);
  }, []);

  const style = useAnimatedStyle(() => ({
    opacity: opacity.value,
    transform: [{ scale: scale.value }],
  }));

  if (done) return null;
  return (
    <Animated.View style={[StyleSheet.absoluteFill, styles.root, style]}>
      <Pressable style={StyleSheet.absoluteFill} onPress={finish} accessibilityLabel="Passer l'introduction">
        <Image source={COLLAGE} style={{ width, height }} resizeMode="contain" onLoad={onLoad} />
      </Pressable>
    </Animated.View>
  );
}

const styles = StyleSheet.create({
  // même pêche que le fond de collage.jpg : l'image entière reste visible (« contain »)
  // sur tout format d'écran, les bandes autour se confondent avec elle
  root: { backgroundColor: '#FFDECE', zIndex: 100 },
});
