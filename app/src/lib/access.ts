import AsyncStorage from '@react-native-async-storage/async-storage';
import { useFocusEffect } from 'expo-router';
import { useCallback, useState } from 'react';

// Accès à vie. MVP non publié : l'achat est SIMULÉ (aucun paiement), il ne fait que
// mémoriser le déblocage sur le téléphone. À remplacer par un vrai achat intégré
// (expo-iap / react-native-iap) avant toute publication.
const KEY = 'pinch:lifetime';

export async function isUnlocked(): Promise<boolean> {
  try {
    return (await AsyncStorage.getItem(KEY)) === '1';
  } catch {
    return false;
  }
}

export async function setUnlocked(on: boolean): Promise<void> {
  try {
    if (on) await AsyncStorage.setItem(KEY, '1');
    else await AsyncStorage.removeItem(KEY);
  } catch {
    // Pas bloquant.
  }
}

/** L'état d'accès à vie, relu à chaque retour sur l'écran. */
export function useUnlocked(): boolean {
  const [on, setOn] = useState(false);
  useFocusEffect(
    useCallback(() => {
      let alive = true;
      isUnlocked().then((v) => alive && setOn(v));
      return () => {
        alive = false;
      };
    }, []),
  );
  return on;
}
