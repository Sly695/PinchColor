# Toile

- **Ce que c'est** : une app mobile (iOS + Android) de coloriage par numéros, sans pub, centrée sur des illustrations d'artistes indépendants dans le style animé / manga.
- **Pour qui** : des jeunes adultes francophones (18-35 ans) passionnés d'animé, de manga et d'illustration, qui suivent des artistes sur Instagram / TikTok et cherchent une activité calme sur téléphone. Pas les enfants (classification 12+ visée).
- **Ce qu'elle vend, à quel prix** : l'app et des coloriages gratuits (quotidiens + un catalogue d'œuvres du domaine public CC0) ; des **packs d'artistes à l'unité, environ 2,99 € TTC** le pack (achat intégré, pas d'abonnement en v1), dont **50 % reversés à l'artiste**. Taille d'un pack non fixée (hypothèse de travail : 8 à 12 coloriages).
- **Où et comment** : en ligne, App Store et Google Play, marché francophone d'abord. Acquisition visée via les communautés des artistes eux-mêmes (un lien tracké par artiste), plus le référencement des stores.
- **Budget et contraintes** : fondatrice solo, développeuse full stack, budget non précisé (à considérer comme minimal, autofinancé). Objectif : bêta sur les stores en ~6 semaines. Aucun compte ni paywall avant le premier coloriage terminé.

## Où en est le projet (26 nov. 2026)

- **Prototype d'app fonctionnel** (React Native / Expo + Skia) : catalogue, coloriage au tap avec zoom, palette, 3 niveaux de difficulté par œuvre (ex. 123 / 307 / 527 cases), sauvegarde locale, écran récap (œuvre coloriée vs original, temps, précision, fiche artiste).
- **Pipeline de conversion image → coloriage** validé (Python / OpenCV) : ~20 s par image, contours vectoriels, fusion des petites cases par niveau. Marche bien sur des illustrations claires à trait net (typique du style animé), mal sur les images sombres ou très texturées.
- **Contenu actuel** : 2 estampes de Kuniyoshi (1852) en CC0 de Paris Musées, + 2 démos. **Aucun artiste recruté pour l'instant.**
- Règle de droits non négociable : uniquement des œuvres originales sous contrat avec l'artiste ou du domaine public / CC0. Pas de fan art, pas de personnages sous licence, pas d'images IA imitant une série.

## Concurrents connus de la fondatrice

- Happy Color, Pixel Art (Easybrain) : leaders du coloriage par numéros, financés majoritairement par la publicité.
- Pixquare Colors : pixel art d'artistes, sans pub, achat unique.
- Lake : artistes indépendants, coloriage libre, abonnement.

## Historique

Un premier passage devant un board (avant le prototype) avait donné 4,7/10 avec 3 votes « FUND IF ». Conditions de l'époque : recruter 3 à 5 artistes à la main avant d'automatiser avec engagements de promo ou préventes ; un lien tracké par artiste avec un seuil fixé à l'avance ; calculer le coût de production d'un pack avant de fixer le prix ; résiliation en un tap si un abonnement arrive un jour.

## Contexte complémentaire pour le board

- La fondatrice travaille seule, code elle-même, et veut sortir vite une v1 sur les stores.
- Le modèle de revenus en v1 est un seul produit payant : le pack d'artiste à l'unité. Pas de pub, pas d'abonnement.
- Le partage 50/50 avec l'artiste s'applique a priori sur le revenu net après commission des stores (à confirmer).
- Les stores (Apple, Google) prélèvent une commission sur les achats intégrés ; la TVA s'applique en France.
- Aucune donnée réelle sur la demande n'existe encore : pas de liste d'attente, pas d'artiste engagé, pas de prévente.
- Le marché du coloriage par numéros sur mobile est établi (catégorie installée), mais dominé par des acteurs gratuits avec pub.
