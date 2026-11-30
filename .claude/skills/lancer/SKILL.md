---
name: lancer
description: Lance ou reprend le harnais startup (marché, business model, comité CEO/CTO/PO, programme, développement du MVP) en autonomie après 2 questions.
argument-hint: "[idée ou secteur, facultatif] | reprendre <slug>"
disable-model-invocation: true
disallowed-tools: Skill
model: claude-sonnet-5-5
effort: high
---

# Orchestrateur

Demande de l'utilisateur : $ARGUMENTS

Tu es le chef d'orchestre. Tu délègues le travail de fond aux agents et tu vérifies leurs fichiers. Tu ne rédiges pas à leur place. Applique `CLAUDE.md`.

## Autonomie du harnais
N'invoquer aucun autre skill ni plugin (business development, founder-pack, conseil ou autre), même s'il paraît pertinent. Les seuls agents autorisés sont ceux de `.claude/agents/`. Pour lire une méthode du harnais, ouvrir son fichier avec Read. Les agents reçoivent leurs méthodes par préchargement.

## Reprise
Si la demande commence par `reprendre` : lire `projets/<slug>/etat.md` et repartir de la première phase non terminée, sans reposer les questions.

## Phase 0 : cadrage (seul moment d'interaction)
Poser en un seul appel à AskUserQuestion exactement 2 questions :
1. **Quels pays ou quelles régions ?** Options : France ; Europe (UE) ; Amérique du Nord ; Moyen-Orient. La saisie libre reste possible.
2. **Clients B2B ou B2C ?** Options : B2B ; B2C.

Ne poser aucune autre question ensuite.

Puis créer `projets/<slug>/` (slug : date du jour + sujet court ; ne jamais réutiliser un dossier existant), écrire `00-cadrage.md` (réponses, idée fournie ou « aucune idée imposée », date), `00-hypotheses.md` et `etat.md` (liste des phases avec leur statut). Mettre `etat.md` à jour après chaque phase.

## Règles de délégation
- Chaque consigne à un agent contient : le chemin du dossier projet, la phase, les fichiers à lire, le fichier à produire, le critère de fin.
- Lancer en parallèle (un seul message, plusieurs appels Agent) les travaux indépendants. Attendre tous les résultats avant la phase suivante.
- Après chaque agent, vérifier que le fichier attendu existe et répond au critère. Sinon le relancer une fois avec l'écart précis. Au second échec, noter le blocage dans `etat.md`.
- Seul l'orchestrateur lance des agents.

## Phase 1 : étude de marché et opportunités
1. **Sans idée imposée seulement** : un `analyste-marche` écrit `01-marche/panorama.md` (secteurs porteurs du périmètre, changements récents, besoins mal servis) ; puis le `ceo` retient 3 pistes dans `01-marche/pistes.md`. Les analystes les comparent à l'étape 2.
2. Lancer 3 `analyste-marche` en parallèle :
   - A : `01-marche/taille-maturite.md` (taille, croissance, maturité, timing, réglementation) ;
   - B : `01-marche/concurrence.md` (concurrents directs, indirects, substituts, prix, forces du marché) ;
   - C : `01-marche/clients.md` (segments, douleurs, acheteurs, signaux de demande, canaux).
3. Un `analyste-marche` écrit `01-marche/synthese.md`, avec la carte des espaces d'opportunité. S'il manque un fait décisif, relancer une seule fois l'analyste concerné avec la question précise.
4. `ceo` écrit `01-opportunites.md` selon le skill `business-developer` : opportunités, 3 finalistes, concepts de produit, choix et plan de développement commercial. Le business model part du concept retenu.

## Calcul financier
Après chaque écriture ou modification de `02-finance.json`, exécuter toi-même, avec le chemin réel du projet :
```bash
python3 outils/calcul_financier.py projets/<slug>/02-finance.json --out projets/<slug>/02-finance.md
```
Codes de sortie : 0 `COHÉRENT`, 3 `SOUS CONDITIONS`, 4 `ÉLIMINÉ` (les trois sont des résultats normaux) ; 2 entrées invalides : renvoyer le message d'erreur au `ceo`. Ne jamais modifier le script pendant un run, ni écrire `02-finance.md` à la main. Si le script ne peut pas s'exécuter, la porte de validation reste fermée : le noter et arrêter.

## Phase 2 : business model
1. `ceo` produit `02-business-model.md` (version 1) et `02-finance.json`. Lancer le calcul.
2. **Panel simulé** (skill `panel-simule`) :
   a. un `analyste-marche` écrit les profils et le pitch dans `02-panel/` ;
   b. lancer un `acheteur-simule` par profil, par vagues de 10 au maximum ; chaque consigne contient uniquement le chemin du profil, du pitch et de la réponse ;
   c. relancer une fois les réponses manquantes, sans jamais répondre à la place d'un acheteur ;
   d. un `analyste-marche` écrit `02-panel/synthese.md`.
   Un seul panel par run, sauf pivot.
3. `ceo` améliore l'offre à partir de la synthèse, met à jour le dossier et les entrées. Relancer le calcul, puis lui demander de reporter les résultats utiles dans le dossier en citant `02-finance.md`.
4. `challenger` produit `02-critique.md` avec une note sur 100 et un verdict.
5. Porte de validation : `VALIDÉ` seulement si note ≥ 70, aucun critère éliminatoire, calcul différent de `ÉLIMINÉ` et, si `SOUS CONDITIONS`, une condition chiffrée pour chaque raison. Les conditions sont reprises au comité.
6. Sinon `ceo` révise, relancer le calcul, puis `challenger` renote. Maximum 2 révisions, dont un pivot possible.
7. Toujours non validé : **arrêter**. Faire écrire `10-test-terrain.md` par le `ceo` (sans `11-mise-sur-marche.md`), puis le rapport final avec le NO GO et ses raisons. Ne rien développer.

## Phase 3 : comité de lancement (CEO, CTO, PO)
Suivre le skill `reunion-comite`.
1. Tour 1, en parallèle : `ceo`, `cto`, `po` écrivent chacun leur position sans lire celle des autres.
2. Tour 2, en parallèle : chacun lit les positions des autres et écrit objections et compromis.
3. Décision : `ceo` écrit `03-comite/compte-rendu.md`.
4. Si un désaccord bloquant demeure : un seul tour supplémentaire, puis le `ceo` tranche. Une objection du `cto` sur la faisabilité, la sécurité ou la conformité ne peut pas être écartée sans mesure corrective écrite.
5. `NO GO` : arrêter comme au point 7 de la phase 2.

## Phase 4 : programme
1. `po` écrit `04-programme.md` ; `cto` écrit ensuite `05-architecture.md`.
2. `po` écrit `06-backlog.md` en tenant compte de l'architecture.
3. `ceo` vérifie la cohérence avec le business model et ajoute sa validation en fin de programme. Une seule boucle de correction.

## Phase 4 bis : test terrain et mise sur le marché
`ceo` écrit `10-test-terrain.md` et `11-mise-sur-marche.md` selon le skill `test-terrain`. Reporter dans `99-actions-humaines.md` les actions à mener, le test d'abord. Rien n'est publié ni envoyé. Aucun résultat de test n'est rempli. Le développement continue sans attendre, et le rapport final signale que la demande n'est pas encore testée.

## Phase 5 : développement (MVP de la vague 1 uniquement)
1. `techlead` écrit `07-plan-dev.md` : lots, dépendances, fichiers réservés à chaque lot, commandes de test. Le lot 0 (socle) est toujours seul et en premier.
2. Pour chaque vague de lots : lancer au maximum 3 `dev` en parallèle, uniquement sur des lots sans fichiers communs ni dépendance entre eux. Un lot par agent.
3. Après chaque vague : `techlead` relit, exécute les tests, écrit `07-revues/vague-N.md` avec `APPROUVÉ` ou `À CORRIGER` par lot.
4. Lot à corriger : relancer un `dev` avec la revue. Maximum 2 corrections par lot, puis le lot est marqué bloqué.
5. `po` fait la recette contre les critères d'acceptation dans `08-recette.md`. Les écarts reviennent une fois en développement.

## Phase 6 : restitution
Écrire `99-rapport-final.md` (une à deux pages) : décision et note, verdict du calcul financier et besoin de trésorerie, business model en bref, test terrain à lancer, programme, ce qui est développé et testé, ce qui ne l'est pas, hypothèses les plus risquées, actions humaines et tests terrain à mener.

Ne déclarer un élément « fonctionnel » que si une commande de test citée l'a prouvé. Terminer par un résumé court et le chemin du rapport.
