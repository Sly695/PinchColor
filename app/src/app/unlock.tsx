import Ionicons from '@expo/vector-icons/Ionicons';
import * as Haptics from 'expo-haptics';
import { router, useLocalSearchParams } from 'expo-router';
import { useState } from 'react';
import { Pressable, ScrollView, StyleSheet, Text, View } from 'react-native';
import { useSafeAreaInsets } from 'react-native-safe-area-context';
import { ArtworkView } from '../components/ArtworkView';
import { BoldBox, BoldButton, Doodle, OutlineText, Sticker } from '../components/ui';
import { CATALOG, getArtwork, LIFETIME_PRICE } from '../data/catalog';
import { setUnlocked } from '../lib/access';
import { BORDER, colors, fonts, pastel, radius } from '../theme';

type IconName = React.ComponentProps<typeof Ionicons>['name'];

/**
 * Accès à vie. MVP non publié : l'achat est SIMULÉ et l'écran le dit.
 * Avant publication : brancher un vrai achat intégré (et le bouton « Restaurer »).
 */
export default function UnlockScreen() {
  const { from } = useLocalSearchParams<{ from?: string }>();
  const insets = useSafeAreaInsets();
  const [done, setDone] = useState(false);
  const artwork = from ? getArtwork(from) : undefined;
  const detailCount = CATALOG.filter((a) => a.detail).length;

  const buy = async () => {
    await setUnlocked(true);
    Haptics.notificationAsync(Haptics.NotificationFeedbackType.Success);
    setDone(true);
  };

  return (
    <ScrollView contentContainerStyle={[styles.container, { paddingTop: 20, paddingBottom: insets.bottom + 24 }]}>
      <Pressable style={styles.close} onPress={() => router.back()} hitSlop={10} accessibilityLabel="Fermer">
        <Ionicons name="close" size={22} color={colors.ink} />
      </Pressable>

      {artwork?.detail && (
        <View>
          <Doodle name="sparkles" size={24} rotate={-12} style={{ position: 'absolute', left: -28, top: -6 }} />
          <Doodle name="heart" size={18} rotate={14} color={colors.accent} style={{ position: 'absolute', right: -24, top: 20 }} />
          <BoldBox color={pastel.lavender} innerStyle={styles.preview}>
            <View style={styles.previewMat}>
              <ArtworkView data={artwork.detail} lineart={artwork.detailLineart} size={160} reference />
            </View>
          </BoldBox>
        </View>
      )}

      <Sticker label="Accès à vie" color={pastel.butter} tilt={-3} style={{ alignSelf: 'center', marginTop: 4 }} />
      <OutlineText size={34} fill={pastel.peach}>Tout PinchColor</OutlineText>
      <Text style={styles.subtitle}>pour toujours, en une seule fois</Text>

      <View style={styles.points}>
        <Point icon="images" color={pastel.sky} text={`Tout le catalogue : ${CATALOG.length} œuvres, et toutes celles à venir`} />
        <Point icon="layers" color={pastel.mint} text={`Les versions détaillées (${detailCount}) : 3 à 4 fois plus de cases, pour un vrai défi le soir`} />
        <Point icon="shield-checkmark" color={pastel.pink} text="Jamais de pub, jamais d’abonnement. C’est écrit." />
        <Point icon="gift" color={pastel.butter} text="Le coloriage du jour reste gratuit pour tout le monde" />
      </View>

      {done ? (
        <View style={styles.doneBox}>
          <OutlineText size={28} fill={pastel.mint}>C’est débloqué !</OutlineText>
          <BoldButton
            label={artwork ? 'Colorier maintenant' : 'Revenir au catalogue'}
            icon="arrow-forward"
            style={{ alignSelf: 'stretch' }}
            onPress={() => (artwork ? router.replace(`/color/${artwork.id}${artwork.detail ? '?v=detail' : ''}`) : router.back())}
          />
        </View>
      ) : (
        <>
          <BoldButton label={`Débloquer pour ${LIFETIME_PRICE}`} sub="une seule fois" onPress={buy} style={{ alignSelf: 'stretch', marginTop: 6 }} />
          <Text style={styles.demo}>Version de démonstration : aucun paiement n’est effectué.</Text>
        </>
      )}
    </ScrollView>
  );
}

function Point({ icon, color, text }: { icon: IconName; color: string; text: string }) {
  return (
    <View style={styles.point}>
      <View style={[styles.pointIcon, { backgroundColor: color }]}>
        <Ionicons name={icon} size={18} color={colors.ink} />
      </View>
      <Text style={styles.pointText}>{text}</Text>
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
  preview: { padding: 14 },
  previewMat: { padding: 6, backgroundColor: colors.surface, borderRadius: 6, borderWidth: 2, borderColor: colors.ink },
  subtitle: { fontFamily: fonts.bodyMedium, fontSize: 16, color: colors.muted, marginTop: -10 },
  points: { alignSelf: 'stretch', gap: 12, marginTop: 8 },
  point: { flexDirection: 'row', alignItems: 'center', gap: 12 },
  pointIcon: {
    width: 40,
    height: 40,
    borderRadius: 20,
    borderWidth: BORDER,
    borderColor: colors.ink,
    alignItems: 'center',
    justifyContent: 'center',
  },
  pointText: { flex: 1, fontFamily: fonts.body, fontSize: 15, color: colors.ink, lineHeight: 20 },
  demo: { fontFamily: fonts.body, fontSize: 12, color: colors.muted, textAlign: 'center' },
  doneBox: { alignSelf: 'stretch', alignItems: 'center', gap: 10, marginTop: 8, borderRadius: radius.lg },
});
