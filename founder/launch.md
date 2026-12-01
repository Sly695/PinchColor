# Le lancement de Toile

> Tout le pack converge ici. Date cible proposée : **vendredi 15 janvier 2027** (`marketing.md`). Ce n'est pas une date de code, c'est une date d'artiste : **elle glisse si aucune artiste n'est signée d'ici le 15 décembre 2026.**

## 1. Tester avant de dépenser

**Le test** : une **liste de préinscription avec prix**, portée par la première artiste. C'est l'équivalent, pour une app, de la page de précommande.
- Une page web (une seule) avec l'univers de l'artiste : « Son Pack Atelier sort le 15 janvier sur Toile : 10 œuvres + 1 exclusive, **1,99 € la première semaine, puis 2,99 €**. Sois prévenu·e. » Un champ e-mail et un bouton.
- Diffusée **uniquement** par l'artiste (stories, lien en bio), avec le lien tracké `?ref=<artiste>`.
- Durée : **14 jours** (J−14 à J).

**La ligne de succès, écrite avant de lancer** (à ajuster avec toi selon l'audience réelle de l'artiste) :
- **taux de préinscription ≥ 2 % de ses abonnés** qui voient la story ; à défaut de ce chiffre, **≥ 1 % de ses abonnés** ;
- et **≥ 30 % des préinscrits qui achètent** dans les 7 jours de sortie.
- *Exemple* : une artiste avec 10 000 abonnés donne ≥ 100 préinscrits, puis ≥ 30 packs la première semaine.

**À comparer au panel** : le panel v2 donne 40 % d'acheteurs **parmi des fans qui ont déjà cliqué**. Les modèles penchent vers le oui, donc la réalité sera plus basse. **Si les vrais chiffres tombent nettement sous la ligne, on fait confiance aux vrais acheteurs** : retour à `/founder-offer` (la pile) ou `/founder-pricing` (le prix), et pas de deuxième artiste avant d'avoir compris.

**Le test d'ergonomie (condition du board, et condition d'achat de tout le panel v2)** : avant J−14, faire colorier l'œuvre gratuite en mode facile à **5 personnes de la cible**, sur leur propre téléphone. Succès : au moins 4 sur 5 la finissent sans aide et sans râler sur la taille des cases.

## 2. Le compte à rebours (du 26 nov. 2026 au 15 janv. 2027)

Responsable : **toi** pour tout, sauf ce qui est marqué *artiste*. ⛔ = **chemin critique** : un retard décale la date de sortie.

| semaine | argent et légal | produit | artiste et contenu | marque et marketing |
| --- | --- | --- | --- | --- |
| **S1 : 26 nov. – 2 déc.** | choisir le statut (micro-entreprise ?), RDV avec un expert-comptable | corriger les contrastes de l'app (`brand.md`) | ⛔ **liste de 20 illustratrices style animé francophones** (Instagram, TikTok, conventions) ; contacter les 10 premières | réserver les comptes `@toileapp` (Instagram, TikTok) ; vérifier les domaines (`brand.md`) |
| **S2 : 3 – 9 déc.** | demander 2 devis de juriste pour le contrat type de cession de droits | lien profond par artiste (`/artiste/<nom>?ref=`) ; écran d'arrivée par lien | ⛔ appels avec les artistes intéressées ; proposer : 50/50, exclusive, lien tracké, relevé mensuel | page de préinscription (modèle) |
| **S3 : 10 – 16 déc.** | immatriculation ; compte bancaire pro ; inscription aux programmes 15 % d'Apple et de Google | **achats intégrés** (bibliothèque, restauration) ; montant artiste affiché | ⛔ **contrat signé avec l'artiste n°1 avant le 15 déc.** (sinon la date glisse) ; *artiste* : livrer les 11 œuvres + calques de trait | — |
| **S4 : 17 – 23 déc.** | contrat relu et signé | export story ; fonds d'écran HD | conversion + **contrôle qualité** (routine A) ; **mesurer les heures** de production | fiche store (textes, captures) |
| **S5 : 24 – 30 déc.** | politique de confidentialité ; classification d'âge | ⛔ **soumission TestFlight / test interne Play** (marge pour la revue d'Apple) | *artiste* : valide l'aperçu final | **test d'ergonomie avec 5 personnes** |
| **S6 : 31 déc. – 6 janv.** | — | corrections après test ; achats intégrés approuvés sur les deux stores | *artiste* : J−14 (1er janv.) teaser, J−12 timelapse | **début du test : préinscription ouverte** |
| **S7 : 7 – 13 janv.** | — | ⛔ **soumission de la version publique** ; test d'achat sandbox iOS + Android | *artiste* : J−7 lien de préinscription, J−3 l'exclusive floutée | coulisses ; relance des préinscrits à J−1 |
| **S8 : 14 – 15 janv.** | — | vérification finale de la version en ligne | *artiste* : prête pour J | **J : vendredi 15 janvier** |

**Une soirée « amis » avant le public** : le 10 janvier, 10 proches installent la version TestFlight ou de test, colorient l'œuvre gratuite et font un achat sandbox. On corrige ce qui casse.

## 3. Le jour J : vendredi 15 janvier 2027

| heure | qui | quoi |
| --- | --- | --- |
| 08:00 | toi | vérifier que l'app et le pack sont en ligne sur les **deux** stores, le prix de sortie à 1,99 € et le lien tracké fonctionnel (test sur 2 téléphones) |
| 09:00 | toi | e-mail aux préinscrits : « C'est aujourd'hui. Sa première œuvre est gratuite. » |
| 12:00 | *artiste* | story + post de sortie avec le lien (crochet n°4) |
| 12:00 – 20:00 | toi | surveiller : installations, achats, crashs, avis ; répondre à chaque message en moins d'une heure |
| 18:00 | *artiste* | 2e story : elle colorie sa propre œuvre (crochet n°6) |
| 21:00 | toi | relevé du jour : clics, installations, œuvres gratuites finies, achats. Note dans le journal de lancement |

**Si quelque chose casse** (d'après le registre des risques, `ops.md`) :
- **L'achat ne fonctionne pas** sur un store : prévenir l'artiste, mettre en pause sa story de sortie, corriger. Le prix de sortie est prolongé d'autant (et annoncé honnêtement).
- **Une case est impossible** : routine C, correction publiée le jour même si possible.
- **Crash au lancement** : revenir à la version précédente si elle existe ; sinon, correction en urgence et message honnête de l'artiste.
- **Avis négatif** : routine D, réponse en moins de 2 h ce jour-là.

## 4. Les 30 premiers jours

**Ce qu'on suit chaque semaine** (seuils de `marketing.md` §6) :

| chiffre | seuil de changement |
| --- | --- |
| Achats / clics sur le lien de l'artiste | < 2 % |
| Œuvres gratuites finies / installations | < 40 % |
| Packs vendus par jour (seuil de rentabilité du CFO : 1 par jour) | < 1 par jour à J+16 |
| Préinscrits → acheteurs (ligne de succès du test) | < 30 % |

**Les revues**
- **J+7 (vendredi 22 janvier, fin du prix de sortie)** : la ligne de succès est-elle atteinte ? Combien d'acheteurs viennent des préinscrits, combien du lien direct ? Quelles cases ont été signalées ?
- **J+14 (vendredi 29 janvier)** : les ventes à 2,99 € tiennent-elles après la fin du prix de sortie ? Le mode facile est-il fini par au moins 40 % des installations ? Que disent les avis ?
- **J+30 (dimanche 14 février)** :
  - **Packs vendus au total, et coût réel de production en heures** (condition du board).
  - Premier relevé artiste.
  - **Décision** : artiste n°2 (même recette), ou retour à l'offre ou au prix ?
  - Remplacer dans `numbers.json` la rampe estimée par les vrais chiffres, puis relancer `/founder-cfo` et `/founder-plan`.
