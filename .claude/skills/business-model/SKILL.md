---
name: business-model
description: Méthode pour construire et noter un business model (proposition de valeur, revenus, unit economics, go-to-market, grille de validation).
---

# Business model

## Contenu obligatoire de `02-business-model.md`
1. Problème, client cible prioritaire (un seul segment de départ), alternative actuelle.
2. Proposition de valeur et différenciation face aux concurrents nommés.
3. Lean canvas complet.
4. Revenus : modèle, grille de prix, justification par les prix observés.
5. Unit economics et prévision à 3 ans : fournir les **entrées** dans `02-finance.json` (format ci-dessous). Les résultats viennent uniquement de `02-finance.md`, produit par le script. Ne jamais calculer ou corriger ces chiffres à la main.
6. Offre : voir « Construction de l'offre ».
7. Go-to-market : 100 premiers clients (B2C : 1 000 premiers utilisateurs), canaux, coût.
8. Défendabilité, risques, conditions d'abandon.
9. Les 5 hypothèses à tester sur le terrain, avec protocole et seuil de réussite.

## Entrées financières (`02-finance.json`)
Suivre exactement le format de `outils/exemple_finance.json`, dont les valeurs sont fictives et ne doivent pas être reprises.
- Champs : `devise`, `investissement_initial`, `tresorerie_disponible`, `couts_fixes_mensuels` (avec `libelle`, `a_partir_du_mois`), et les scénarios `bas`, `central`, `haut`.
- Par scénario : `arpu_mensuel` (revenu moyen par client actif et par mois), `marge_brute` (entre 0 et 1), `cac`, `churn_mensuel` (entre 0 et 1, supérieur à 0), `nouveaux_clients_par_mois` (3 valeurs, une par année).
- Chaque donnée porte `valeur`, `statut` (`SOURCÉ`, `ESTIMÉ`, `HYPOTHÈSE`) et `justification` ; `SOURCÉ` exige une `url`.
- `tresorerie_disponible` : 0 si aucun budget n'est connu.
- Les coûts fixes incluent les salaires, ceux des fondateurs compris.
- Revenu non récurrent (transaction, achat ponctuel) : le ramener à un revenu mensuel moyen par client actif et expliquer la conversion. Si le modèle ne s'y prête pas, le dire dans le dossier.

## Construction de l'offre
1. Lister les obstacles du client avant, pendant et après l'achat (dossier marché et panel simulé).
2. Pour chacun : réponse, valeur pour le client (1 à 5), coût de livraison (1 à 5). Garder forte valeur et faible coût.
3. Composer : le cœur décrit par son résultat, au plus 3 compléments levant chacun une objection, une garantie dont le coût figure dans les entrées financières, une urgence seulement si elle est réelle.
4. Dire ce qui est retiré et pourquoi. Aucune promesse non livrable, aucun faux témoignage, aucune fausse rareté.

## Grille de validation (sur 100)
| Critère | Points |
|---|---|
| Douleur prouvée et fréquente | 20 |
| Marché accessible suffisant | 15 |
| Différenciation crédible | 15 |
| Disposition à payer étayée | 15 |
| Unit economics cohérents (scénario bas compris) | 15 |
| Canal d'acquisition réaliste | 10 |
| MVP faisable en périmètre réduit | 10 |

Critères éliminatoires : activité illégale ou non conformable sur le périmètre ; aucune source sur la douleur ; verdict `ÉLIMINÉ` du calcul (LTV/CAC central inférieur à 1).

Verdict `SOUS CONDITIONS` du calcul (notamment LTV/CAC central entre 1 et 3, repère à ajuster au secteur avec justification) : le dossier ne peut être validé que si chaque raison affichée a une condition écrite avec indicateur, seuil, échéance et seuil d'arrêt.

Les réponses du panel simulé ne rapportent aucun point et ne prouvent ni la douleur ni la disposition à payer.

La note mesure la solidité du dossier sur pièces. Elle ne prouve pas la demande.
