# Harnais startup

**Français** · [English](README.en.md)

D'un périmètre de marché à un MVP testé en local, en autonomie après 2 questions.

Installation sur un serveur et partage : [INSTALLATION.md](INSTALLATION.md).

## Trois modes
| Commande (`/lancer` dans ce dossier, `/harnais` partout) | Usage | Déroulement |
|---|---|---|
| `/harnais <idée>` (**express**, par défaut) | Décider si l'idée mérite d'aller plus loin | 2 analystes → CEO → calcul → Challenger → test terrain, puis arrêt. 5 agents (6 avec une correction) |
| `/harnais challenge <slug> <angles>` | Tester 1 ou 2 angles d'une étude | 1 analyste par angle → CEO → calcul → Challenger → note de réponse |
| `/harnais complet <idée>` | Approfondir jusqu'au MVP | Parcours complet décrit plus bas |
| `/harnais reprendre <slug>` | Reprendre un run | `complet reprendre <slug>` approfondit un express validé |

En express et en challenge : documents plafonnés (2 000 mots au plus) avec une fiche d'une page, recherches limitées, une seule passe de rédaction, ni panel ni comité, CEO en Sonnet (ajouter `fable` à la demande pour garder Fable). Ces budgets sont des **consignes au modèle**, pas des limites techniques.

Repères : le premier run complet a pris environ 106 minutes, avec 36 agents et environ 76 millions de tokens, relectures de cache comprises, dont la moitié pour un orchestrateur lancé dans une conversation déjà très longue. **Lancer le harnais dans une nouvelle session.** Pour l'express, l'objectif est de 35 à 45 minutes et 10 à 15 millions de tokens : `[ESTIMÉ]`, non encore mesuré.

## `/harnais` : depuis n'importe quel dossier
```bash
python3 outils/installer_global.py
```
Cette commande installe `/harnais` et 8 agents `harnais-*` dans `~/.claude` (ou `$CLAUDE_CONFIG_DIR`). Ouvrir ensuite une nouvelle session dans le dossier voulu, puis taper `/harnais`, `/harnais <idée>` ou `/harnais reprendre <slug>`.

- Les résultats vont dans `harnais-projets/<slug>/` **du dossier courant**, avec un `.gitignore` pour ne pas les versionner. La reprise se fait depuis ce même dossier.
- Les agents ont pour consigne de ne pas lire ni modifier les autres fichiers du dossier courant. C'est une consigne, pas un blocage technique : pour un premier usage, préférer un dossier vide. Un `CLAUDE.md` présent dans ce dossier est aussi chargé et peut influencer le run.
- Ce dépôt reste la source : après une modification ou un `git pull`, relancer l'installation. Elle refuse d'écraser un fichier qu'elle n'a pas créé ou qui a été retouché à la main.
- Aperçu : `--dry-run`. Retrait : `--uninstall`.

## Utilisation
1. Dans l'application Claude (onglet Code), ouvrir une **nouvelle session sur le dossier `harnais-startup/`**.
2. Choisir le modèle **Sonnet 5.5, effort high** pour la session (le réglage du skill `/lancer` ne vaut que pour le tour qui le lance), puis le mode de permission (voir plus bas).
3. Taper l'une de ces commandes :
   - `/lancer` : le CEO cherche les opportunités ;
   - `/lancer plateforme de conformité IA pour les PME` : idée imposée ;
   - `/lancer reprendre <slug>` : reprise d'un run interrompu.
4. Répondre aux 2 questions : géographie, puis B2B ou B2C.
5. Lire `projets/<slug>/99-rapport-final.md`.

## Déroulement du mode complet
```
2 questions
  → Étude de marché (3 spécialistes en parallèle, puis synthèse)
  → Opportunités et concepts de produit (CEO business developer)
  → Business model (CEO) + calcul financier (script)
  → Panel simulé (20 ou 21 acheteurs fictifs) → offre améliorée
  → Challenger                                porte : note ≥ 70 et calcul non éliminatoire, sinon arrêt
  → Comité CEO / CTO / PO (2 tours + décision) porte : GO ou NO GO
  → Programme (PO) + Architecture (CTO) + Backlog
  → Test terrain + mise sur le marché (préparés, à exécuter par vous)
  → Dev : Tech Lead → jusqu'à 3 Devs en parallèle → revue
  → Recette (PO) → Rapport final
```

## Équipe
| Agent | Modèle | Effort |
|---|---|---|
| Orchestrateur (`/lancer`) | Sonnet 5.5 | high |
| `ceo` | Fable 5.2 | high |
| `analyste-marche`, `challenger`, `cto`, `po`, `techlead` | Sonnet 5.5 | high |
| `dev` | Sonnet 5.5 | medium |
| `acheteur-simule` (un par profil) | Sonnet 5.5 | low |

Pour un CEO en Sonnet 5.5 : dans `.claude/agents/ceo.md`, mettre `model: claude-sonnet-5-5`.

## Permissions et autonomie
Le harnais ne modifie aucun réglage de permission. En mode par défaut, l'application demande une confirmation pour les écritures et les commandes. Pour réduire ces interruptions, choisir soi-même un mode plus autonome (par exemple Auto, s'il est proposé) dans le sélecteur de mode.

Les limites de `CLAUDE.md` (pas de dépense, de publication, de push, d'action hors du dossier) sont des **consignes données au modèle**, pas un bac à sable. Les devs ont accès à Bash : garder ce dossier sans secret ni donnée réelle.

## Choix de conception
- Les sous-agents ne peuvent pas interroger l'utilisateur : les questions sont posées par `/lancer`.
- L'orchestrateur lance tous les agents, y compris les devs. Le Tech Lead et le PO supervisent par les plans, revues et recettes.
- Le comité se tient par tours écrits. Les Agent Teams (discussion directe) sont expérimentales et ne sont pas activées.
- `challenger` évite que le CEO valide seul son propre business model.

## Autonomie
Le harnais n'a besoin d'aucun autre skill ni plugin (ni business development, ni founder-pack). Il lui faut Claude Code, l'accès aux modèles ci-dessus, la recherche web et Python 3 (sans paquet à installer).

`/lancer` retire l'outil `Skill` à l'orchestrateur et les agents ne l'ont pas. Ce retrait peut cesser au message suivant ; la règle écrite dans `CLAUDE.md` continue de s'appliquer. Vos plugins restent installés et utilisables dans vos autres sessions.

## Calcul financier
`outils/calcul_financier.py` calcule sur 36 mois (revenu mensuel récurrent) : LTV/CAC, délai de retour, point mort, besoin de trésorerie, sensibilités. Verdict : `ÉLIMINÉ` si LTV/CAC central < 1 ; `SOUS CONDITIONS` si < 3, si le scénario bas est < 1, sans point mort durable ou avec une trésorerie insuffisante. Hors TVA, impôt et délais d'encaissement.

Tests :
```bash
cd outils && python3 -m unittest test_calcul_financier test_installer_global
```

## Origine
Le panel simulé, les angles de critique, la construction de l'offre et le test préalable s'inspirent de [founder-skill](https://github.com/Jakeschincariol/founder-skill) (licence MIT). Les textes et le script ont été réécrits pour ce harnais, qui ne charge rien de ce dépôt.

## Limites
- Le panel simulé sert à trouver des objections ; il ne prouve rien.
- Un business model « validé » l'est **sur pièces**. Seuls des tests terrain prouvent la demande.
- Le développement couvre le MVP de la vague 1, en local, sans mise en production.
- Un run complet lance de nombreux agents : consommation élevée. Surveiller l'usage au premier essai.

## Ajouter un skill
Créer `.claude/skills/<nom>/SKILL.md` (champs `name` et `description`), puis ajouter `<nom>` à la liste `skills:` de l'agent concerné. Ne pas mettre `disable-model-invocation: true` sur un skill préchargé par un agent.
