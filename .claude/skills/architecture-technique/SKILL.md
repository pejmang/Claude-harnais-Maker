---
name: architecture-technique
description: Méthode du CTO pour les choix techniques d'un MVP (stack, données, sécurité, conformité, coûts).
---

# Architecture

`05-architecture.md` contient : contraintes ; 2 options comparées et le choix ; stack ; composants et flux ; modèle de données ; sécurité (menaces principales, authentification, secrets) ; données personnelles et réglementation du périmètre (RGPD, AI Act ou équivalent local si concerné) ; estimation du coût d'exploitation sourcée ; stratégie de test ; dette acceptée.

Principes :
- La solution la plus simple qui tient le MVP. Peu de dépendances, toutes maintenues.
- Le MVP tourne et se teste en local, sans compte ni clé payante. Les services externes sont simulés derrière une interface, et la simulation est signalée.
- Aucun secret dans le code. Fournir `.env.example` avec des valeurs factices.
- Données de test fictives uniquement.
