# Toile — contexte projet (passation pour Claude Code)

> Fichier de reprise. À lire en premier. Rédigé le 26 nov. 2026 à partir des sessions de brainstorming et de prototypage.

## 1. Le produit

**Toile** : app mobile (iOS + Android) de **coloriage par numéros**, **sans pub**, centrée sur des **illustrations d'artistes indépendants**, en particulier dans le **style animé**.

- **Pourquoi celle-là** : parmi toutes les idées d'app explorées, c'est le meilleur compromis entre « pas trop dure à faire », « publiable sur les stores » et « potentiellement rentable ». C'est une catégorie mobile qui a fait ses preuves (Happy Color, Pixel Art, Lake). Board Founder : 4,7/10, 3 « FUND IF ».
- **Différenciation** :
  - **Sans pub.** C'est la plainte n°1 contre les leaders, dont les revenus viennent à 71–73 % de la pub.
  - **Achat à l'unité**, alors que les concurrents passent par des abonnements.
  - **Artistes indés mis en avant** : fiche artiste et lien vers leur compte.
  - **Niche style animé** et **marché francophone**.
- **Monétisation visée** : coloriages gratuits quotidiens + **packs d'artistes à ~2,99 €** (50 % reversés à l'artiste). En v1, un seul modèle payant.
- **Concurrents à surveiller** :
  - **Pixquare Colors** : pixel art d'artistes, sans pub, achat unique 9,99 $.
  - **Lake** : artistes indés, mais en coloriage libre et par abonnement.
  - **Happy Color** et **Pixel Art (Easybrain)** : leaders financés par la pub.

## 2. Règle de droits (non négociable)

- **Interdit dans l'app** : personnages ou visuels d'animés sous licence (Dragon Ball, Death Note, One Piece…), fan art de ces séries, images générées par IA qui imitent une série, et images récupérées sur Pinterest. Le risque : retrait de l'app des stores et mise en demeure.
- **Autorisé** :
  - des illustrations **originales** dans le style animé, signées par des artistes avec leur accord (contrat) ;
  - des œuvres **CC0 / domaine public**, comme Paris Musées, en catalogue gratuit d'appoint.
- Les images DBZ et Death Note utilisées pendant le prototypage ont servi **uniquement de tests privés** du pipeline. Elles ne doivent **jamais** entrer dans le repo ni dans l'app.
- Pinterest sert à **trouver des artistes** et repérer les styles populaires, jamais comme source d'images.

## 3. Le pipeline de conversion image → coloriage (validé en prototype)

Module : **`pipeline/`** (Python, OpenCV + scikit-learn + SciPy + Pillow). Une fonction par étape, paramètres dans `pipeline/config.py` (dataclass `Config`), enchaînement dans `pipeline/core.py`.

| fichier | rôle |
| --- | --- |
| `lineart.py` | `extract_lineart` (trait détecté, pupilles, filtre de textures), `load_lineart` (calque fourni) |
| `regions.py` | `build_regions` (frontières d'ombre, cases), `split_painted_regions` (hybride), `fill_gaps` |
| `palette.py` | `build_palette` (médiane Lab, k-means pondéré √aire, fusion < 10) |
| `labels.py` | `place_labels` (max de la transformée de distance, taille du chiffre) |
| `levels.py` | `merge_small` (niveaux facile / moyen / difficile) |
| `export.py` | `export` (regions.json, template, preview, palette), `region_path` (contours exacts) |

```bash
pip install opencv-python scikit-learn scipy pillow numpy
python -m pipeline input.png out_dir [--colors 20] [--width 1000] [--no-shading] [--lineart calque.png]
python scripts/paint_hybrid.py input.png out_dir [n_colors] [width] [shading]   # ancienne commande, toujours valable
python -m unittest discover -s tests -v                                       # tests (PIPELINE_CC0=1 : + estampe CC0)
```

### Méthode hybride (la bonne)
1. **Extraction du trait.** Seuil adaptatif sur les niveaux de gris, plus les pixels très sombres. Les grands aplats noirs (fond, cheveux) sont exclus du trait par ouverture morphologique 9×9, et les poussières de moins de 30 px sont retirées.
2. **Frontières d'ombre (cel-shading).** Canny sur les canaux Lab, pour que les ombres sans trait deviennent des cases à part.
3. **Cases = espaces fermés entre les traits** : composantes connexes en 4-connexité. Les cases de moins de 40 px sont absorbées.
4. **Hybride.** Les grandes cases (≥ 2500 px) sans trait mais à forte variance de couleur (écart-type Lab > 9), c'est-à-dire ciel, nuages, glace, sont **redécoupées par couleur** (k-means Lab + filtre médian). Les morceaux de moins de 180 px sont refusionnés avec le voisin de la même case parente.
5. **Couleur par case** = médiane Lab de la case, puis k-means pondéré par l'aire pour obtenir la palette. Les couleurs à distance Lab < 10 sont fusionnées (indiscernables à l'œil). Les numéros vont du plus clair au plus foncé.
6. **Numéro placé** au point le plus éloigné des bords (transformée de distance). Pas de numéro si la case est trop étroite : l'app l'affichera au zoom.

### Zones de texture et fusions (27 nov. 2026)
- **Zones de texture** (`pipeline/texture.py`) : là où le trait est à la fois dense en encre (> 25 % sur une fenêtre de 31 px) ET fait de traits distincts (> 0,12 passage trait/fond par px), ce sont des hachures (herbe, motifs). Le trait y reste dessiné mais n'est plus une barrière ; la zone est découpée par couleur. Le second critère évite de prendre un contour épais pour de la texture. Zones < 4000 px² ignorées (yeux, signatures).
- **Fusion par-dessus trait fin** (`pipeline/merge.py`) : deux cases voisines de même couleur séparées par un trait d'encre ≤ 3 px n'en font qu'une. Un trait plus épais sépare toujours.
- **Taille minimale** : rayon inscrit ≥ `MIN_TAP` = 6 mm de diamètre au zoom max de l'app (×12, écran de 360 pt) ≈ 4,4 px pour 1000 px. Sinon fusion avec la voisine de même couleur, à défaut la plus proche en Lab.
- **Une seule version par œuvre, avec son niveau calculé** (`difficulty: {level, cells, median_radius}` dans `regions.json`). Seuils pour 1000 px de large :
  - **Facile** : ≤ 150 cases ET rayon inscrit médian ≥ 12 px (~5-8 min, presque sans zoom) ;
  - **Moyen** : ≤ 350 cases ET rayon médian ≥ 8 px (~10-20 min, zoom ponctuel) ;
  - **Difficile** : le reste, **plafonné à 500 cases** : au-delà, le pipeline relève la taille minimale jusqu'à passer sous le plafond.
  - Le rayon médian est **pondéré par l'aire** (27 nov.) : les fines bandes (marges, bordures) ne faussent plus le niveau.
  - Plancher : rayon ≥ `MIN_TAP` (6 mm au zoom max). Plancher + plafond = des niveaux proches, aucune œuvre extrême.
  - Catalogue au 27 nov. : facile = Mandala, Vagues, Arabesques ; moyen = Vitrail, Sekigahara, Suhara ; difficile = Kutsukake.
- Avant / après sur Suhara (niveau difficile) : **974 → 307 cases**, couleur 6 (vert de l'herbe) **159 → 29 cases**, cases sans numéro 317 → 0.

### Sorties
| Fichier | Contenu |
| --- | --- |
| `template.png` | Le modèle : trait du dessin en noir, limites des cases en gris clair, numéros (rendu ×2) |
| `preview.png` | Le rendu final colorié |
| `palette.png` | La légende numérotée |
| `lineart.png` | Le trait seul |
| `regions.json` | **Les données pour l'app** : `{width, height, palette: {num: "#hex"}, lineart, difficulty, regions: [{id, color, label: {x, y, size}, path}]}`. `path` = contour SVG exact de la case (trous inclus, règle evenodd) ; `label.size` = taille conseillée du chiffre en px image, **0 = pas de numéro** (rayon libre < 3 px) |
| `lines.png` | Le trait seul en PNG transparent (2×), superposé aux cases dans l'app |

### Résultats des tests
- Le premier Goku donne ~390 cases, la scène de groupe ~580 cases. Environ 15 s par image.
- **Ça marche bien sur** des illustrations claires avec des aplats francs et un trait net, ce qui est typique du style animé.
- **Ça marche mal sur** les images très sombres ou texturées : trop de nuances de noir quasi identiques.

### Historique des méthodes
- `paint_by_number.py` (v1) : quantification couleur seule. Elle devine les formes et perd les détails des visages. **Abandonnée.**
- `paint_by_lines.py` (v2) : traits seuls. Excellente sur les personnages, mais elle écrase les décors peints. Remplacée par l'hybride.

### Échantillons
- `samples/cc0-suhara/` : Utagawa Kuniyoshi, *Suhara : Narihira et Dame Nijō* (1852), musée Cernuschi, **CC0 Paris Musées**. Source HD et cartel inclus. Premier coloriage réel intégré à l'app.
- `samples/cc0-sekigahara/` : Utagawa Kuniyoshi, *Sekigahara : Hanaregoma Chōkichi et Nuregami Chōgorō* (1852), lutteurs en combat, musée Cernuschi, **CC0 Paris Musées**.
- `samples/modernes/` : œuvres modernes CC0 du **Cleveland Museum of Art** (API Open Access, sans clé : `openaccess-api.clevelandart.org/api/artworks/?q=...&cc0=1&has_image=1`). Artistes morts avant 1956, donc domaine public aussi en Europe : Mondrian, Arthur Wesley Dow, Hiroshi Yoshida, Klee. 6 retenues, plafonnées à 70 cases (`--max-cells 70`). Tri : `samples/modernes/tri.json`, planche `planche.jpg`. Kawase Hasui († 1957) : pas avant 2028.
- Ne mettre dans `samples/` **que** des images CC0 ou sous contrat.
- Pour le public « style animé » : les estampes de guerriers de Kuniyoshi (musha-e) sont l'équivalent libre de droits du shōnen.

### Tests
`tests/test_pipeline.py` dessine par code une illustration (visage, pupilles, cheveux noirs, ombre sans trait, ciel peint, pierre fissurée, calligraphie) et vérifie : fichiers produits, format JSON, **chaque pixel dans exactement une case** (d'après le seul `regions.json`), pupilles gardées, cheveux non pris pour du trait, fissures filtrées, calligraphie gardée, ciel redécoupé, numéros dans leur case, palette du clair au foncé, option `--lineart`. Sorties dans `tests/output/`.

### TODO pipeline
- [ ] **Règle visages** : les petits visages en arrière-plan perdent leurs détails (yeux). Il faut détecter ces zones et y baisser les seuils.
- [x] **Pupilles et petites taches noires** gardées comme cases (fait le 27 nov. 2026) : taches sombres, rondes (circularité ≥ 0,5) et pleines, retirées du trait et entourées d'une barrière.
- [x] **Textures et fissures** filtrées (27 nov. 2026) : on retire les composantes de trait courtes (< 60 px) ET plus claires que l'encre (teinte moyenne > 75) ET fines (< 1,6 px), en zigzag ou en tache. Un petit trait foncé (signature, caractère) est toujours gardé. Heuristique : à surveiller sur de nouvelles images.
- [x] **Exporter les contours des cases** en chemins SVG dans `regions.json` (fait le 26 nov. 2026). Les cases voisines partagent exactement leur frontière. Depuis le 27 nov. 2026, les contours suivent les bords des pixels (traceur maison au lieu de `findContours`) : la partition est **exacte** avec `path_eps = 0`, testée pixel par pixel.
- [x] ~~Trois niveaux par œuvre~~ (26 nov.) remplacés le 27 nov. par **une version par œuvre + niveau calculé** (voir plus haut).
- [x] Option **`--lineart calque.png`** : calque de trait fourni par l'artiste (PNG transparent ou noir sur blanc), sans détection ni filtre.
- [ ] Critères à donner aux artistes : illustrations lumineuses, couleurs distinctes, trait fermé.

## 4. Prochaine étape : l'app

**Objectif immédiat** : un squelette d'app qui charge un `regions.json` et permet de **toucher une case pour la colorier**.

Stack suggérée : **React Native (Expo)** ou **Flutter**. Rendu en Skia (`@shopify/react-native-skia`) ou en SVG.

### Périmètre v1
1. Écran catalogue : une grille de coloriages, avec 20 œuvres CC0 gratuites au départ.
2. Écran coloriage :
   - le modèle, avec zoom et déplacement ;
   - la palette en bas ;
   - un tap sur une case remplit la case si c'est la bonne couleur ;
   - les cases de la couleur sélectionnée sont mises en surbrillance ;
   - les numéros apparaissent au zoom.
3. Progression sauvegardée en local.
4. Écran de fin : l'œuvre terminée et la **fiche artiste**.
5. **Ni compte ni paywall avant le premier coloriage terminé.**
6. Ensuite : un premier pack payant (achats intégrés), puis une sortie sur TestFlight et le Play Store.

### Planning visé
- **Semaine 1** : pipeline stabilisé sur des images autorisées, avec export des polygones.
- **Semaines 2 à 4** : l'app (catalogue, coloriage, sauvegarde).
- **Semaines 5 et 6** : un pack payant et la publication en bêta.

## 5. Conditions du board à garder en tête
- Recruter 3 à 5 artistes **à la main** avant d'automatiser, et obtenir des engagements de promo ou des préventes.
- Un lien tracké par artiste pour tester le canal d'acquisition, avec un seuil fixé à l'avance.
- Calculer le coût de production d'un pack avant de fixer le prix.
- Résiliation en un tap, affichée comme une garantie (si un abonnement arrive un jour).

## 6. La fondatrice
Sly (Sandara Ly) est développeuse full stack et ancienne technicienne en électronique. Elle travaille en solo et veut **avancer en codant** et sortir vite une v1 sur les stores. Échanges en français.

## 7. Pivot Bold & Easy (28 nov. 2026)

L'app s'appelle désormais **PinchColor**. Après le panel (Bold & Easy grand public à 2,99 € : 0/20 ; « le gratuit du jour suffit »), l'offre retenue :

- **Gratuit** : le coloriage du jour (rotation sur le catalogue) + 4 œuvres découverte (`free: true` : coin lecture, chat, montgolfière, vitrail).
- **Accès à vie 4,99 €**, une seule fois : tout le catalogue + les **versions détaillées** (3 à 4× plus de cases). Promesse : jamais de pub, jamais d'abonnement.
- **« Encore un ? »** sur l'écran de fin : version détaillée de l'œuvre (ou écran d'accès) et coloriage suivant jouable.
- **Achat SIMULÉ** (`app/src/lib/access.ts`, clé AsyncStorage `pinch:lifetime`), écrit tel quel à l'écran. À remplacer par un vrai achat intégré + « Restaurer » avant toute publication.
- Thèmes : Scènes cosy, Chats & animaux, Vitraux & mandalas, Nature & évasion.

### Contenu
- `scripts/make_bold.py` dessine par code des illustrations **originales** (chat, tasse, maison, fleurs, montgolfière, poisson) + les abstraits de `make_abstract.py`. Chaque œuvre sort en deux versions dans `samples/bold/<id>/{easy,detail}/` : easy (trait 11 px, ~20-40 cases), détaillée (zones > 50 000 px² subdivisées en Voronoï, ~95-190 cases). Les détails (yeux, moustaches) sont du trait « encre », pas des cases.
- **Scènes cosy** (`scripts/bold_scenes.py`, 28 nov.) : coin lecture, serre, sieste, cuisine gourmande. Le style s'inspire des cahiers de coloriage « bold & easy » : gros trait noir, intérieurs chargés d'objets, perso et chats aux yeux fermés, détails à l'encre (étincelles, nervures, lignes de texte). Ce sont des compositions originales : on ne recopie jamais une page existante. Facile : 45-80 cases. Détaillée : murs, sols et placards en papier peint à losanges (`subdivide_diamonds`), ~240-270 cases. `python scripts/make_bold.py samples/bold lecture serre` ne régénère que ces ids.
- **Pas de couleur imperceptible** (1er déc.) : une case vide est blanche, donc une couleur blanche ou quasi blanche (ΔE < 10 avec le blanc) ne se voit pas une fois posée. `python scripts/fix_pale_colors.py app/src/data/artworks/*.json` corrige les palettes :
  - chaque couleur concernée garde sa teinte, foncée juste assez pour se voir (ΔE ≈ 11 ; le blanc pur devient l'ivoire `#EBE4D9`) ;
  - elle fusionne avec une couleur voisine si elle en devient indiscernable (ΔE < 5) ;
  - les couleurs encore très pâles (ΔE < 11,5) prennent les **derniers numéros**.
  Le script est idempotent : **à relancer après chaque régénération des œuvres**.
- App : `app/src/data/artworks/<id>.json` et `<id>-detail.json`, traits dans `app/assets/artworks/`.
- Les œuvres japonaises (Kuniyoshi) et le thème « Modernes » ont été retirés de l'app ; la section teaser « Artistes indépendants » aussi.

### App
- Routes : `/color/[id]?v=detail`, `/done/[id]?v=detail`, `/unlock?from=<id>` (modal). `canPlay(artwork, version, unlocked)` dans `catalog.ts` décide de l'accès ; l'écran de coloriage redirige vers `/unlock` si verrouillé.
- Progression par version : clés `pinch:progress:<id>:<easy|detail>` et `pinch:meta:<id>:<v>` (les anciennes progressions ne sont plus lues).
- Splash (`scripts/make_splash.py`, 1er déc.) : façon couverture de cahier bold & easy. Fond pêche à pois, gros titre « PINCH / COLOR » contouré (COLOR une couleur par lettre), ruban « coloriage par numéros », autocollants détourés de nos œuvres easy (décor = cases qui touchent le bord, retiré ; bordure blanche + contour et ombre d'encre), le chat au centre à moitié colorié avec ses numéros, feutre, étincelles. `logo.png` (splash natif Android) = le titre seul. À relancer après une régénération des œuvres.

## 8. Coloriage libre (28 nov. 2026)

PinchColor n'est plus un coloriage par numéros : **plus aucun numéro**, on pose **n'importe quelle couleur dans n'importe quelle case**.
- Palette : « Couleurs de l'œuvre » (la palette d'origine, comme suggestion) ou « Toutes les couleurs » (nuancier de 40 couleurs, `ALL_COLORS` dans `Palette.tsx`), plus une **gomme** et un bouton **annuler**.
- **Pas de remplissage au toucher** : un tap ne fait rien, on colorie uniquement au pinceau.
- **Pinceau** (28 nov.) : un doigt posé sur une forme et qui glisse peint des coups de pinceau (38 pt à l'écran) **découpés au contour de cette forme**, impossible de déborder ; au lever du doigt, la forme se remplit entièrement depuis le dernier point. Doigt posé hors du dessin = déplacer ; deux doigts = zoom/déplacement (abandonne le coup de pinceau en cours). L'ancien « appui long + glisser sur plusieurs cases » est supprimé.
- Zoom à deux doigts : les événements à un doigt sont ignorés (« zoom rapide » Android = double-tap + glisser, qui inversait le sens du zoom), ré-ancrage quand le nombre de doigts change.
- C'est l'utilisateur qui décide quand c'est fini (bouton **Terminer**, mis en avant quand toutes les cases sont coloriées). Le récap montre **sa** version ; « Retoucher mes couleurs » rouvre le coloriage.
- Sauvegarde : `pinch:free:<id>:<v>` = `{idCase: "#hex"}` et `pinch:free-meta:<id>:<v>` (temps, `completedAt`). Les anciennes sauvegardes par numéros sont ignorées.
- Les vignettes d'aperçu (écran d'achat, « Encore un ? ») montrent les couleurs d'origine (`ArtworkView reference`).
- Le pipeline produit toujours `label` et `palette` dans `regions.json` : la palette sert de suggestion, les `label` ne sont plus utilisés par l'app.

## 9. Retour aux numéros + sensation feutre (30 nov. 2026)

Le coloriage par numéros reste la catégorie la plus recherchée (ex. Brésil) : on prend ce trafic avec le format attendu et on se distingue par la niche **bold & easy cosy** et la **sensation feuille + feutre**. Le mode libre (section 8) est **mis de côté** (tag git `mode-libre`), il reviendra plus tard. Le LoRA attend un dataset.

- **Numéros** : on choisit un numéro dans la palette, un tap remplit la case si c'est le bon (sinon « toc » + vibration). Les cases du numéro choisi sont en surbrillance (couleur à 28 %). Les numéros (`label`) sont dessinés en couches par taille qui apparaissent en fondu quand le chiffre dépasse ~7 pt à l'écran. Un doigt qui glisse déplace, deux doigts zooment.
- **Palette** (`Palette.tsx`) : pastilles numérotées, barre de progression par couleur, coche quand elle est finie ; passage automatique au numéro suivant. Plus de gomme, d'annuler ni de nuancier libre.
- **Remplissage au feutre** (`ColoringCanvas.tsx`, `feltStrokes`, remplace le pinceau le 30 nov.) : la case se remplit toute seule en hachures de feutre en zigzag, en partant du côté touché : diagonale « / » pour une case trapue, dans le sens de la longueur pour une case allongée. Pointe de ~15 pt à l'écran, jusqu'à 22 traits. L'encre est à 78 % en `multiply` : elle fonce où les traits se chevauchent. Puis l'encre « sèche » : fondu vers la couleur unie sur les 22 derniers % de l'animation. Durée **0,5 s**, plus pour une grande case (jusqu'à 1,4 s). **Grain papier** : `FractalNoise` désaturé en multiply sur tout le dessin.
- **Son du remplissage : un seul feutre continu** (`feel.ts`). La boucle `marker_loop.wav` (2,7 s) est tirée de `marker_sound.mp3` par `scripts/make_marker_loop.py`, qui isole les 6 tracés et les enchaîne avec des fondus. L'enregistrement vient de freesound_community via Pixabay : **licence à vérifier et archiver avant publication**.
  - **Volume** : il suit l'activité. Il monte en 60 ms au premier tap, continue sans redémarrer aux taps suivants (+10 % au plus), puis retombe en 220 ms à la fin de la dernière hachure.
  - **Silence pendant le séchage de l'encre** (les 22 % finaux de l'animation, `HATCH_PART`).
  - **Variations** : le point de départ dans la boucle change à chaque reprise ; la vitesse et la hauteur dépendent de la taille de la case (grande case : plus lent et plus grave).
- **Taps rapides** (`ColoringCanvas.tsx`) : aucune file d'attente. Si deux taps sont à moins de 300 ms, l'animation est raccourcie (×0,7, au moins 0,35 s). Au plus 6 animations en même temps : les plus anciennes finissent d'un coup.
- **Récompenses calées sur l'image** : `onFillDone` signale que l'encre d'une case a séché.
  - **Couleur terminée** : les bulles sonnent quand l'encre de la dernière case de la couleur a séché, et le feutre baisse de moitié pendant 600 ms.
  - **Œuvre terminée** : la dernière encre sèche, puis 300 ms de silence, puis l'arpège. L'écran de fin arrive 900 ms plus tard, avec une sécurité à 2,6 s.
  - **« Toc »** : un toutes les 150 ms au plus.
- **Vibrations** : une limite commune d'une toutes les 80 ms (140 ms si plusieurs cases s'animent). Un impact léger seulement au premier tap d'une série.
- **Réglages** : modale `/settings` (Sons, Vibrations, bouton « Essayer »), ouverte par le bouton à notes dans l'en-tête du coloriage.
- **Sons** (`scripts/make_sounds.py` → `app/assets/sounds/`, synthétisés, libres de droits) : 4 griffonnages de feutre (`felt()` : allers-retours, grains de friction, couinement de la pointe ; variantes `asmr` (défaut, la pointe effleure la feuille, gestes lents) / `feutre` / `marqueur` / `doux`, anciens pinceaux via `--brush soft`), couleur terminée en son ASMR (`--chime bulles` par défaut : deux bulles qui éclatent ; aussi `pop`, `bouchon`, `carillon`), arpège œuvre terminée, « toc » mauvais numéro. **Vibrations** à chaque demi-tour du feutre (7 au plus). Module `app/src/lib/feel.ts` (réglages `pinch:feel` = `{sound, haptics}`, pas encore d'écran de réglage).
- **Fin automatique** quand la dernière case est remplie (plus de bouton Terminer), 1,2 s après, vers `/done`.
- Sauvegarde : `pinch:num:<id>:<v>` et `pinch:num-meta:<id>:<v>` (les sauvegardes `pinch:free:` sont conservées pour le mode libre).

## 10. Direction visuelle « Bold & Easy » (30 nov. 2026)

L'UI reprend l'univers des couvertures de cahiers bold & easy (inspiration de style, jamais de copie) : fond crème `#FFF7EC`, **contours d'encre** `#1E1B18` de 2,5 pt, **ombres pleines décalées** (4 pt, façon autocollant), **pastels** (pêche, ciel, menthe, lavande, beurre, rose ; un par thème : `themeColor`), police **Fredoka** (OFL, `@expo-google-fonts/fredoka`), petits doodles Ionicons.
- Briques dans `app/src/components/ui.tsx` : `BoldBox`, `PressBox` (s'enfonce dans son ombre au toucher + vibration), `BoldButton` (texte encre sur corail, ≥ 48 pt), `OutlineText` (lettres contourées pour les titres courts), `Sticker`, `Doodle`, `ProgressBar`.
- UX : texte ≥ 4,5:1, zones tactiles ≥ 44 pt, libellés d'accessibilité sur les cartes et boutons ; avec une police chargée, ne pas mettre de `fontWeight`.
- Galerie (« Ma galerie ») : œuvres sous passe-partout sur un mur teinté par leur couleur dominante, ruban de couleurs pondéré par la surface des cases (`lib/colorStats.ts`).
- Le fonctionnement du zoom/pinch de l'écran de coloriage est validé : les changements de style n'y touchent pas.
- Le splash (`SplashIntro`) est dans ce style depuis le 1er déc.
