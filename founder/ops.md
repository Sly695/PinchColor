# Les opérations de Toile

> Tiré de `idea.md`, `offer.md` et `numbers.json`. Les prix publics cités sont **à revérifier sur la page officielle** au moment de souscrire (je ne les ai pas rechargés dans cette session ; ils changent). Les règles fiscales, sociales et juridiques varient et évoluent : **chaque point de la section 6 doit être confirmé auprès de l'organisme ou d'un professionnel.** Pas un conseil juridique.

## 1. Le cycle

Toile n'a pas de « journée type » de boutique : elle a **un cycle par pack** et **un cycle par semaine**. 👁 = ce que voit le client.

**Le cycle d'un pack (de la signature à la vente)**
1. Contrat signé avec l'artiste (cession de droits d'exploitation, part, exclusivité, durée).
2. L'artiste livre 11 illustrations (10 + 1 exclusive) **avec le calque de trait séparé** si possible, plus son texte de fiche et sa photo.
3. Conversion par le pipeline (`scripts/paint_hybrid.py`) : ~20 s par image, 3 niveaux.
4. **Contrôle qualité case par case** sur téléphone, en facile, moyen et difficile : cases impossibles, visages, pupilles. Retouche si besoin.
5. Validation de l'artiste sur l'aperçu (« ça ressemble à mon style »).
6. Fiche artiste, fonds d'écran HD, lien tracké.
7. 👁 Publication dans l'app (mise à jour du catalogue) et achat intégré configuré sur les deux stores.
8. 👁 Campagne de sortie (`marketing.md`).

**Le cycle hebdomadaire**
- 👁 Lire et répondre aux avis des stores et aux signalements de cases (garantie 48 h).
- Corriger les cases signalées, puis publier la correction.
- Relever les 3 chiffres de la semaine (`marketing.md` §6).
- Publier les contenus du calendrier.

**Le cycle mensuel**
- Recevoir les versements d'Apple et de Google (environ un mois après la fin du mois de vente).
- **Établir le relevé de chaque artiste** (packs vendus, net, sa part) et le payer.
- Tenir la comptabilité et déclarer le chiffre d'affaires.

## 2. Les fournisseurs et outils

| besoin | fournisseur | prix public / conditions | statut |
| --- | --- | --- | --- |
| Distribution iOS | Apple Developer Program, https://developer.apple.com/programs/ | 99 $/an ; commission 15 % avec le Small Business Program (inscription requise) | dans `numbers.json` |
| Distribution Android | Google Play Console, https://play.google.com/console | 25 $ une fois ; frais de service 15 % sur le premier million | dans `numbers.json` |
| Builds et mises à jour | Expo EAS, https://expo.dev/pricing | offre gratuite avec un nombre de builds limité par mois ; payant au-delà | 0 € en v1, **à vérifier** quand le rythme de mises à jour augmente |
| Achats intégrés (gestion des reçus, restauration) | `expo-iap`/`react-native-iap` (gratuit), ou RevenueCat, https://www.revenuecat.com/pricing | RevenueCat : gratuit sous un seuil de revenu mensuel, puis un pourcentage | **à vérifier** ; la bibliothèque seule suffit en v1 |
| Liens trackés par artiste | liens profonds Expo Router + paramètre `?ref=<artiste>` ; ou un raccourcisseur avec statistiques | 0 € en fait maison | à développer |
| Mesure d'usage (œuvres finies, entonnoir) | PostHog, https://posthog.com/pricing (offre gratuite généreuse) | 0 € en v1 | **à vérifier**, et à déclarer dans la politique de confidentialité |
| Hébergement des packs (si téléchargés plutôt qu'embarqués) | Cloudflare R2, https://developers.cloudflare.com/r2/pricing/ | offre gratuite sur le stockage et sans frais de sortie | 0 € en v1 ; 0,01 €/pack dans `numbers.json` par prudence |
| Page de préinscription + e-mail | une page statique + un outil d'e-mailing avec offre gratuite (Brevo, https://www.brevo.com/fr/pricing/) | 0 à 5 €/mois | dans `numbers.json` |
| Contrat type artiste | avocat ou juriste en propriété intellectuelle | **devis à demander** (300 € estimés) | estimation |

**Coût qui manquait au CFO** : en France, celui qui rémunère un artiste-auteur en droits d'auteur (le « diffuseur ») doit en général verser une **contribution diffuseur** à l'Urssaf (de l'ordre de 1,1 % de la rémunération). Source à confirmer : https://www.artistes-auteurs.urssaf.fr. Sur 1,06 € de part artiste, cela fait environ 0,01 € par pack. Je l'ai ajouté à `numbers.json` ; **le CFO doit être relancé** (impact négligeable).

## 3. Les personnes

Une seule : **toi**. Voici la semaine type.

| bloc | semaine de sortie d'un pack | semaine normale |
| --- | ---: | ---: |
| Recrutement et suivi des artistes (messages, appels, contrats) | 3 h | 4 h |
| Production d'un pack (conversion, contrôle qualité de 11 œuvres × 3 niveaux, retouches) | **à mesurer** (estimation : 6 à 10 h) | — |
| Développement de l'app | 10 h | 15 h |
| Support, avis, corrections de cases | 2 h | 1 h |
| Contenus et campagne | 4 h | 2 h |
| Administration (relevés artistes, compta) | 1 h | 1 h (mensuel) |

**Le premier mois** : pas de salaire (hypothèse du CFO). Le vrai coût est ton temps : le seuil pour te verser 1 500 €/mois est d'environ 48 packs par jour (`cfo.md`). **Mesure les heures du premier pack** : c'est le « coût de production d'un pack » que demande le board.

## 4. Les routines

**A. Contrôle qualité d'une œuvre (avant toute publication)**
1. Ouvrir l'œuvre sur un **vrai téléphone** (pas un émulateur), en mode facile.
2. La colorier en entier en suivant la palette. Noter toute case introuvable, trop petite ou absurde.
3. Vérifier les visages (yeux, bouche), les mains, les petites taches noires.
4. Répéter un balayage rapide en moyen et en difficile.
5. Corriger : retoucher le calque de trait, ajuster les seuils ou fusionner les cases. Relancer le pipeline.
6. Montrer l'aperçu final à l'artiste. Publier seulement après son « ok ».

**B. Sortie d'un pack**
1. J−14 : les 11 œuvres sont validées par l'artiste.
2. J−7 : achats intégrés créés et approuvés sur les **deux** stores (prévoir les délais de revue d'Apple).
3. J−3 : test d'achat réel en environnement de test (sandbox) sur iOS et Android, avec la restauration d'achat.
4. J : publication, lien tracké envoyé à l'artiste, campagne lancée.
5. J+7 : fin du prix de sortie (modifier le prix sur les deux stores à l'heure dite).

**C. Signalement d'une case (garantie 48 h)**
1. Accuser réception dans les 24 h : « Merci, c'est noté. »
2. Reproduire le problème sur téléphone.
3. Corriger l'œuvre (routine A, étapes 5 et 6), puis publier la mise à jour.
4. Répondre : « C'est corrigé, merci. » Ajouter le cas aux règles du pipeline s'il peut se reproduire.

**D. Plainte (avis négatif)**
1. Répondre publiquement en moins de 48 h, sans formule toute faite, en nommant le problème.
2. Si c'est un bug : routine C. Si c'est une demande (par exemple des personnages sous licence) : expliquer la règle de droits en une phrase.
3. Ne jamais proposer de compensation contre la modification de l'avis.

**E. Relevé mensuel des artistes**
1. Exporter les ventes par pack depuis App Store Connect et la Play Console.
2. Pour chaque artiste : packs × net reçu × 50 %.
3. Envoyer le relevé, payer par virement et garder la preuve. Vérifier les obligations Urssaf artistes-auteurs (déclaration, contribution diffuseur).

## 5. Le plus petit outillage

Expo et EAS (app), Apple et Google (paiement, distribution), une bibliothèque d'achats intégrés, PostHog (mesure), une page statique et Brevo (préinscription), un tableur (relevés artistes, suivi des liens), un compte bancaire professionnel. **Pas de point de vente, pas de stock, pas de planning d'équipe** : ce n'est pas nécessaire.

## 6. Démarches, statut, assurances (à confirmer chacune)

- [ ] **Statut** : micro-entreprise ou société. Immatriculation via le guichet unique : https://formalites.entreprises.gouv.fr
- [ ] **TVA sur les ventes via les stores** : comprendre qui facture le client final (Apple et Google agissent comme intermédiaires et reversent un net) et ce que tu déclares. Voir https://www.impots.gouv.fr et **un expert-comptable**.
- [ ] **Rémunération des artistes en droits d'auteur** : déclaration et contribution diffuseur, https://www.artistes-auteurs.urssaf.fr
- [ ] **Contrat de cession de droits d'auteur** : il doit lister chaque droit cédé, son étendue, sa destination, son lieu et sa durée (Code de la propriété intellectuelle, article L131-3, https://www.legifrance.gouv.fr). À faire relire par un juriste.
- [ ] **Données personnelles (RGPD)** : politique de confidentialité, registre des traitements, consentement pour la mesure d'usage. Voir https://www.cnil.fr
- [ ] **Règles des stores** : classification d'âge (12+ visé), politique de confidentialité obligatoire, règles sur les achats intégrés. https://developer.apple.com/app-store/review/guidelines/ et https://play.google.com/about/developer-content-policy/
- [ ] **Assurance responsabilité civile professionnelle** : utile si tu signes des contrats avec des artistes. Devis à demander.
- [ ] **Marque** : dépôt INPI ou EUIPO après vérification (`brand.md`).

## 7. Le registre des risques

| # | risque | probabilité | gravité | le plan |
| --- | --- | --- | --- | --- |
| 1 | **Aucune artiste ne signe** avant la date visée | haute | critique | commencer le recrutement **cette semaine** ; viser 10 contacts pour 3 signatures ; offrir l'exclusive et le lien tracké comme preuve de sérieux |
| 2 | L'artiste ne fait pas la promo promise (le panel tombe à 0 % sans elle) | moyenne | critique | engagement de promotion **écrit au contrat** (nombre de stories et de posts, dates) |
| 3 | Un modèle payant a des cases ratées | moyenne | haute | routine A sur chaque œuvre ; calque de trait demandé à l'artiste ; garantie 48 h |
| 4 | Rejet de l'app ou de l'achat intégré par Apple | moyenne | haute | soumettre une version de test 3 semaines avant la date de sortie ; lire les règles d'achat intégré avant de coder |
| 5 | Mauvaise ergonomie en mode facile sur petit écran (condition d'achat de tout le panel v2) | moyenne | haute | test avec 5 personnes de la cible (condition du board) avant la première sortie |
| 6 | Un avis négatif tôt, avec peu d'avis au total | moyenne | moyenne | routine D ; demander un avis seulement après une œuvre finie (le moment heureux) |
| 7 | Un concurrent (Pixquare, Happy Color) lance des packs d'artistes « animé » | basse à moyenne | haute | l'exclusivité de 12 mois au contrat des premières artistes ; la vitesse sur le marché francophone |
| 8 | Une artiste publie une image qui n'est pas d'elle (fan art, IA, droits de tiers) | basse | critique | clause de garantie au contrat ; vérification à la main (règle de droits du projet) |
| 9 | Retard de paiement des stores, trésorerie à zéro le premier mois | haute | basse | prévu : 473 € de trésorerie (`cfo.md`) ; les artistes sont payées après réception des fonds, écrit au contrat |
| 10 | Épuisement de la fondatrice (dev + recrutement + production + support, seule) | moyenne | haute | une seule artiste à la fois en v1 ; mesurer les heures par pack ; couper tout ce qui n'est pas dans le parcours v1 (condition du board) |
