# Toile · Business plan

**Verdict: Not yet**

- ✓ Each pack earns $1.04 before fixed costs (42% contribution).
- ✓ Year 1 operating profit: $686.
- ✗ 0 of 20 simulated buyers buy (0%, the bar is 25%).

| key number | |
| --- | ---: |
| Price | $2.49 a pack |
| Profit margin at plan | 36% per pack |
| Break-even | 1 packs a day |
| Year 1 operating profit | $686 |
| Startup spend | $473 |
| Cash needed before it pays for itself | $473 |
| Startup money earned back | month 10 |
| Buyer panel | 0 buy · 20 pass |

## The idea

- **Ce que c'est** : une app mobile (iOS + Android) de coloriage par numéros, sans pub, centrée sur des illustrations d'artistes indépendants dans le style animé / manga.
- **Pour qui** : des jeunes adultes francophones (18-35 ans) passionnés d'animé, de manga et d'illustration, qui suivent des artistes sur Instagram / TikTok et cherchent une activité calme sur téléphone. Pas les enfants (classification 12+ visée).
- **Ce qu'elle vend, à quel prix** : l'app et des coloriages gratuits (quotidiens + un catalogue d'œuvres du domaine public CC0) ; des **packs d'artistes à l'unité, environ 2,99 € TTC** le pack (achat intégré, pas d'abonnement en v1), dont **50 % reversés à l'artiste**. Taille d'un pack non fixée (hypothèse de travail : 8 à 12 coloriages).
- **Où et comment** : en ligne, App Store et Google Play, marché francophone d'abord. Acquisition visée via les communautés des artistes eux-mêmes (un lien tracké par artiste), plus le référencement des stores.
- **Budget et contraintes** : fondatrice solo, développeuse full stack, budget non précisé (à considérer comme minimal, autofinancé). Objectif : bêta sur les stores en ~6 semaines. Aucun compte ni paywall avant le premier coloriage terminé.

### Où en est le projet (26 nov. 2026)

- **Prototype d'app fonctionnel** (React Native / Expo + Skia) : catalogue, coloriage au tap avec zoom, palette, 3 niveaux de difficulté par œuvre (ex. 123 / 307 / 527 cases), sauvegarde locale, écran récap (œuvre coloriée vs original, temps, précision, fiche artiste).
- **Pipeline de conversion image → coloriage** validé (Python / OpenCV) : ~20 s par image, contours vectoriels, fusion des petites cases par niveau. Marche bien sur des illustrations claires à trait net (typique du style animé), mal sur les images sombres ou très texturées.
- **Contenu actuel** : 2 estampes de Kuniyoshi (1852) en CC0 de Paris Musées, + 2 démos. **Aucun artiste recruté pour l'instant.**
- Règle de droits non négociable : uniquement des œuvres originales sous contrat avec l'artiste ou du domaine public / CC0. Pas de fan art, pas de personnages sous licence, pas d'images IA imitant une série.

### Concurrents connus de la fondatrice

- Happy Color, Pixel Art (Easybrain) : leaders du coloriage par numéros, financés majoritairement par la publicité.
- Pixquare Colors : pixel art d'artistes, sans pub, achat unique.
- Lake : artistes indépendants, coloriage libre, abonnement.

### Historique

Un premier passage devant un board (avant le prototype) avait donné 4,7/10 avec 3 votes « FUND IF ». Conditions de l'époque : recruter 3 à 5 artistes à la main avant d'automatiser avec engagements de promo ou préventes ; un lien tracké par artiste avec un seuil fixé à l'avance ; calculer le coût de production d'un pack avant de fixer le prix ; résiliation en un tap si un abonnement arrive un jour.

## Summary

**Toile** est une app mobile de coloriage par numéros, sans pub, où l'on colorie les illustrations d'artistes indépendantes du style animé, achetées pack par pack, et où chaque pack paie l'artiste. Elle s'adresse aux jeunes adultes francophones fans d'illustration, et d'abord à celles et ceux qui suivent déjà une illustratrice sur Instagram ou TikTok.

### Le verdict : **Not yet** (pas encore)

Il est calculé par `compile.py`, pas écrit à la main.

| contrôle | résultat |
| --- | --- |
| Chaque pack rapporte avant coûts fixes | ✅ **1,04 €** par pack à 2,99 € TTC (42 % du HT) |
| L'année 1 fait un bénéfice d'exploitation | ✅ **686 €** (sur 2 017 € de ventes), avec un seuil de rentabilité à **1 pack par jour** |
| Assez d'acheteurs simulés achètent (seuil 25 %) | ❌ **0 sur 20** avec le pitch d'origine |

**Ce qui doit changer, et quel skill le change** : l'offre seule ne suffit pas, il faut **le canal**. Avec le « Pack Atelier » présenté par une illustratrice que l'acheteur suit déjà, les **mêmes 20 acheteurs** passent à **8 sur 20 (40 %)**, et le verdict passerait à « Profitable ». Mais ce scénario n'existe pas encore : **aucune artiste n'est signée**. C'est `/founder-launch` qui le transforme en preuve réelle (préinscription portée par une vraie artiste), puis il faudra relancer `/founder-plan` avec de vrais chiffres.

**Ne pas lire « Profitable » trop vite**, même plus tard :
- le bénéfice tient parce que **les coûts fixes sont de 13 €/mois et que tu n'es pas payée** ;
- pour te verser 1 500 €/mois, il faut **~48 packs par jour** (16 fois le plan) ;
- le plan de 3 packs par jour est une **estimation sans donnée**.

### Ce que le board et le panel disent ensemble

- **D'accord** : sans artistes, il n'y a ni produit, ni canal, ni défense.
  - Les trois membres du board en font la condition n°1. Vote : 2 FUND IF, 1 PASS, 4,0/10.
  - Le panel le confirme en chiffres : 0 % d'acheteurs sans artiste connue, et **88 % chez les fans d'une artiste** qui fait sa propre promo.
- **D'accord aussi** : le prix n'est pas le blocage. 2,99 € est dans la fourchette acceptable (1,00 à 3,98 €) ; la lentille Offre veut même tester plus haut.
- **Désaccord** : le membre Monopole vote PASS. Pour lui, il n'y a aucun avantage durable et le « secret » manque. Le panel répond partiellement : le secret serait **la relation directe avec les artistes et leur communauté**, mais elle reste à construire.
- **Ce que le panel ajoute** : **toutes** les personnes qui achètent posent la même condition, *« seulement si l'œuvre gratuite se colorie bien sur mon téléphone »*. L'ergonomie du mode facile est la porte du revenu.

### Le plus gros risque, et la réponse

**Aucune artiste ne signe, ou elle ne fait pas la promo promise.** Le panel retombe alors à 0 %.

La réponse :
- commencer **cette semaine** le recrutement (20 noms, 10 contacts, objectif 3 signatures) ;
- écrire l'**engagement de promotion dans le contrat** ;
- **la date de lancement (15 janvier 2027) dépend de la signature avant le 15 décembre**, pas du code.

### Ce qu'il faut pour démarrer

- **473 €** de trésorerie (comptes développeur, test de lancement, contrat type relu par un juriste).
- **Le premier test réel** : une préinscription au prix affiché, portée par une artiste, pendant 14 jours. Ligne de succès écrite à l'avance : ≥ 1 à 2 % de ses abonnés, et ≥ 30 % des préinscrits qui achètent.

### La seule chose à faire cette semaine

**Dresser la liste de 20 illustratrices style animé francophones et en contacter 10.** Le reste (le code, la marque, la campagne) attend une signature.

---

*Le panel est fait d'acheteurs simulés, et tous les chiffres sont des projections : seuls de vrais clients et de vrais devis les confirment. Ce document n'est pas un conseil financier, juridique ou fiscal.*

## What the board said

> Les trois membres appliquent chacun un cadre publié (lentilles Offre, Monopole, Produit). Ils ne sont pas les auteurs de ces cadres et ne parlent pas en leur nom. Mémos complets dans `founder/board/`.

### 1. Le vote

**2 FUND IF, 1 PASS. Score moyen : 4,0 / 10.**

| Lentille | Score | Vote |
| --- | --- | --- |
| Offre | 4 | FUND IF |
| Monopole | 3 | PASS |
| Produit | 5 | FUND IF |

Le premier board, avant le prototype, avait donné 4,7/10 et 3 FUND IF. **Le score baisse alors que le produit avance.** La raison : le prototype a rendu visible ce qui manque. Le board ne juge plus une idée, il juge un produit sans artistes ni preuve de demande.

### 2. Les risques soulevés par plusieurs membres (à traiter en premier)

1. **Aucun artiste n'est recruté**, alors que tout repose sur eux : les trois membres le soulèvent.
   - Offre : c'est l'unique canal pour atteindre le marché.
   - Monopole : la distribution n'existe que sur le papier, et c'est la seule source de durabilité possible.
   - Produit : les cinq premières minutes contredisent la promesse (des estampes de 1852, pas d'animé, pas d'artiste à suivre).
2. **L'économie d'un pack n'est pas calculée**, alors que le premier board l'exigeait déjà : les trois membres. Net par pack après TVA, commission des stores et 50 % artiste, comparé au coût de production (retouche, contrôle qualité).
3. **La demande est inconnue** (Offre, Monopole) : la volonté de payer des 18-35 ans pour un pack face au gratuit avec pub, le taux de conversion des fans d'un artiste, la taille du segment.
4. **La copie facile ou la concurrence par le prix** (Offre, Monopole) : « sans pub » et « à l'unité » sont des choix de prix, pas des barrières, et Pixquare et Lake occupent déjà des positions voisines.

### Les désaccords (gardés tels quels)

- **Monopole vote PASS, Produit vote FUND IF**, à partir des mêmes faits. Le membre Monopole ne voit aucun avantage durable aujourd'hui et demande « le secret ». Le membre Produit voit une promesse claire et un premier parcours bien pensé, et estime que le risque est d'exécution, pas de nature.
- **Le pipeline** : avantage maison pour Produit, simple amélioration incrémentale pour Monopole. Pour Produit, sa fiabilité inégale est même un risque, car un modèle raté dans un pack payant casse la confiance.
- **Le prix** : Offre veut tester **plus haut** (4,99 €, avec une pile de bonus). Les autres membres ne remettent pas 2,99 € en cause.

### 3. Les conditions, fusionnées (checklist pour la suite)

**Artistes et distribution**
- [ ] **3 artistes du style animé sous contrat**, dont au moins un en **exclusivité de 12 mois**, avec audience cumulée connue et engagement de promo écrit (Monopole, Offre, Produit).
- [ ] **Un pack complet d'un vrai artiste dans l'app avant la bêta**, avec un lien tracké qui ouvre directement sur ses œuvres (Produit).
- [ ] **Un seuil de conversion par lien tracké**, fixé avant le lancement, puis atteint (Offre, Monopole). → `/founder-launch`

**Argent**
- [ ] **L'économie unitaire écrite** : net par pack après TVA, commission et part artiste, comparé au coût de production. Le partage 50/50 doit être viable pour les deux parties (les trois membres). → `/founder-cfo`
- [ ] **Tester le prix vers le haut** : 2,99 € contre 4,99 € (Offre). → `/founder-pricing`

**Offre**
- [ ] **Un pack nommé avec une vraie pile** : au moins deux bonus quasi gratuits (fond d'écran HD, coloriage exclusif), une garantie simple et une rareté réelle décidée avec l'artiste (Offre). → `/founder-offer`

**Produit**
- [ ] **Un contrôle qualité zéro défaut** sur chaque modèle payant : revue manuelle, et calque de trait fourni par l'artiste (Produit).
- [ ] **Un seul parcours en v1** : arriver par l'artiste, colorier gratuitement, voir sa fiche, acheter son pack. Le reste est reporté (Produit).
- [ ] **Un test d'ergonomie avec 5 personnes de la cible** sur le niveau le plus dense, sur téléphone (Produit).

**Stratégie**
- [ ] **Une carte concurrentielle** montrant que personne ne tient déjà la niche « animé original, sans pub » (Monopole). → `/founder-competitors`
- [ ] **Une réponse à la question du « secret »** : ce que Toile sait que les autres ignorent (Monopole).

### 4. La version la plus forte que le board entrevoit

Le board ne voit pas Toile comme « une app de coloriage sans pub », une catégorie où elle se bat sur le prix contre du gratuit. Il la voit comme **la boutique d'artistes dont on colorie les œuvres**. Chaque artiste du style animé y apporte sa communauté via un lien qui ouvre sur *son* univers. La fan colorie gratuitement une première œuvre, découvre la fiche de l'artiste, puis achète son pack nommé, en édition datée, avec des bonus. L'achat devient un geste de soutien envers quelqu'un qu'elle suit déjà, pas un déblocage de contenu. Le catalogue CC0 et le pipeline sont des outils internes, pas l'argument de vente. Dans cette version, l'actif durable est le **réseau d'artistes sous contrat**, pas le code, et la priorité de la fondatrice passe du développement au **recrutement de 3 artistes**. C'est une réorientation par rapport au pitch : moins « app », plus « plateforme de créateurs ».

## The competition

Méthode : fiches App Store publiques (FR quand elles existent, sinon US), pages produit de libraires, recherches web. Toutes les notes et tous les nombres d'avis viennent des fiches citées. Certaines sources n'étaient **pas accessibles** :
- Reddit : refusé à notre outil de recherche, donc **aucun fil Reddit n'a été lu** ;
- Etsy : erreur 403 ;
- la fiche FR de Pixquare : erreur 429 ;
- la fiche FR d'Anime Paint : erreur 404, l'app n'est peut-être pas distribuée en France (non vérifié) ;
- Manga-News : erreur 403.

Les citations sont des extraits d'avis publics, utilisés pour la recherche. Ce ne sont pas des témoignages.

### 1. Le tableau (du plus direct au moins direct)

| # | Nom | Type | Canal | Article comparable et prix | Ce qu'il vend | Accroche (la leur) | Note | Nb d'avis |
|---|---|---|---|---|---|---|---|---|
| 1 | [Pixquare - Color by Number](https://apps.apple.com/us/app/id6745365522) | direct | App Store (US) | Accès à vie **9,99 $**, en promo 6,99 $ ou 4,99 $ | Coloriage par numéros en pixel art, « nearly 500 original works by talented pixel artists », « no ads, no subscriptions, no AI » ([fiche KR, description en anglais](https://apps.apple.com/kr/app/pixquare-%EC%88%AB%EC%9E%90%EB%B3%84%EB%A1%9C-%EC%83%89%EC%B9%A0%ED%95%98%EA%B8%B0/id6745365522)) | « Pixel art coloring book game » | 4,8 | 414 (US) |
| 2 | [Lake](https://apps.apple.com/fr/app/id1183717726) | direct par le contenu, indirect par la mécanique (coloriage libre) | App Store FR | **39,99 €/an**, ou 6,99 €/mois, ou 2,99 €/semaine ; Premium 29,99 € | « Illustrations dessinées à la main par des artistes indépendants », sans pub | « Livres à colorier, effets ASMR » | 4,5 | 5,2 k |
| 3 | [Anime Paint - Color By Number](https://apps.apple.com/us/app/id1478848323) (DragonPlus) | direct | App Store US (404 sur la fiche FR) | Gratuit avec pub ; Remove Ads 4,99 $ ; Premium 7,99 $, 14,99 $ ou 39,99 $ ; « Anime Paint Pack » 19,99 $ | Coloriage par numéros, style animé | « Anime Drawing & Puzzle Game » | 4,8 | 7,8 k |
| 4 | [Anime Color - Paint by Number](https://apps.apple.com/us/app/id1544594019) | direct | App Store US | Gratuit avec pub ; RemoveAds 4,99 $ ; Premium 7,99 $/semaine, 14,99 $/mois ou 39,99 $/an | Coloriage par numéros : animé, animaux, « cute girl » | « Coloring Book & Puzzle Game » | 4,6 | 3,4 k |
| 5 | [Happy Color](https://apps.apple.com/fr/app/id1407852246) (X-Flow) | direct | App Store FR | Gratuit avec pub ; suppression des pubs 8,99 € (sauf indices) ; **pack d'images 1,99 €** ; Premium 9,99 €/mois ou 49,99 €/an | Coloriage par numéros, « plus de 50 000 images gratuites » | « Livre de dessin pour adultes » | 4,7 | 258 k |
| 6 | [Pixel Art - Coloriage](https://apps.apple.com/FR/app/id1274972321) (Easybrain) | direct | App Store FR | Gratuit avec pub ; Premium 7,99 €/semaine, 11,99 €/mois ou 46,99 €/an ; Pixel Art Premium 9,99 € ; Accès Premium 28,99 € | Coloriage par numéros en pixel art, plus de 40 000 œuvres | « Dessin et couleur par numéro » | 4,6 | 158 k |
| 7 | [Colorscapes](https://apps.apple.com/fr/app/colorscapes/id1502948858) (Playflux) | direct | App Store FR | Gratuit avec pub ; 5,99 à 6,49 €/semaine ; 13,49 à 13,99 €/mois ; 71,99 à 89,99 €/an ; « Permanent Benefits » 99,99 € | Coloriage par numéros, plus de 3 000 œuvres ([fiche US](https://apps.apple.com/us/app/colorscapes/id1502948858)) | « Livre de Dessin » | 4,6 | 11 k |
| 8 | [Pigment](https://apps.apple.com/fr/app/id1062006344) (Pixite) | indirect | App Store FR | **29,99 €/an** ; 2,99 à 4,99 €/semaine ; 5,99 à 8,99 €/mois | Coloriage libre pour adultes, plus de 30 outils | « Jeu de Coloriage Art » | 4,4 | 7,3 k |
| 9 | [Studio Ghibli, livre de coloriage par numéro](https://www.natureetdecouvertes.com/livres-loisirs/loisirs-creatifs/coloriages-adulte/studio-ghibli-livre-de-coloriage-par-numero-50-scenes-enchantees-a-colorier-10274860) (404 Éditions) | substitut | Nature & Découvertes | **14,95 €** pour 50 scènes (112 p.) | Livre papier sous licence | « 50 scènes enchantées et cultes du Studio Ghibli à colorier » | non vérifié | non vérifié |
| 10 | [Demon Slayer, livre de coloriage n° 2](https://www.e.leclerc/fp/9791039109284) (Panini Manga) | substitut | E.Leclerc | **8,29 €** pour 36 illustrations | Livre papier officiel sous licence | non vérifié | non vérifié | non vérifié |
| 11 | [Coloriages animés imprimables sur Etsy](https://www.etsy.com/listing/1863227802) | substitut | Etsy (PDF ou PNG) | non vérifié (403) | PDF de coloriages style animé vendus par des illustrateurs indés | Titre de l'annonce vu dans les résultats de recherche (« Anime Princess Coloring Book… ») | non vérifié | non vérifié |

Il faut lire Pixquare comme le concurrent le plus proche : artistes humains, sans pub, achat unique. Il diffère de Toile par le pixel art (pas l'illustration animée), l'anglais et un accès global (pas de packs par artiste). Lake partage la même promesse « artistes indés, sans pub », mais en coloriage libre et par abonnement.

### 2. Fourchette de prix

Les modèles diffèrent, on ne compare donc qu'à modèle égal.

| Modèle | Le plus bas | Médiane | Le plus haut |
|---|---|---|---|
| **Achat unique de contenu** (le plus proche d'un pack Toile) | 1,99 €, pack Happy Color | 9,99 $ (accès à vie Pixquare), 9,99 € (Pixel Art Premium) | 19,99 $, Anime Paint Pack ; 99,99 €, « Permanent Benefits » Colorscapes |
| **Suppression des pubs** (achat unique) | 4,99 $ (Anime Paint, Anime Color) | 4,99 $ | 8,99 € (Happy Color) |
| **Abonnement annuel** (fiches FR) | 29,99 € (Pigment) | 46,99 € (Pixel Art) | 71,99 à 89,99 € (Colorscapes) |
| **Livre papier** (substituts animé) | 8,29 € (Demon Slayer) | — | 14,95 € (Ghibli par numéros) |

Ce qu'il faut en retenir :
- À **2,99 €**, un pack Toile se place en bas de la fourchette des achats uniques.
- Un pack Toile reste au-dessus du pack Happy Color (1,99 €). Celui-ci montre que les packs à l'unité existent déjà chez un leader.
- Un pack Toile coûte bien moins qu'un an d'abonnement (29,99 à 89,99 €).
- Au prix d'un livre papier (8 à 15 €), on peut acheter 3 à 5 packs.

### 3. Carte de positionnement

Les deux axes qui comptent pour une fan d'animé de 18 à 35 ans :
- **Axe X : la provenance de l'art**, d'un contenu de catalogue générique ou d'origine floue jusqu'à des artistes nommés et mis en avant ;
- **Axe Y : la friction du modèle économique**, des pubs et abonnements jusqu'à l'absence de pub avec achat simple.

```
                    Sans pub, achat simple
                             ^
                             |            Pixquare (pixel art, EN)
                             |                 * Toile (visée)
         Livres papier       |
   (Ghibli, Demon Slayer:    |
   licence, pas d'artiste)   |
                             |        Lake (sans pub mais abonnement)
  Catalogue générique -------+--------------------- Artistes nommés
                             |        Pigment (abonnement)
   Happy Color, Pixel Art,   |
   Colorscapes               |        Etsy (artistes indés, mais PDF
   Anime Paint, Anime Color  |        à imprimer, hors app)
   (animé, mais pub et       |
   abonnement hebdo)         |
                             v
                    Pub et abonnements
```

Le quadrant en haut à droite (sans pub et artistes nommés) ne compte qu'un seul occupant, Pixquare, et il est en pixel art. Personne n'y occupe le terrain de l'illustration style animé.

### 4. Les plaintes, classées

Le corpus : environ 60 avis lus sur les fiches App Store de Happy Color, Pixel Art, Lake, Pixquare, Anime Color, Anime Paint, Colorscapes et Pigment. Ce sont les avis que la page affiche par défaut. Les notes par avis ne sont pas visibles, donc on n'a pas pu trier les 1 à 3 étoiles. Les comptes sont approximatifs.

**1. Trop de pub (environ 10 avis, 6 apps).**
- Pixel Art : « les pubs. IL Y EN A TROP. » ([Pixel Art FR](https://apps.apple.com/fr/app/id1274972321?see-all=reviews))
- Anime Color : « When you press a picture, there's always an add. » ([Anime Color US](https://apps.apple.com/us/app/id1544594019))
- Ailleurs aussi : « Trop de publicité » chez [Happy Color](https://apps.apple.com/fr/app/id1407852246?see-all=reviews) ; « réduisez les pubs » chez [Colorscapes](https://apps.apple.com/fr/app/colorscapes/id1502948858) ; « an ad EVERY-TIME I Try To Paint » chez [Anime Paint](https://apps.apple.com/us/app/id1478848323).

**2. Trop peu de contenu gratuit, paywall (environ 7 avis, 4 apps, y compris les apps sans pub).**
- Lake : « le nombre de dessin gratuit à extrêmement chuté » ([Lake FR](https://apps.apple.com/fr/app/id1183717726?see-all=reviews))
- Pixquare : « you literally only get 14 drawings to color for free » ([Pixquare US](https://apps.apple.com/us/app/id6745365522?see-all=reviews))
- Pixel Art : « la plupart des belles images sont inaccessible en mode gratuit » ([Pixel Art FR](https://apps.apple.com/fr/app/id1274972321?see-all=reviews))

**3. Cases introuvables et ergonomie du tap (environ 8 avis, 5 apps).**
- Pixel Art : « Il est parfois difficile de trouver la dernière case » ([Pixel Art FR](https://apps.apple.com/fr/app/id1274972321?see-all=reviews))
- Anime Color : « so many tiny places that if I had it on my phone or smaller tablet, I would never find them » ([Anime Color US](https://apps.apple.com/us/app/id1544594019))
- Sur le même thème : des traces de couleur au zoom chez [Lake](https://apps.apple.com/fr/app/id1183717726?see-all=reviews), et des surbrillances qui « blend with the image too well » chez [Pixquare](https://apps.apple.com/us/app/id6745365522?see-all=reviews).

**4. Prix ou abonnement jugés trop chers ou mal adaptés (environ 5 avis, 4 apps).**
- Lake : « le système d'abonnement payant ne me parait pas du tout adapté » ([Lake FR](https://apps.apple.com/fr/app/id1183717726?see-all=reviews))
- Pixquare : « I am not paying 10 dollars for a bunny drawing. » ([Pixquare US](https://apps.apple.com/us/app/id6745365522?see-all=reviews))
- Pigment : un prélèvement après l'essai gratuit, « Pourquoi est ce qu'on a prélevé la semaine gratuite » ([Pigment FR](https://apps.apple.com/fr/app/id1062006344))

**5. Bugs et achats non reconnus (environ 4 avis, 4 apps).**
- Lake : « tous les dessins bloqués comme si je n'avais pas payer d'abonnement » ([Lake FR](https://apps.apple.com/fr/app/id1183717726?see-all=reviews))
- Pixquare : le timelapse plante, « once the loading reaches 100% the app just closes » ([Pixquare US](https://apps.apple.com/us/app/id6745365522?see-all=reviews))

**6. Pas de recherche ni de filtre (3 avis, thème mince).**
- Happy Color : « il manque juste une petite loupe, barre de recherche » ([Happy Color FR](https://apps.apple.com/fr/app/id1407852246?see-all=reviews))
- Pixel Art : la même demande ([Pixel Art FR](https://apps.apple.com/fr/app/id1274972321?see-all=reviews))

**7. Envie de plus d'artistes et de variété (3 avis, thème mince).**
- Pixquare : « partnering with more artists so that we can have more pictures to choose from! » ([Pixquare US](https://apps.apple.com/us/app/id6745365522?see-all=reviews))
- Anime Paint : « it doesn't have all anime characters from all anime » ([Anime Paint US](https://apps.apple.com/us/app/id1478848323)). Attention : c'est une demande de personnages sous licence, que Toile s'interdit.

Les limites de ce relevé :
- l'échantillon est petit et c'est celui que les pages affichent par défaut ;
- il n'y a aucun avis Google Play ni Reddit ;
- les avis datent de 2018 à 2025 ;
- les 1 à 3 étoiles n'ont pas pu être isolés.

### 5. Le créneau

**Il existe un créneau, mais il est étroit.**

Personne ne combine les quatre éléments suivants :
- du **coloriage par numéros** ;
- des **illustrations originales en style animé** ;
- des **artistes nommés et rémunérés** ;
- **sans pub ni abonnement**.

Les preuves :
- **Les apps « anime »** (Anime Paint, Anime Color) sont financées par la pub et l'abonnement hebdomadaire. Elles ne citent aucun artiste et l'origine de leurs images est floue. La plainte n°1 relevée, la pub, les touche directement.
- **Pixquare** prouve que la promesse « artistes humains, sans pub, sans abonnement, sans IA » plaît (4,8 sur 414 avis). Ses utilisateurs demandent même « more artists ». Mais Pixquare fait du **pixel art**, en anglais, avec un accès global à 9,99 $.
- **Lake** prouve qu'on peut se positionner sur les artistes indés sans pub. Mais c'est du **coloriage libre** et un **abonnement** que des utilisateurs francophones trouvent « pas du tout adapté » ou trop cher.
- **Les livres papier animé** coûtent de 8 à 15 € et sont **sous licence**. Il n'existe pas d'équivalent numérique original et bon marché (nous n'en avons trouvé aucun).

Il faut aussi dire ce qui **n'est pas** un créneau :
- **Les packs à l'unité ne sont pas nouveaux** : Happy Color vend déjà un pack à 1,99 €.
- **La plainte « contenu gratuit trop limité »** touche aussi les apps sans pub. Toile la rencontrera avec un catalogue gratuit fait de quotidiens et d'œuvres CC0.

Les preuves soutiennent aussi deux leviers concrets :
- l'**ergonomie du tap**, avec la surbrillance de la couleur active et les numéros au zoom (thème 3, plainte récurrente sur 5 apps) ;
- le **français natif**, avec plusieurs plaintes de langue chez [Lake](https://apps.apple.com/fr/app/id1183717726?see-all=reviews) et [Pigment](https://apps.apple.com/fr/app/id1062006344). Ce point est à confirmer : le thème est mince.

### 6. La menace

1. **Pixquare : c'est la menace la plus rapide sur la promesse.** L'app a déjà le modèle (artistes, sans pub, achat unique), une communauté d'artistes et un éditeur d'art. Ses utilisateurs réclament plus d'artistes. Il lui suffirait de recruter des pixel artists « style animé » ou d'ajouter des packs par artiste. Elle reste contrainte par le pixel art : passer à l'illustration vectorielle par cases demanderait un nouveau pipeline.
2. **Happy Color (X-Flow) : c'est la menace la plus rapide sur la distribution.** L'app est déjà localisée en français (258 k notes sur la fiche FR) et vend déjà des packs à 1,99 €. Une collection « artistes animé » serait pour elle une simple mise à jour de contenu. Sa limite : un modèle fondé sur la pub, qui contredit la promesse sans pub.
3. **Lake : c'est la menace la plus crédible sur le discours « artistes ».** Elle a déjà les artistes indés, le partage de revenus mis en avant dans ses réponses aux avis, et pas de pub. Il lui manquerait un mode « par numéros » pour couvrir le terrain de Toile.
4. **Les clones « Anime Paint / Anime Color »** peuvent copier l'habillage (style animé, pas de pub en payant) en quelques semaines, mais pas la relation contractuelle avec des artistes nommés.

**La défense de Toile** ne tient pas à la technique, que les concurrents peuvent copier. Elle tient aux **contrats d'artistes et à leurs communautés**, recrutés à la main avant les autres, et au marché francophone.

### Sources

- https://apps.apple.com/us/app/id6745365522
- https://apps.apple.com/us/app/id6745365522?see-all=reviews
- https://apps.apple.com/kr/app/pixquare-%EC%88%AB%EC%9E%90%EB%B3%84%EB%A1%9C-%EC%83%89%EC%B9%A0%ED%95%98%EA%B8%B0/id6745365522
- https://apps.apple.com/fr/app/id6745365522 (non accessible, 429)
- https://apps.apple.com/fr/app/id1183717726
- https://apps.apple.com/fr/app/id1183717726?see-all=reviews
- https://apps.apple.com/us/app/id1478848323
- https://apps.apple.com/fr/app/id1478848323 (non accessible, 404)
- https://apps.apple.com/us/app/id1544594019
- https://apps.apple.com/fr/app/id1407852246
- https://apps.apple.com/fr/app/id1407852246?see-all=reviews
- https://apps.apple.com/FR/app/id1274972321
- https://apps.apple.com/fr/app/id1274972321?see-all=reviews
- https://apps.apple.com/fr/app/colorscapes/id1502948858
- https://apps.apple.com/us/app/colorscapes/id1502948858
- https://apps.apple.com/fr/app/id1062006344
- https://www.natureetdecouvertes.com/livres-loisirs/loisirs-creatifs/coloriages-adulte/studio-ghibli-livre-de-coloriage-par-numero-50-scenes-enchantees-a-colorier-10274860
- https://www.e.leclerc/fp/9791039109284
- https://www.etsy.com/listing/1863227802 (non accessible, 403)
- https://www.manga-news.com/index.php/manga/Demon-Slayer-Livre-de-coloriage (non accessible, 403)
- Reddit : non accessible à l'outil de recherche, aucun fil lu.

## The buyer panel

**0 buy · 20 pass** (0% buy) out of 20 simulated buyers. Seed 621932, so the same cards can be dealt again.

These are simulated buyers, not customers. Use this to find objections and weak spots, then confirm the big ones with real people before you spend.

### By segment

| group | buyers | buy rate |
| --- | ---: | ---: |
| Jeune actif·ve | 10 | 0% |
| Actif·ve installé·e | 3 | 0%  (thin) |
| Étudiant·e ou alternant·e | 7 | 0%  (thin) |

### By buying behaviour

| group | buyers | buy rate |
| --- | ---: | ---: |
| Fan d'artistes | 8 | 0% |
| Fatigue des abonnements | 3 | 0%  (thin) |
| Joueur·se gratuit pur | 5 | 0%  (thin) |
| Détente du soir | 2 | 0%  (thin) |
| Chasseur·se de bons plans | 2 | 0%  (thin) |

### By income

| group | buyers | buy rate |
| --- | ---: | ---: |
| $18,000 to $29,000 | 7 | 0%  (thin) |
| $29,000 and up | 7 | 0%  (thin) |
| under $18,000 | 6 | 0%  (thin) |

### Why they pass

| reason | buyers | in their words |
| --- | ---: | --- |
| need | 10 | "Sans pub et sans abonnement, ça me plaît, je l'installerais sûrement. Mais avec un coloriage gratuit par jour plus les estampes, j'ai déjà largement de quoi m'occuper le premier mois, donc je vois pas pourquoi je sortirais 2,99 €." (P002) · "Sans pub et sans abonnement, j'aime bien, je la téléchargerais sûrement. Mais avec un coloriage gratuit par jour et les estampes, j'ai déjà largement de quoi faire le premier mois, donc je ne vois pas pourquoi je sortirais 3 € tout de suite avec mon budget d'étudiant." (P003) |
| habit | 9 | "Sans pub et sans abonnement, ça me plaît, je la téléchargerais sûrement. Mais je me connais : je fais le coloriage gratuit du jour pendant deux ou trois jours, puis j'oublie l'app. Je ne vais pas payer un pack avant de savoir si je tiens plus d'une semaine." (P004) · "Je télécharge peut-être l'app pour le coloriage gratuit du jour, mais je n'ai jamais payé dans une app et ce n'est pas pour des artistes que je ne connais pas que je vais commencer. Le gratuit quotidien plus les estampes me suffisent largement." (P005) |
| values | 1 | "Je la téléchargerais sûrement pour le coloriage gratuit du jour, mais je ne paierais pas un pack. Quand je veux soutenir un artiste, j'achète un print ou je donne sur Ko-fi, et là au moins tout l'argent va directement à lui." (P001) |

### Why they buy

| reason | buyers | in their words |
| --- | ---: | --- |

### What would flip a no

- Si un illustrateur que je suis déjà sur Insta ou TikTok sortait un pack et en parlait lui-même, je l'achèterais pour le soutenir.
- Tomber sur un pack d'un artiste que je suis déjà sur Insta ou Twitter et dont j'adore le style. Là je payerais pour le soutenir.
- Tomber sur un artiste que je suis déjà ou dont le style me plaît vraiment, avec un rendu final assez beau pour que je le partage en story. Là, je prendrais son pack, ne serait-ce que pour le soutenir.
- Tomber sur un pack d'un artiste que je suis déjà et que j'adore. Là, je l'achèterais pour le soutenir, même sans être sûr de tout colorier.
- Tomber sur un artiste que je suis déjà, par exemple croisé à Japan Expo, qui fait la promo de son pack. Là, je pourrais l'acheter une fois pour le soutenir.
- Si un artiste que je suis déjà sur Insta ou TikTok sortait un pack, là peut-être que je craquerais une fois pour le soutenir.
- Tomber sur un artiste que je suis déjà sur TikTok ou Insta qui annonce son pack dans l'app : là j'achèterais pour le soutenir.
- Une promo ou un premier pack à 0,99 € d'un artiste que je suis déjà sur Insta, avec un rendu fini assez beau pour le partager en story.
- Tomber sur un pack d'un artiste que je suis déjà sur Insta ou que j'ai croisé à Japan Expo, avec un style qui me plaît vraiment. Là, payer 2,99 € pour le soutenir, je le ferais.
- Tomber sur un artiste que je suis déjà et que j'adore, avec un pack en promo à 0,99 €.
- Une promo de lancement ou un pack à moitié prix d'un artiste que je suis déjà sur Insta ou Twitter, après avoir accroché sur ses dessins gratuits.
- Un artiste que je suis déjà et que j'adore qui sort un pack exclusif, à 0,99 € ou en promo de lancement.

20 buyers gave all four price answers. Run founder-pricing's van_westendorp.py on the answers folder.

## Pricing

> Le prix part de trois éléments vérifiables : ce qu'ont dit les acheteurs simulés (`pricing-curve.md`), ce que facturent les concurrents (`competitors.md`) et ce dont l'affaire a besoin (`cfo.md`). Les réponses du panel servent à choisir **quoi tester**. Elles ne prouvent rien. Toutes les marges ci-dessous sont recalculées avec une part artiste égale à 50 % du net, qui suit donc le prix.

### 1. Le prix : 2,99 € TTC en lancement, 3,99 € à tester

| prix TTC | HT | part artiste | reste à Toile | packs/jour pour verser 1 500 €/mois | position dans la fourchette du panel (1,00 à 3,98 €) |
| ---: | ---: | ---: | ---: | ---: | --- |
| 1,99 € | 1,66 | 0,70 | 0,69 | 73 | dedans, au niveau de l'indifférence (IPP 1,98 €) |
| **2,99 €** | 2,49 | 1,06 | **1,05** | **48** | dedans, à la médiane « commence à être cher » |
| 3,99 € | 3,33 | 1,41 | 1,40 | 36 | à la limite haute (PME 3,98 €) |
| 4,99 € | 4,16 | 1,77 | 1,76 | 29 | au-dessus : trop cher pour la majorité, **pour un pack de 10** |

- **Le panel** donne le prix de moindre résistance (OPP) à 1,01 € et une fourchette acceptable de 1,00 à 3,98 €. Les réponses médianes : bonne affaire 0,99 €, « commence à être cher » 2,99 €, trop cher 4,99 €. 2,99 € est donc **acceptable mais pas attractif** pour un inconnu.
- **Les concurrents** : Happy Color vend un pack d'images à **1,99 €**. Les achats uniques tournent autour de 9,99 € (Pixquare, Pixel Art Premium) pour un accès large, et un livre papier animé coûte de 8 à 15 €. 2,99 € pour 10 œuvres originales est donc **bas** par rapport au marché, et seulement 1 € au-dessus du leader.
- **La marge** : 1,05 € par pack à 2,99 €. Descendre à 1,99 € coupe ce que touche Toile d'un tiers, et ce que touche l'artiste aussi.

**La décision : 2,99 € au lancement**, parce que c'est dans la fourchette du panel et au-dessus du pack Happy Color, sans le « bas de gamme » d'un 0,99 €. **Le prix n'est pas ce qui bloque** : sur les 20 acheteurs, 19 refusent pour une autre raison (le gratuit suffit, ou ils ne connaissent pas l'artiste). Les deux du panel qui demandent 0,99 € le demandent *en plus* d'un artiste qu'ils suivent déjà. **On teste 3,99 €** dès qu'un artiste avec une communauté est signé, car le board (lentille Offre) demande de tester vers le haut, et le seuil de rentabilité baisse d'un quart.

### 2. L'échelle

| marche | contenu | prix | raison de monter |
| --- | --- | --- | --- |
| Découverte | 1 œuvre de l'artiste, gratuite, les 3 niveaux | 0 € | l'arrivée par le lien de l'artiste : on colorie avant de payer |
| Pack | 10 œuvres de l'artiste, 3 niveaux chacune | 2,99 € | soutenir l'artiste qu'on suit, et avoir la suite |
| Pack édition (à tester) | le pack + fond d'écran HD de l'œuvre originale + 1 œuvre exclusive + nom dans les crédits de l'artiste | 4,99 € | le fan qui veut « posséder » un morceau de l'œuvre (lentille Offre, panel P016 : « débloque quelque chose de concret ») |

Pas d'abonnement en v1 (règle du projet, et la fatigue des abonnements revient dans le panel et dans les avis de Lake).

### 3. L'offre d'ouverture

- **Pour la sortie d'un nouvel artiste** : son pack à **1,99 € pendant 7 jours**, avec une date de fin affichée et réelle. C'est la « promo de lancement d'un artiste que je suis » demandée par plusieurs acheteurs du panel.
- Aucune promo permanente, aucun « prix barré » d'un prix jamais pratiqué.
- Coût : pendant 7 jours, Toile touche 0,69 € au lieu de 1,05 € par pack (−0,36 €). C'est acceptable sur une semaine, à ne pas reconduire.

### 4. Quoi tester avec de vrais acheteurs

1. **2,99 € contre 3,99 €** sur le même pack d'un même artiste : deux pages de précommande (ou deux liens trackés envoyés à deux moitiés de l'audience de l'artiste). On mesure le taux de précommande × le prix.
2. **Pack simple à 2,99 € contre pack édition à 4,99 €**, présentés côte à côte. Si 30 % ou plus des acheteurs prennent l'édition, l'échelle tient.
- Le seuil est à fixer avant le test (voir `/founder-launch`).

### 5. Les objections de prix du panel (textuelles, pour le marketing)

1. « je vois pas pourquoi je sortirais 2,99 € » quand « un coloriage gratuit par jour plus les estampes » suffisent (P002).
2. « 2,99 € pour 10 coloriages d'un inconnu, c'est cher pour un truc que je finis en quelques trajets, alors que j'ai déjà du gratuit tous les jours. Et la moitié du revenu net, je ne sais pas trop ce que ça fait vraiment à l'artiste. » (P020)
3. « Quand je veux soutenir un artiste, j'achète un print ou je donne sur Ko-fi, et là au moins tout l'argent va directement à lui » (P001) : c'est une objection de **valeur pour l'artiste**, pas de prix.

## The offer

> Méthode : la lentille Offre de `founder-board/lenses.md` (résumé d'un cadre publié, pas les mots de son auteur). Matière première : les objections du panel (`panel/results.md`), les plaintes des concurrents (`competitors.md`), les coûts du CFO (`numbers.json`) et les conditions du board (`board.md`).

### 1. La liste des obstacles (dans les mots de l'acheteur)

**Avant l'achat**
1. « Le coloriage gratuit du jour et les estampes me suffisent. » (panel, 10/20)
2. « Je ne connais pas ces artistes. » (panel, quasi unanime)
3. « Mes persos préférés ne sont pas dedans. » (panel)
4. « Happy Color est gratuit. » (panel)
5. « Je n'ai jamais payé dans une app. » (panel, joueurs gratuits purs)
6. « 2,99 € pour 10 coloriages d'un inconnu, c'est cher. » (panel)
7. « La moitié du revenu net, je ne sais pas ce que ça fait vraiment à l'artiste. » (panel P020, P016)
8. « Pour soutenir un artiste, j'achète un print ou je donne sur Ko-fi : tout va à lui. » (panel P001, P012, P016)
9. « Encore une app qui finira par me harceler pour payer. » (profil client, panel P014)
10. « Le contenu gratuit est trop limité. » (concurrents : Lake, Pixquare, Pixel Art)

**Pendant**
11. « Les cases minuscules sur un petit écran, c'est pénible. » (panel P003, P010, P013 ; concurrents : thème 3, 5 apps)
12. « Je ne trouve pas la dernière case. » (concurrents : Pixel Art, Anime Color)
13. « 800 cases, je n'en finirai jamais une dans le métro. » (panel P010)
14. « Est-ce que le coloriage ressemble vraiment au style de l'artiste ? » (panel-v2 P018, P015)
15. « Un modèle raté (case absurde, visage sans yeux) et je n'y crois plus. » (board, lentille Produit)

**Après**
16. « Je vais m'en lasser au bout de deux jours. » (panel, 9/20 en « habitude »)
17. « Un coloriage fini, on l'oublie, un print on l'accroche au mur. » (panel-v2 P012, P016)
18. « Je finis 10 images en une semaine. » (panel-v2 P011)
19. « Mon achat est-il reconnu sur un nouveau téléphone ? » (concurrents : Lake, achats non reconnus)

### 2. Solutions, notées et triées

Valeur pour l'acheteur et coût de livraison, de 1 à 5. On garde ce qui a une valeur haute et un coût bas.

| # | solution | répond à | valeur | coût | gardée ? |
| --- | --- | --- | ---: | ---: | --- |
| A | **Arriver par l'artiste** : le lien de sa story ouvre son univers dans l'app | 2, 8, 9 | 5 | 2 | ✅ cœur |
| B | **Première œuvre de l'artiste gratuite**, colorier avant de payer | 1, 6, 14, 16 | 5 | 1 | ✅ |
| C | **Montant artiste affiché en euros** (« elle touche ~1 € sur ce pack ») | 7, 8 | 4 | 1 | ✅ |
| D | **Mode facile avec de grandes cases** (déjà fait : ~120 cases) | 11, 13 | 4 | 1 | ✅ |
| E | **Fonds d'écran HD de chaque œuvre** | 17 | 3 | 1 | ✅ bonus |
| F | **1 illustration exclusive à Toile** | 3, 17 | 4 | 2 (négociée avec l'artiste) | ✅ bonus |
| G | **Export « story »** de l'œuvre finie, avec le nom de l'artiste | 17, 16 (et c'est de l'acquisition) | 4 | 2 | ✅ bonus |
| H | **Case impossible → corrigée sous 48 h** | 15, 12 | 3 | 2 | ✅ garantie |
| I | Prix de sortie 1,99 € pendant 7 jours, réel | 6 | 3 | 1 (−0,36 €/pack, 7 jours) | ✅ urgence vraie |
| J | Restauration des achats (bouton standard des stores) | 19 | 3 | 1 | ✅ (obligatoire de toute façon) |
| K | Réduction sur les prints de l'artiste | 8, 17 | 4 | 3 (dépend de chaque artiste) | ⏳ à proposer artiste par artiste |
| L | Code / QR de pack en convention (Japan Expo) | 2, 8 | 4 | 3 | ⏳ plus tard (via `/founder-launch`) |
| M | Pack plus gros (30 à 50 images) au même prix | 18 | 3 | 5 (production) | ❌ |
| N | Personnages sous licence | 3 | 5 | — | ❌ **interdit** (règle de droits) |
| O | Remboursement direct par Toile | 6 | 2 | — | ❌ impossible sur iOS (remboursements gérés par Apple) ; remplacé par H |

### 3. La pile

- **Le cœur** : *« Colorie l'univers de l'artiste que tu suis, et soutiens-la à chaque pack. »* 10 illustrations originales de l'artiste, en 3 niveaux, sans pub et sans compte.
- **Les bonus** (chacun tue une objection) :
  1. **Fonds d'écran HD** de chaque œuvre, contre « un coloriage fini, on l'oublie ».
  2. **1 illustration exclusive** à Toile, contre « je vois déjà ses dessins gratuitement sur Instagram ».
  3. **Export story** avec son nom, contre « ça ne se voit pas que je la soutiens ». C'est aussi un canal d'acquisition gratuit.
- **La garantie** : « Une case impossible à finir ? Signale-la, elle est corrigée sous 48 h. » Coût : le temps de la fondatrice. Il est faible si le contrôle qualité zéro défaut demandé par le board est tenu, et il oblige à le tenir.
- **Urgence réelle** : le prix de sortie à **1,99 € pendant 7 jours** pour chaque nouvel artiste, avec une date de fin affichée.
- **Transparence** : le montant reversé à l'artiste est **affiché en euros** sur chaque pack.
- **Le nom** : **« Pack Atelier de <artiste> »**.

Le coût de la pile, par pack : rien de variable en plus. Les fonds d'écran et l'exclusive sont du contenu fourni par l'artiste, et l'export story est une fonctionnalité à développer une fois. Seule la semaine de sortie coûte 0,36 € par pack.

### 4. L'équation de valeur, avant et après (1 à 10, plus haut = mieux ; pour le temps et l'effort, 10 = rapide et facile)

| élément | avant (pitch v1) | après (Pack Atelier) | ce qui le fait bouger |
| --- | ---: | ---: | --- |
| Résultat rêvé | 4 | 7 | on passe de « colorier des dessins » à « posséder et soutenir l'univers d'une artiste que j'aime » (A, E, F, G) |
| Probabilité perçue | 5 | 7 | première œuvre gratuite (B), garantie 48 h (H), montant artiste affiché (C) |
| Temps jusqu'au résultat | 8 | 9 | le lien ouvre directement sur l'artiste (A) ; mode facile (D) |
| Effort et sacrifice | 6 | 8 | pas de compte, achat unique, 1,99 € la première semaine (I) |

### 5. Le re-test

Les **mêmes 20 acheteurs** (seed 621932, cartes P001 à P020) ont vu le nouveau pitch (`pitch.md` ; l'ancien est dans `pitch-v1.md`).

| | pitch v1 | Pack Atelier |
| --- | ---: | ---: |
| **Achètent** | **0 / 20 (0 %)** | **8 / 20 (40 %)** |
| Fans d'artistes (8) | 0 % | **88 %** (7/8) |
| Lassés des abonnements (3) | 0 % | 33 % (mince) |
| Joueurs gratuits purs (5) | 0 % | 0 % |
| Détente du soir (2), chasseurs de bons plans (2) | 0 % | 0 % (mince) |

**Les objections qui sont tombées**
- « je ne connais pas ces artistes » (disparue : par construction, on arrive par une artiste qu'on suit) ;
- « le gratuit me suffit » (passe de 10 à 1) ;
- « je ne sais pas ce que touche l'artiste » (le montant affiché a été cité comme raison d'achat par P003 et P013).

**Celles qui restent**
- **L'habitude** (9 sur 12 refus) : « je fais l'œuvre gratuite, puis je n'y retourne plus ». Elle touche les profils qui ne sont pas des fans.
- **« Je préfère un print ou Ko-fi, là tout va à l'artiste »** (P001, P012, P016).
- **Les cases minuscules** : **toutes** les acheteuses et tous les acheteurs posent la même condition, *« seulement si la première œuvre gratuite se colorie bien sur mon téléphone »*. L'ergonomie du mode facile est la porte d'entrée du revenu.

**Ce qu'il faut lire honnêtement**
1. Une grande partie de la hausse vient du **canal**, pas de la pile. Le pitch v2 dit « une illustratrice que tu suis déjà t'en parle ». C'est exactement la stratégie (acquisition par les artistes), mais ça veut dire que **sans artiste qui fait sa promo, on retombe à 0 %**.
2. **Les 8 achètent au prix de sortie de 1,99 €.** Le prix normal de 2,99 € n'a pas été testé dans ce pitch.
3. Ce sont des acheteurs simulés, les modèles de langage penchent vers le « oui » : **40 % est un plafond**, pas une prévision.
4. Les achats sont **ponctuels** : 1 pack le premier mois chacun. C'est du soutien à l'artiste plus qu'une habitude de jeu.

## The numbers

> Les montants affichés en « $ » par l'outil sont en **euros**. Prix HT : 2,49 € = 2,99 € TTC moins 20 % de TVA (France). Pas un conseil financier, fiscal ou juridique : un expert-comptable doit valider le statut (micro-entreprise ?), la TVA sur les ventes via les stores et le traitement de la part artiste avant que l'argent circule.

- **La marge** : chaque pack à 2,99 € TTC laisse **1,04 € à Toile** (42 % du HT), après 0,37 € de commission store, 1,06 € pour l'artiste et ~0,02 € d'hébergement et de contribution diffuseur (ajoutée après `/founder-ops`). Au plan (3 packs par jour), la marge est de 36 %. Ce chiffre est flatteur, car **les coûts fixes sont quasi nuls (13 €/mois) et la fondatrice n'est pas payée**.
- **La ligne à surveiller, c'est le volume, pas le prix.** Le plan de 3 packs par jour est une **estimation sans aucune donnée** : le panel donne 0/20 acheteurs et aucun artiste n'est signé. Avec 30 % du volume prévu, l'année 1 rapporte 99 € (what-if `--volume 0.3`). La vraie barre, c'est le seuil pour te payer : pour **1 500 €/mois**, il faut **environ 48 packs par jour à 2,99 €**, soit 16 fois le plan.
- **La trésorerie** : **473 €** avant que ça rembourse (comptes développeur, test de lancement, contrat type artiste), récupérés au mois 10 *si* le plan se réalise. Le risque financier est minime. Le risque réel, c'est ton temps.
- **Trois leviers pour améliorer la marge** (recalculés à la main, car l'outil garde la part artiste fixe quand on change le prix) :
  1. **Prix à 3,99 € TTC** : Toile garde 1,40 € par pack (+33 %), et le seuil pour 1 500 €/mois tombe de 48 à 36 packs par jour. 3,99 € reste dans la fourchette acceptable du panel (1,00 à 3,98 €), mais tout juste à sa limite haute.
  2. **Un pack plus gros à 4,99 €** : 1,76 € par pack et un seuil à 29 packs par jour. C'est cohérent avec les concurrents, dont les achats uniques sont autour de 9,99 €.
  3. **Partage 50 % du net, mais net d'un forfait de production** (par ex. 0,20 € par pack pour la conversion et le contrôle qualité), à négocier avec l'artiste : environ +0,10 € par pack. Levier faible, à ne pas mettre en avant.
  - *Le levier qui écrase les trois autres* : le volume apporté par chaque artiste. À 2,99 €, chaque tranche de 100 packs vendus par mois rapporte environ 105 € à Toile.
- **Les conditions « argent » du board** : ✅ l'économie unitaire est écrite (net par pack après TVA, commission et part artiste). ⚠️ Le coût de production d'un pack (heures de retouche et de contrôle qualité par pack) n'est **pas chiffré en euros**, parce que c'est ton temps : à mesurer sur le premier pack réel. ❌ Le volume, et donc la viabilité réelle, n'est pas démontré.

---

## Unit economics: Toile, app de coloriage par numéros, packs d'artistes à l'unité

Every number below comes from the input file. Nothing is looked up or guessed.

### One pack

| line | per pack |
| --- | ---: |
| Price | $2.49 |
| Commission store 15 % du prix HT (programme petites entreprises Apple / Google) [source publique, à vérifier] | -$0.37 |
| Part artiste : 50 % du net après commission (2,49 - 0,37) [règle du projet] | -$1.06 |
| Hébergement / téléchargement du pack [estimation] | -$0.01 |
| Contribution diffuseur artistes-auteurs, ~1,1 % de la part artiste [à confirmer, Urssaf] | -$0.01 |
| **Contribution** (what each pack leaves to pay the fixed costs) | **$1.04** (42%) |

### The margin that matters

Fixed costs: $13 a month (Apple Developer Program, 99 $/an ramené au mois [source publique] $8, Nom de domaine + page web + e-mail [estimation] $5, Build et mises à jour (Expo EAS, offre gratuite en v1) [estimation] $0, Rémunération de la fondatrice (non payée en v1) [hypothèse : 0, voir note CFO] $0).

- **Break-even: 1 packs a day.** Below that you lose money every month.
- **Profit margin at your plan** (3 a day): **36%** of every sale, after every cost.

### Year 1, month by month

| month | packs a day | revenue | profit | cumulative (after $473 startup) |
| ---: | ---: | ---: | ---: | ---: |
| 1 | 0 | $37 | $3 | -$470 |
| 2 | 1 | $75 | $18 | -$452 |
| 3 | 2 | $112 | $34 | -$418 |
| 4 | 2 | $149 | $49 | -$369 |
| 5 | 2 | $149 | $49 | -$320 |
| 6 | 2 | $187 | $65 | -$255 |
| 7 | 2 | $187 | $65 | -$190 |
| 8 | 3 | $224 | $81 | -$109 |
| 9 | 3 | $224 | $81 | -$28 |
| 10 | 3 | $224 | $81 | $52 |
| 11 | 3 | $224 | $81 | $133 |
| 12 | 3 | $224 | $81 | $213 |

- **Year 1 operating profit: $686** on $2,017 of revenue.
- After the $473 startup spend: $213.
- Startup money earned back: month 10.
- Cash you need before it pays for itself: **$473**.

### What if

| scenario | margin at plan | break-even a day | year 1 profit |
| --- | ---: | ---: | ---: |
| Base plan | 36% | 1 | $686 |
| Price -10% | 29% | 1 | $485 |
| Volume -20% | 35% | 1 | $518 |
| Unit costs +15% | 27% | 1 | $510 |

No red flags in these numbers. They are only as good as the inputs: check every cost against a real quote.

## Marketing

> Bâti sur ce que le reste du pack a trouvé : `panel/results.md` (pitch v1 : 0/20), `panel-v2/results.md` (Pack Atelier : 8/20, dont 7/8 fans d'artistes), `competitors.md`, `offer.md`, `pricing.md` et `numbers.json`. Les citations du panel sont de la recherche : **jamais** utilisées comme témoignages dans une pub.

### 1. Le premier public

**Les fans d'artistes** : les gens qui suivent déjà une illustratrice style animé sur Instagram ou TikTok, achètent des stickers et des prints en convention, et donnent sur Ko-fi. C'est le seul segment qui achète dans le panel (88 % avec le Pack Atelier, 0 % pour tous les autres). Les joueurs « gratuit pur » installeront et colorieront l'œuvre gratuite : ils sont utiles pour les avis et le bouche-à-oreille, mais ce n'est pas eux qu'on cible.

**Conséquence** : on ne fait pas le marketing de Toile, on fait **le lancement d'une artiste** sur Toile. Chaque campagne porte un nom d'artiste.

### 2. Le positionnement

> Pour **les fans d'une illustratrice style animé**, qui veulent la soutenir autrement qu'en likant, **Toile** est **l'app de coloriage par numéros sans pub** où l'on colorie **son univers à elle**, et où chaque pack lui reverse sa part, **contrairement à Happy Color** et aux apps « anime » financées par la pub, dont on ne connaît pas les dessinateurs.

Trois versions :
1. **« Colorie l'univers de l'artiste que tu suis. »** *(recommandée)* C'est la seule promesse qui a fait acheter le panel : les 8 acheteurs citent l'artiste qu'ils suivent comme raison.
2. « Le coloriage par numéros sans pub, avec de vrais artistes. » Ça répond à la plainte n°1 des concurrents (la pub), mais le panel v1 montre que « sans pub » seul fait installer sans faire payer.
3. « Soutiens tes artistes préférés en coloriant. » Le « soutien » seul se heurte à l'objection « je préfère un print ou Ko-fi, tout va à l'artiste » (P001, P012, P016).

### 3. Les canaux

| canal | pourquoi il colle | coût | comment savoir que ça marche |
| --- | --- | --- | --- |
| **Les comptes des artistes** (story, post, TikTok de l'artiste avec le lien tracké) | c'est le canal qui fait passer le panel de 0 % à 40 % | 0 € (l'artiste touche sa part) ; peut-être un forfait de création de contenu | clics → installations → achats **par lien tracké** |
| **L'export story des fans** (bonus G du Pack Atelier) | chaque œuvre finie partagée montre le nom de l'artiste et de Toile à ses abonnés | 0 € (fonctionnalité à développer) | partages par œuvre finie, installations via le lien de la story |
| **Les fiches App Store / Play Store** en français (ASO : « coloriage par numéros sans pub », « coloriage manga ») | capte la demande existante, que les concurrents laissent à la pub | 0 € | impressions → installations dans la console des stores |
| Conventions (Japan Expo, Paris Manga) avec les artistes | lieu où les fans achètent déjà à leurs artistes (panel P005, P009) | stand partagé, cartes QR : 50 à 200 € | codes ou QR scannés |

**Ce qu'on ne fait pas, et pourquoi**
- **La pub payante (Meta, TikTok Ads)** : le coût maximum d'acquisition d'un client est d'environ **1 €** (voir §6). Aucune pub sociale ne recrute un acheteur pour ce prix.
- **Les influenceurs génériques** : le panel n'achète que pour une artiste qu'il suit déjà, pas sur recommandation d'un tiers.

### 4. La campagne de 30 jours

**Date de lancement proposée : vendredi 15 janvier 2027** (J). Elle suppose une première artiste signée et son Pack Atelier prêt avant le 1er janvier. À recaler si le recrutement glisse : **la date dépend de l'artiste, pas du code**.

| date | canal | quoi | message |
| --- | --- | --- | --- |
| J−14 (ven. 1er janv.) | compte de l'artiste | annonce teaser : « mon univers arrive dans une app de coloriage » | crochet n°1 |
| J−12 (dim. 3 janv.) | TikTok de l'artiste | timelapse : son illustration → la version à cases | crochet n°2 |
| J−10 (mar. 5 janv.) | Instagram de Toile | présentation de l'artiste (fiche, son travail, ses liens) | « qui est derrière le Pack Atelier » |
| J−7 (ven. 8 janv.) | compte de l'artiste | lien de **préinscription** (page web avec e-mail) : « sois prévenu·e le jour J, prix de sortie 1,99 € » | crochet n°3 |
| J−5 (dim. 10 janv.) | Instagram de Toile | coulisses : comment on fait une œuvre à colorier (pipeline, contrôle case par case) | crochet n°8 |
| J−3 (mar. 12 janv.) | compte de l'artiste | dévoile l'illustration exclusive à Toile (floutée) | crochet n°5 |
| J−1 (jeu. 14 janv.) | e-mail aux préinscrits | « demain, son univers, 1,99 € pendant 7 jours » | — |
| **J (ven. 15 janv.)** | artiste + Toile + e-mail | **sortie** : lien direct vers son univers, œuvre gratuite, Pack Atelier à 1,99 € | crochet n°4 |
| J+1 | story de l'artiste | elle colorie sa propre œuvre en facile, en direct ou en timelapse | crochet n°6 |
| J+2 | Toile | repartage des stories des fans (avec leur accord) | — |
| J+3 | TikTok de l'artiste | « la case la plus satisfaisante » : le dernier tap | crochet n°7 |
| J+5 | story de l'artiste | « il reste 2 jours à 1,99 € » (vrai) | — |
| J+7 (ven. 22 janv.) | artiste + Toile | **fin du prix de sortie** à minuit, puis 2,99 € | — |
| J+8 | Instagram de Toile | bilan transparent : ce que l'artiste a touché sur la semaine (si elle est d'accord) | crochet n°9 |
| J+10 | Toile | défi « finis l'exclusive en difficile » | crochet n°10 |
| J+14 | e-mail + Toile | sondage : quelle artiste ensuite ? | — |
| J+16 (dim. 31 janv.) | — | revue des chiffres (§6) et décision pour l'artiste n°2 | — |

Quand il n'y a rien de neuf à dire : les coulisses du pipeline, la fiche d'une œuvre (l'histoire derrière le dessin, racontée par l'artiste), l'œuvre CC0 de la semaine (estampes de Kuniyoshi).

### 5. Dix crochets

Chacun répond à une objection du panel ou reprend une raison d'achat. *Format : 3 premières secondes d'une vidéo, titre d'un post, ou phrase d'une story.*

1. *(vidéo, voix de l'artiste)* « Mes dessins, vous pouvez maintenant les colorier. » → répond à « je ne connais pas ces artistes » : c'est **elle** qui parle.
2. *(vidéo)* Son illustration se transforme en cases, puis les cases se remplissent. → montre le résultat avant de demander quoi que ce soit.
3. *(story)* « La première est gratuite. Pas de pub, pas de compte. » → répond à « encore une app qui va me harceler pour payer ».
4. *(post)* « Sur chaque pack, elle touche autant que l'app : environ 1 €. » → répond à « je ne sais pas ce que touche l'artiste » (cité par 2 acheteurs).
5. *(story)* « Une illustration que vous ne verrez nulle part ailleurs. » → répond à « je vois déjà ses dessins sur Insta ».
6. *(vidéo)* « Mode facile : 120 grandes cases, faites pour le métro. » → répond à la condition n°1 des acheteurs : « seulement si ça se colorie bien sur mon téléphone ».
7. *(vidéo, 3 s)* Gros plan sur le dernier tap qui complète l'œuvre. → satisfaction, le format natif des apps de coloriage.
8. *(post)* « Chaque case vérifiée à la main avant la sortie. » → répond à « un modèle raté et je n'y crois plus ».
9. *(post)* « Ce qu'elle a touché cette semaine grâce à vous. » → transforme l'achat en soutien visible (seulement avec l'accord de l'artiste et de vrais chiffres).
10. *(story)* « Ton œuvre finie, avec son nom, dans ta story. » → répond à « un coloriage fini, on l'oublie ».

### 6. Le budget et les chiffres

**Budget de lancement : 150 €** (celui de `numbers.json`) :
- 0 € de pub payante ;
- environ 20 € pour la page de préinscription et le domaine ;
- environ 130 € gardés pour des cartes QR en convention, ou pour un forfait de contenu à l'artiste si elle le demande.

**Le coût maximum pour gagner un client** : contribution par pack × packs par acheteur le premier mois.
- au prix de sortie : 0,69 € × 1 = **0,69 €** ;
- au prix normal : 1,05 € × 1 = **1,05 €**.
- Panel v2 : chaque acheteur achète **1** pack le premier mois.
- **Un client ne doit pas coûter plus d'environ 1 €.** Seuls les canaux gratuits (l'artiste, l'export story, les stores) sont viables. La pub payante est exclue tant qu'un acheteur n'achète qu'un pack.

**Les trois chiffres à suivre chaque semaine**

| chiffre | source | seuil « on change quelque chose » |
| --- | --- | --- |
| Achats / clics sur le lien de l'artiste | lien tracké + store | **< 2 %** après 7 jours → revoir l'œuvre gratuite (ergonomie) ou le pitch de l'artiste |
| Œuvres gratuites finies / installations | analytics de l'app | **< 40 %** → le mode facile est trop dur ou trop long : c'est la porte d'entrée de l'achat |
| Packs vendus par jour | console des stores | **< 1 par jour** à J+16 → sous le seuil de rentabilité du CFO ; ne pas lancer l'artiste n°2 sans comprendre pourquoi |

Ces seuils sont des **hypothèses à fixer avec toi avant le lancement** (condition du board). Les vrais chiffres de la préinscription (J−7 à J) donneront la première mesure réelle.

## Brand

> Bâti sur le positionnement de `marketing.md` (« Colorie l'univers de l'artiste que tu suis »), le premier public (fans d'illustratrices style animé), les raisons d'achat du panel (`panel-v2/results.md` : soutenir l'artiste, achat unique, montant visible) et les noms des concurrents (`competitors.md`). **Je ne fais que des recherches publiques. Rien n'est déposé ni réservé tant que tu ne l'as pas fait toi-même, et un conseil en propriété industrielle confirme la disponibilité d'une marque.** Pas un conseil juridique.

### 1. Dix noms candidats

| # | nom | style | ce qu'il dit | à l'oral | en icône / enseigne | risque |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | **Toile** | évocateur (nom actuel) | la toile du peintre ; l'œuvre | court, doux, se dit partout en français | une lettre « T », se prête à un trait de pinceau | **mot courant** : marque faible et probablement déjà déposée dans des classes voisines ; domaines .fr/.app/.io pris ; « la Toile » veut aussi dire Internet |
| 2 | **Atelier** | descriptif | là où l'artiste travaille, et le nom de l'offre | clair, international | joli en serif | encore plus générique que Toile : quasi impossible à protéger seul |
| 3 | **Toile & Trait** | descriptif double | la toile (l'œuvre) et le trait (l'artiste) | rythme agréable | trop long pour une icône | « & » gênant dans les noms de compte |
| 4 | **Encre** | évocateur | encre de manga, trait | net, une syllabe et demie | « E » en goutte d'encre | mot courant ; connoté noir et blanc, peu « couleur » |
| 5 | **Kasane** (重ね, « superposer ») | évocateur japonais | les couches de couleur | sonne bien, mais demande d'être expliqué | | appropriation maladroite si on n'a pas de lien avec la langue ; difficile à épeler pour un public FR |
| 6 | **Numéro Atelier** | descriptif | coloriage par numéros + artistes | long | | lourd, sonne comme un service |
| 7 | **Teinte** | évocateur | la couleur appliquée | doux, proche de « Toile » | « T » aussi | mot courant ; risque de confusion avec des apps de retouche photo (à vérifier) |
| 8 | **Toilé** | inventé à partir de Toile | « couvert de toile » ; se démarque du mot courant | l'accent se perd à l'oral et dans les URL | | confusion avec « toile » tout court ; accent cassé dans les noms de compte |
| 9 | **Pochoir** | évocateur | la case qu'on remplit | ludique | | connoté enfance et loisirs créatifs : contraire du positionnement 12+ |
| 10 | **Cases** | descriptif | les cases à remplir, et les cases de manga | malin pour les fans de manga | | trop générique, introuvable en recherche |

### 2. Shortlist et vérifications à faire toi-même

**Shortlist : 1. Toile, 2. Toile & Trait, 3. Teinte.**

Je recommande **de garder « Toile » comme nom d'usage**, car il est court, français et cohérent avec l'œuvre, **mais de ne pas compter sur lui comme marque protégeable seule**. La marque à déposer serait un ensemble distinctif : par exemple **« Toile — Atelier d'artistes »** avec un logo. Ce choix est à valider avec un conseil.

**Domaines** (vérification DNS du 26 nov. 2026, indicative seulement : un domaine sans DNS peut quand même être réservé) :
- répondent en DNS, donc **probablement pris** : `toile.app`, `toile.fr`, `toile.io`, `toileapp.com`, `getoile.com`, `toile.studio` ;
- **aucune réponse DNS**, donc peut-être libres, **à vérifier chez un registraire** : `toile-app.fr`, `toile.art`, `atelier-toile.fr`.

**Marques** (rechercher le nom dans les classes ci-dessous) :
- France, INPI : https://data.inpi.fr (recherche de marques) ;
- Union européenne, EUIPO : https://euipo.europa.eu/eSearch/ ;
- International, OMPI : https://branddb.wipo.int ;
- **les classes à vérifier** : **9** (logiciels, applications mobiles téléchargeables, images téléchargeables), **41** (divertissement, jeux en ligne, mise à disposition de publications numériques), **42** (logiciels en ligne non téléchargeables), et éventuellement **35** (vente en ligne de contenus numériques).

**Comptes à vérifier** : Instagram `@toile.app` / `@toileapp`, TikTok `@toileapp`, X `@toileapp`, YouTube `@toileapp`. Je ne les ai pas vérifiés : il faut le faire à la main dans chaque app.

**Confusion avec un concurrent** : aucun nom proche dans `competitors.md` (Pixquare, Lake, Happy Color, Pixel Art, Colorscapes, Pigment, Anime Paint, Anime Color). ✅

### 3. La promesse et la voix

- **La promesse, en une ligne** : *Chaque œuvre a une artiste, et chaque pack la paie.*
- **Trois accroches possibles** :
  1. **« Colorie l'univers de l'artiste que tu suis. »** *(recommandée, c'est le positionnement)*
  2. « Des artistes, pas des pubs. »
  3. « Une case après l'autre, son œuvre devient la tienne. »

**La voix**
| adjectif | à faire | à éviter |
| --- | --- | --- |
| **Complice** | tutoyer ; parler comme une fan qui parle à une fan ; nommer l'artiste | le ton « marque » (« Découvrez notre offre exclusive ! ») |
| **Transparente** | donner des montants réels (« elle touche ~1 € ») et des dates réelles | les superlatifs, les comptes à rebours faux, « des milliers de fans adorent » |
| **Calme** | des phrases courtes, de l'espace ; le rythme du coloriage | les points d'exclamation en rafale, l'urgence criée, les notifications insistantes |

**Avant / après** (une ligne de `pitch-v1.md`) :
- *Avant* : « Payant : des packs d'un artiste, 2,99 € le pack de 10 coloriages, achat unique, sans abonnement. La moitié du revenu net de chaque pack revient à l'artiste. »
- *Après* : « Son pack : 10 œuvres, 2,99 €, une seule fois. Elle en touche environ 1 €, autant que nous. »

### 4. L'apparence (brief)

**Les couleurs** (celles de l'app, avec une correction d'accessibilité) :

| rôle | hex | usage | contraste (WCAG) |
| --- | --- | --- | --- |
| Papier (fond) | `#F6F1E8` | fond de toutes les pages ; évoque la feuille | — |
| Encre (texte) | `#1F2A44` | texte, icônes, boutons principaux | 12,7:1 sur papier, 14,3:1 sur blanc ✅ AAA |
| Terracotta (accent) | `#E07A5F` | **décor uniquement** : pastilles, barres de progression, fonds | 2,6:1 sur papier, 2,95:1 sur blanc ❌ **insuffisant pour du texte** |
| Terracotta foncé (accent texte) | `#A84E36` | **à utiliser pour tout texte d'accent** (« Œuvre terminée », liens, pourcentages) | 4,9:1 sur papier, 5,5:1 sur blanc ✅ AA |
| Gris (secondaire) | `#8A8F9C` → `#636878` | texte secondaire | `#8A8F9C` : 2,9:1 ❌ ; `#636878` : 4,9:1 ✅ AA |

⚠️ **À corriger dans l'app** : le terracotta `#E07A5F` et le gris `#8A8F9C` servent aujourd'hui de couleur de texte (`app/src/theme.ts` : `accent`, `muted`). Il faut passer les textes à `#A84E36` et `#636878`.

**Les polices** :
- titres : **Fraunces** (serif, chaleureuse, avec du caractère) ;
- texte : **Inter**.
- Les deux sont gratuites sous licence SIL Open Font, sur Google Fonts (fonts.google.com), et chargeables dans Expo avec `@expo-google-fonts`. Aujourd'hui l'app utilise Georgia ou le serif système.

**Le brief du logo** :
- *Ce qu'il doit dire* : une œuvre d'artiste qu'on remplit case par case. Une seule idée.
- *Où il doit marcher* : l'icône d'app à 32 px, l'avatar Instagram rond, le filigrane de l'export story, un tampon sur une carte QR de convention.
- *Une piste* : un « T » dessiné d'un trait de pinceau, avec une case (un polygone) remplie en terracotta.
- *À éviter* : la palette de peintre (cliché, déjà utilisée par la catégorie), le pinceau seul, les yeux de manga (on ne vend pas un personnage), toute ressemblance avec un logo de concurrent.
- Pas de générateur d'image disponible dans cette session. Si tu en utilises un, ce seront des **concepts**, pas un logo fini : un vrai logo vaut d'être commandé à… une illustratrice, ce qui est cohérent avec la marque.

**Les cinq premiers points de contact** :
1. **La fiche store** : 1re capture = l'univers d'une artiste en cours de coloriage, avec son nom ; texte : « Colorie l'univers de l'artiste que tu suis. Sans pub, sans compte. »
2. **L'écran d'arrivée par lien d'artiste** : son nom, son avatar, son œuvre gratuite en grand, un seul bouton « Colorier ».
3. **La confirmation d'achat** : « Merci : <artiste> vient de toucher ~1 €. Ton Pack Atelier est débloqué. »
4. **Le premier post Instagram** : la présentation de l'artiste (pas de l'app).
5. **La réponse à la première plainte** : « Merci de l'avoir signalé. La case est corrigée, voilà la mise à jour. » Avec un délai tenu (garantie 48 h), sans formule toute faite.

## Operations

> Tiré de `idea.md`, `offer.md` et `numbers.json`. Les prix publics cités sont **à revérifier sur la page officielle** au moment de souscrire (je ne les ai pas rechargés dans cette session ; ils changent). Les règles fiscales, sociales et juridiques varient et évoluent : **chaque point de la section 6 doit être confirmé auprès de l'organisme ou d'un professionnel.** Pas un conseil juridique.

### 1. Le cycle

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

### 2. Les fournisseurs et outils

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

### 3. Les personnes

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

### 4. Les routines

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

### 5. Le plus petit outillage

Expo et EAS (app), Apple et Google (paiement, distribution), une bibliothèque d'achats intégrés, PostHog (mesure), une page statique et Brevo (préinscription), un tableur (relevés artistes, suivi des liens), un compte bancaire professionnel. **Pas de point de vente, pas de stock, pas de planning d'équipe** : ce n'est pas nécessaire.

### 6. Démarches, statut, assurances (à confirmer chacune)

- [ ] **Statut** : micro-entreprise ou société. Immatriculation via le guichet unique : https://formalites.entreprises.gouv.fr
- [ ] **TVA sur les ventes via les stores** : comprendre qui facture le client final (Apple et Google agissent comme intermédiaires et reversent un net) et ce que tu déclares. Voir https://www.impots.gouv.fr et **un expert-comptable**.
- [ ] **Rémunération des artistes en droits d'auteur** : déclaration et contribution diffuseur, https://www.artistes-auteurs.urssaf.fr
- [ ] **Contrat de cession de droits d'auteur** : il doit lister chaque droit cédé, son étendue, sa destination, son lieu et sa durée (Code de la propriété intellectuelle, article L131-3, https://www.legifrance.gouv.fr). À faire relire par un juriste.
- [ ] **Données personnelles (RGPD)** : politique de confidentialité, registre des traitements, consentement pour la mesure d'usage. Voir https://www.cnil.fr
- [ ] **Règles des stores** : classification d'âge (12+ visé), politique de confidentialité obligatoire, règles sur les achats intégrés. https://developer.apple.com/app-store/review/guidelines/ et https://play.google.com/about/developer-content-policy/
- [ ] **Assurance responsabilité civile professionnelle** : utile si tu signes des contrats avec des artistes. Devis à demander.
- [ ] **Marque** : dépôt INPI ou EUIPO après vérification (`brand.md`).

### 7. Le registre des risques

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

## Launch plan

> Tout le pack converge ici. Date cible proposée : **vendredi 15 janvier 2027** (`marketing.md`). Ce n'est pas une date de code, c'est une date d'artiste : **elle glisse si aucune artiste n'est signée d'ici le 15 décembre 2026.**

### 1. Tester avant de dépenser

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

### 2. Le compte à rebours (du 26 nov. 2026 au 15 janv. 2027)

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

### 3. Le jour J : vendredi 15 janvier 2027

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

### 4. Les 30 premiers jours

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

_The panel is simulated buyers and the numbers are projections from your inputs. Confirm demand with real customers and costs with real quotes before you spend. Not financial, legal or tax advice._
