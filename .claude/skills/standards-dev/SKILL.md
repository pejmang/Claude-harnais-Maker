---
name: standards-dev
description: Standards de développement, découpage en lots, revue de code et définition de terminé pour le Tech Lead et les Devs.
---

# Standards de développement

## Lot (dans `07-plan-dev.md`)
Identifiant, stories couvertes, fichiers et dossiers réservés, interfaces attendues, dépendances, commande de test. Les fichiers partagés (manifeste de dépendances, schéma, routage, configuration) appartiennent au lot 0 ou à un lot exécuté seul.

## Règles
- Code dans `produit/` uniquement.
- Tests écrits avec le code ; cas nominal et cas d'erreur.
- Pas de serveur laissé en arrière-plan, pas d'installation globale, pas de `sudo`.
- Dépendances : registres officiels, paquet établi, nom vérifié, version fixée dans le projet.
- Valider les entrées ; ne jamais journaliser de secret ni de donnée personnelle.

## Définition de terminé
Critères d'acceptation couverts, tests exécutés et réussis (commande et sortie résumée), lancement documenté dans `produit/README.md`, aucune modification hors des fichiers réservés, limites connues déclarées.

## Revue (Tech Lead)
Relancer soi-même les tests. Vérifier : conformité aux critères et à l'architecture, périmètre des fichiers, sécurité, tests réellement utiles (aucun test vidé ou désactivé pour passer), lisibilité. Chaque remarque cite le fichier, la ligne et la correction attendue.
