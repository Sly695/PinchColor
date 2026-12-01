import { StyleSheet, Text, View } from 'react-native';
import { OutlineText } from '../../components/ui';
import { colors, fonts, pastel } from '../../theme';

/** Onglet Compte : désactivé dans la barre pour l'instant (pas de compte en v1). */
export default function AccountScreen() {
  return (
    <View style={styles.root}>
      <OutlineText size={30} fill={pastel.lavender}>Compte</OutlineText>
      <Text style={styles.text}>Bientôt disponible.</Text>
    </View>
  );
}

const styles = StyleSheet.create({
  root: { flex: 1, alignItems: 'center', justifyContent: 'center', gap: 6, backgroundColor: colors.paper },
  text: { fontFamily: fonts.body, fontSize: 15, color: colors.muted },
});
