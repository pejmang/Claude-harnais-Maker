# Installation et partage

**Français** · [English](INSTALLATION.en.md)

Remplacez `user@mon-serveur` par votre accès SSH. Chaque bloc indique sur quelle machine l'exécuter.

## Prérequis du serveur
- Linux (par exemple Ubuntu 20.04 ou Debian 10 au minimum), x64 ou ARM64, 4 Go de RAM ou plus, accès internet.
- `git`, `python3`, `tmux`.
- Un utilisateur dédié, sans droits administrateur.
- Un accès Claude donnant les modèles Sonnet 5.5 et Fable 5.2. Sans Fable, mettre `model: claude-sonnet-5-5` dans `.claude/agents/ceo.md`.

## 1. Récupérer le harnais sur votre serveur
**Depuis GitHub (le plus simple)**, sur le serveur :
```bash
git clone https://github.com/pejmang/Claude-harnais-Maker.git ~/harnais-startup
```
Passer ensuite à la section 2.

**Variante sans GitHub.** Un dépôt Git hébergé sur votre propre serveur suffit, sans service tiers.

Sur le **serveur**, créer le dépôt central :
```bash
git init --bare ~/depots/harnais-startup.git
```

Sur votre **poste**, dans le dossier `harnais-startup/` :
```bash
git remote add serveur user@mon-serveur:depots/harnais-startup.git
```

```bash
git push -u serveur main
```

Sur le **serveur**, créer la copie de travail :
```bash
git clone -b main ~/depots/harnais-startup.git ~/harnais-startup
```

## 2. Installer Claude Code (serveur)
```bash
curl -fsSL https://claude.ai/install.sh | bash
```

```bash
claude --version && claude doctor
```

Si `claude` est introuvable, ouvrir un nouveau terminal ou suivre le message de l'installateur sur le `PATH`.

## 3. Vérifier le harnais (serveur)
```bash
cd ~/harnais-startup/outils && python3 -m unittest test_calcul_financier
```

Le résultat attendu se termine par `OK`.

## 4. Lancer (serveur)
```bash
tmux new -s harnais
```

```bash
cd ~/harnais-startup && claude
```

1. Se connecter. Si aucun navigateur ne s'ouvre, appuyer sur `c`, ouvrir l'adresse copiée sur votre poste, puis coller le code demandé.
2. Vérifier avec `/agents` que les 8 agents sont présents.
3. Choisir Sonnet 5.5, effort high, puis taper `/lancer`.

Quitter sans arrêter le run : `Ctrl+b` puis `d`. Revenir :
```bash
tmux attach -t harnais
```

Une demande de permission met l'étape concernée en attente jusqu'à votre réponse.

## 5. Mettre à jour
Sur le **poste**, après modification du harnais :
```bash
git add -A && git commit -m "Mise à jour du harnais"
```

```bash
git push origin main
```
Avec la variante sans GitHub, remplacer `origin` par `serveur`. Avant tout envoi vers un dépôt public, vérifier qu'aucune donnée sensible n'a été ajoutée.

Sur le **serveur** :
```bash
cd ~/harnais-startup && git pull --ff-only
```

Modifier le harnais à un seul endroit (le poste). Les runs dans `projets/` ne sont pas touchés.

## `/harnais` depuis n'importe quel dossier (facultatif)
Sur la machine voulue, dans la copie du dépôt, et à relancer après chaque mise à jour :
```bash
python3 outils/installer_global.py
```
Puis ouvrir une nouvelle session et taper `/harnais`. Les résultats vont dans `harnais-projets/` du dossier courant : les sauvegarder de là. Voir le [README](README.md).

## 6. Récupérer les résultats d'un run
Les dossiers `projets/` ne passent pas par Git. Depuis le **poste**, avec `rsync` installé des deux côtés :
```bash
rsync -av user@mon-serveur:harnais-startup/projets/ ./projets/
```

Penser à sauvegarder `projets/` : Git ne le fait pas.

## 7. Partager avec d'autres personnes
- **Sur votre serveur** : donner à chacun un accès au dépôt `depots/harnais-startup.git`, avec son propre compte système. Les droits Unix sur le dépôt sont alors à configurer (groupe partagé, `git init --bare --shared=group`).
- **Via un hébergeur Git** : créer un dépôt **privé**, puis l'ajouter comme second `remote` et pousser. Vérifier qu'il est bien privé avant le premier envoi.
- L'historique Git contient le nom et l'adresse email de l'auteur des commits.
- Chaque personne utilise son propre accès Claude. Vérifier les conditions de votre offre avant tout partage de compte.

## Sécurité
- Les agents PO, Tech Lead et Dev exécutent des commandes. L'utilisateur du serveur ne doit détenir ni clés SSH ni identifiants cloud inutiles, ni données réelles.
- `/sandbox` isole les commandes (paquets `bubblewrap` et `socat`). Il ne couvre pas les outils de lecture et d'écriture de fichiers, les commandes peuvent encore lire de nombreux fichiers, et son accès réseau est restreint par une liste vide au départ.
- Une machine virtuelle ou un conteneur dédié isole mieux.
- Ne pas utiliser le mode `bypassPermissions` sur un serveur partagé ou connecté.
- Si `ANTHROPIC_API_KEY` est définie et acceptée, elle passe avant l'abonnement : l'usage est facturé via l'API.

## Non pris en charge
- Exécution sans interaction (`claude -p`, cron) : `/lancer` pose deux questions.
- Distribution sous forme de plugin : `CLAUDE.md` ne serait pas chargé et les chemins du script seraient à adapter.

## Références
[Installation](https://code.claude.com/docs/en/setup) · [Connexion](https://code.claude.com/docs/en/authentication) · [Bac à sable](https://code.claude.com/docs/en/sandboxing) · [Plugins](https://code.claude.com/docs/en/plugins)
