# Note du CFO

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

# Unit economics: Toile, app de coloriage par numéros, packs d'artistes à l'unité

Every number below comes from the input file. Nothing is looked up or guessed.

## One pack

| line | per pack |
| --- | ---: |
| Price | $2.49 |
| Commission store 15 % du prix HT (programme petites entreprises Apple / Google) [source publique, à vérifier] | -$0.37 |
| Part artiste : 50 % du net après commission (2,49 - 0,37) [règle du projet] | -$1.06 |
| Hébergement / téléchargement du pack [estimation] | -$0.01 |
| Contribution diffuseur artistes-auteurs, ~1,1 % de la part artiste [à confirmer, Urssaf] | -$0.01 |
| **Contribution** (what each pack leaves to pay the fixed costs) | **$1.04** (42%) |

## The margin that matters

Fixed costs: $13 a month (Apple Developer Program, 99 $/an ramené au mois [source publique] $8, Nom de domaine + page web + e-mail [estimation] $5, Build et mises à jour (Expo EAS, offre gratuite en v1) [estimation] $0, Rémunération de la fondatrice (non payée en v1) [hypothèse : 0, voir note CFO] $0).

- **Break-even: 1 packs a day.** Below that you lose money every month.
- **Profit margin at your plan** (3 a day): **36%** of every sale, after every cost.

## Year 1, month by month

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

## What if

| scenario | margin at plan | break-even a day | year 1 profit |
| --- | ---: | ---: | ---: |
| Base plan | 36% | 1 | $686 |
| Price -10% | 29% | 1 | $485 |
| Volume -20% | 35% | 1 | $518 |
| Unit costs +15% | 27% | 1 | $510 |

No red flags in these numbers. They are only as good as the inputs: check every cost against a real quote.
