#!/usr/bin/env python3
"""Installe le harnais pour tout le compte : commande /harnais, appelable depuis n'importe quel dossier.

Les fichiers installés sont générés à partir de ce dépôt, qui reste la seule source.

    python3 outils/installer_global.py              # installer ou mettre à jour
    python3 outils/installer_global.py --dry-run    # montrer ce qui serait écrit
    python3 outils/installer_global.py --uninstall  # retirer les fichiers installés

La cible est $CLAUDE_CONFIG_DIR, sinon ~/.claude. Le script n'écrase jamais un fichier
qu'il n'a pas lui-même installé et ne touche à aucun réglage de Claude Code.
"""

import argparse
import hashlib
import json
import os
import re
import sys
from pathlib import Path

SOURCE = Path(__file__).resolve().parent.parent
PREFIXE = "harnais-"
MANIFESTE = "skills/harnais/manifeste.json"
DOSSIER_RUNS = "harnais-projets"
# Méthodes que l'orchestrateur doit pouvoir lire lui-même
REFERENCES = ("reunion-comite", "panel-simule", "test-terrain", "business-developer")


class Erreur(Exception):
    pass


def lire(chemin):
    return (SOURCE / chemin).read_text(encoding="utf-8")


def decouper(texte, origine):
    m = re.match(r"^---\n(.*?)\n---\n(.*)$", texte, re.S)
    if not m:
        raise Erreur("%s : en-tête introuvable" % origine)
    return m.group(1).split("\n"), m.group(2).strip()


def remplacer(texte, ancien, nouveau, origine):
    """Remplacement strict : échoue si la source a changé, plutôt que de générer un fichier faux."""
    if ancien not in texte:
        raise Erreur("%s : passage attendu introuvable : %r. Adapter outils/installer_global.py." % (origine, ancien))
    return texte.replace(ancien, nouveau)


def prefixer_agents(texte, agents):
    for nom in agents:
        texte = texte.replace("`%s`" % nom, "`%s%s`" % (PREFIXE, nom))
    return texte


def regles_communes(agents):
    t = lire("CLAUDE.md")
    for ancien, nouveau in (
        ("# Harnais startup : règles communes à tous les agents", "# Règles communes du harnais"),
        ("Ce dossier transforme un périmètre de marché",
         "Ces règles s'appliquent à tout run du harnais, lancé depuis n'importe quel dossier. "
         "Un run transforme un périmètre de marché"),
        ("uniquement les agents, méthodes et outils de ce dossier.",
         "uniquement les agents, méthodes et outils du harnais."),
        ("- lire, écrire ou supprimer en dehors de ce dossier `harnais-startup/` ;",
         "- lire, écrire ou supprimer en dehors du dossier du run, `%s/<slug>/` dans le dossier courant "
         "(seule exception : lire les fichiers d'aide du harnais) ; les autres fichiers du dossier courant "
         "appartiennent à un autre projet : ne pas les lire ni les modifier ;" % DOSSIER_RUNS),
        ("- modifier `.claude/`, `CLAUDE.md` ou les réglages de permissions pendant un run.",
         "- modifier des fichiers `.claude/` ou `CLAUDE.md`, l'installation du harnais "
         "ou les réglages de permissions pendant un run."),
        ("Chaque run vit dans `projets/<slug>/` :",
         "Chaque run vit dans `%s/<slug>/` :" % DOSSIER_RUNS),
    ):
        t = remplacer(t, ancien, nouveau, "CLAUDE.md")
    return prefixer_agents(t.strip(), agents)


def retrograder(texte):
    """Abaisse les titres d'un niveau pour les imbriquer."""
    return re.sub(r"^(#+ )", r"#\1", texte, flags=re.M)


def generer(cible):
    """Renvoie {chemin relatif à la cible: contenu}."""
    agents = sorted(p.stem for p in (SOURCE / ".claude/agents").glob("*.md"))
    if not agents:
        raise Erreur("aucun agent trouvé dans la source")
    racine_skill = (cible / "skills/harnais").as_posix()
    exemple = racine_skill + "/outils/exemple_finance.json"
    regles = regles_communes(agents)
    fichiers = {}

    def methode(nom):
        _, corps = decouper(lire(".claude/skills/%s/SKILL.md" % nom), nom)
        corps = corps.replace("outils/exemple_finance.json", exemple)
        return prefixer_agents(corps, agents)

    for nom in agents:
        entete, corps = decouper(lire(".claude/agents/%s.md" % nom), nom)
        nouvel_entete, methodes, dans_skills = [], [], False
        for ligne in entete:
            if dans_skills and ligne.startswith("  - "):
                methodes.append(ligne[4:].strip())
                continue
            dans_skills = ligne.strip() == "skills:"
            if dans_skills:
                continue
            if ligne.startswith("name: "):
                ligne = "name: " + PREFIXE + nom
            elif ligne.startswith("description: "):
                ligne = ("description: Réservé à la commande /harnais, ne pas utiliser pour une autre demande. "
                         + ligne[len("description: "):])
            nouvel_entete.append(ligne)
        corps = prefixer_agents(corps, agents)
        if nom != "acheteur-simule":  # l'acheteur ne lit que son profil et le pitch
            corps = remplacer(corps, "Applique `CLAUDE.md`.", "Applique les règles communes ci-dessous.", nom)
            corps += "\n\n" + regles
        for m in methodes:
            corps += "\n\n## Méthode `%s`\n\n%s" % (m, retrograder(methode(m)))
        fichiers["agents/%s%s.md" % (PREFIXE, nom)] = "---\n%s\n---\n\n%s\n" % ("\n".join(nouvel_entete), corps)

    entete, corps = decouper(lire(".claude/skills/lancer/SKILL.md"), "lancer")
    entete = "\n".join(entete)
    entete = remplacer(entete, "name: lancer", "name: harnais", "lancer")
    for ancien, nouveau in (
        ("Applique `CLAUDE.md`.", "Applique les règles communes (fin de ce document)."),
        ("Les seuls agents autorisés sont ceux de `.claude/agents/`.",
         "Les seuls agents autorisés sont ceux dont le nom commence par `harnais-`."),
        ("Puis créer `projets/<slug>/`",
         "Puis créer, dans le dossier courant, `projets/<slug>/`"),
        ("`etat.md` (mode, puis liste des étapes avec leur statut).",
         "`etat.md` (mode, puis liste des étapes avec leur statut). Si `projets/.gitignore` n'existe pas, le créer avec "
         "la seule ligne `*`, pour que les résultats ne soient pas versionnés par le projet courant. "
         "Donner aux agents le chemin absolu du dossier du run."),
        ("python3 outils/calcul_financier.py ",
         'python3 "${CLAUDE_SKILL_DIR}/outils/calcul_financier.py" '),
    ):
        corps = remplacer(corps, ancien, nouveau, "lancer")
    corps = corps.replace("projets/", DOSSIER_RUNS + "/")
    for ref in REFERENCES:
        corps = corps.replace("`%s`" % ref, "`${CLAUDE_SKILL_DIR}/references/%s.md`" % ref)
        fichiers["skills/harnais/references/%s.md" % ref] = methode(ref) + "\n"
    corps = prefixer_agents(corps, agents)
    fichiers["skills/harnais/SKILL.md"] = "---\n%s\n---\n\n%s\n\n%s\n" % (entete, corps, regles)

    for outil in ("calcul_financier.py", "exemple_finance.json"):
        fichiers["skills/harnais/outils/" + outil] = lire("outils/" + outil)
    return fichiers


def empreinte(contenu):
    return hashlib.sha256(contenu.encode("utf-8")).hexdigest()


def lire_manifeste(cible):
    chemin = cible / MANIFESTE
    if not chemin.is_file():
        return {}
    return json.loads(chemin.read_text(encoding="utf-8"))["fichiers"]


def modifie(chemin, attendu):
    return empreinte(chemin.read_text(encoding="utf-8")) != attendu


def installer(cible, simulation=False):
    nouveaux = generer(cible)
    anciens = lire_manifeste(cible)
    conflits = []
    for rel, contenu in nouveaux.items():
        chemin = cible / rel
        if chemin.exists() or chemin.is_symlink():
            if rel not in anciens:
                conflits.append("%s existe et n'a pas été installé par ce script" % chemin)
            elif modifie(chemin, anciens[rel]) and chemin.read_text(encoding="utf-8") != contenu:
                conflits.append("%s a été modifié à la main (reporter la modification dans le dépôt, "
                                "puis supprimer ce fichier)" % chemin)
    if conflits:
        raise Erreur("rien n'a été écrit :\n  " + "\n  ".join(conflits))
    obsoletes = [r for r in anciens if r not in nouveaux and (cible / r).is_file()
                 and not modifie(cible / r, anciens[r])]
    if not simulation:
        for rel, contenu in nouveaux.items():
            (cible / rel).parent.mkdir(parents=True, exist_ok=True)
            (cible / rel).write_text(contenu, encoding="utf-8")
        for rel in obsoletes:
            (cible / rel).unlink()
        (cible / MANIFESTE).write_text(
            json.dumps({"fichiers": {r: empreinte(c) for r, c in sorted(nouveaux.items())}}, indent=1) + "\n",
            encoding="utf-8")
    return sorted(nouveaux), obsoletes


def desinstaller(cible, simulation=False):
    """Retire les fichiers installés ; conserve ceux qui ont été modifiés à la main."""
    anciens = lire_manifeste(cible)
    retires, gardes = [], []
    for rel, attendu in anciens.items():
        chemin = cible / rel
        if not chemin.is_file():
            continue
        (gardes if modifie(chemin, attendu) else retires).append(rel)
    if not simulation and anciens:
        for rel in retires:
            (cible / rel).unlink()
        (cible / MANIFESTE).unlink()
        for dossier in ("skills/harnais/references", "skills/harnais/outils/__pycache__",
                        "skills/harnais/outils", "skills/harnais"):
            try:
                (cible / dossier).rmdir()
            except OSError:
                pass  # dossier absent ou non vide : on le laisse
    return sorted(retires), sorted(gardes)


def main(argv=None):
    ap = argparse.ArgumentParser(description="Installation globale du harnais (/harnais)")
    ap.add_argument("--cible", help="dossier de configuration Claude (défaut : $CLAUDE_CONFIG_DIR ou ~/.claude)")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--uninstall", action="store_true")
    args = ap.parse_args(argv)
    cible = Path(args.cible or os.environ.get("CLAUDE_CONFIG_DIR") or "~/.claude").expanduser().resolve()
    suffixe = " (simulation, rien n'est écrit)" if args.dry_run else ""
    try:
        if args.uninstall:
            retires, gardes = desinstaller(cible, args.dry_run)
            print("%d fichiers retirés de %s%s" % (len(retires), cible, suffixe))
            for rel in gardes:
                print("  conservé car modifié à la main : %s" % rel)
        else:
            ecrits, obsoletes = installer(cible, args.dry_run)
            print("%d fichiers installés dans %s%s" % (len(ecrits), cible, suffixe))
            for rel in ecrits:
                print("  " + rel)
            for rel in obsoletes:
                print("  retiré car obsolète : " + rel)
    except (Erreur, OSError, ValueError, KeyError) as e:
        print("Erreur : %s" % e, file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
