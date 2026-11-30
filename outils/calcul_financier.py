#!/usr/bin/env python3
"""Calcul financier du harnais : modèle à revenu mensuel récurrent sur 36 mois.

Bibliothèque standard uniquement, aucun accès réseau.

    python3 outils/calcul_financier.py <entrees.json> --out <rapport.md>

Code de sortie : 0 COHÉRENT, 3 SOUS CONDITIONS, 4 ÉLIMINÉ, 2 entrées invalides.
Voir outils/exemple_finance.json pour le format des entrées.
"""

import argparse
import copy
import json
import math
import sys

HORIZON = 36
VIE_MAX_MOIS = 60  # plafond de durée de vie : évite une LTV irréaliste si le churn est très bas
SEUIL_ELIMINATION = 1.0
SEUIL_CIBLE = 3.0
SCENARIOS = ("bas", "central", "haut")
STATUTS = ("SOURCÉ", "ESTIMÉ", "HYPOTHÈSE")
PARAMETRES = ("arpu_mensuel", "marge_brute", "cac", "churn_mensuel", "nouveaux_clients_par_mois")


class EntreeInvalide(Exception):
    pass


def _nombre(v, nom, mini=None, maxi=None, mini_exclu=False):
    if isinstance(v, bool) or not isinstance(v, (int, float)) or not math.isfinite(v):
        raise EntreeInvalide("%s : nombre attendu, reçu %r" % (nom, v))
    if mini is not None and (v < mini or (mini_exclu and v == mini)):
        raise EntreeInvalide("%s : doit être %s %s" % (nom, ">" if mini_exclu else ">=", mini))
    if maxi is not None and v > maxi:
        raise EntreeInvalide("%s : doit être <= %s" % (nom, maxi))
    return float(v)


def _tracee(objet, nom):
    """Contrôle qu'une donnée porte sa provenance et renvoie sa valeur."""
    if not isinstance(objet, dict) or "valeur" not in objet:
        raise EntreeInvalide("%s : attendu {valeur, statut, justification}" % nom)
    if objet.get("statut") not in STATUTS:
        raise EntreeInvalide("%s : statut parmi %s" % (nom, ", ".join(STATUTS)))
    if not str(objet.get("justification", "")).strip():
        raise EntreeInvalide("%s : justification obligatoire" % nom)
    if objet["statut"] == "SOURCÉ" and not str(objet.get("url", "")).startswith(("http://", "https://")):
        raise EntreeInvalide("%s : une donnée SOURCÉ exige une url" % nom)
    return objet["valeur"]


def valider(entrees):
    """Renvoie des entrées normalisées, sans valeur par défaut inventée."""
    if not isinstance(entrees, dict):
        raise EntreeInvalide("le fichier doit contenir un objet JSON")
    for cle in ("devise", "investissement_initial", "tresorerie_disponible", "couts_fixes_mensuels", "scenarios"):
        if cle not in entrees:
            raise EntreeInvalide("champ manquant : %s" % cle)
    propre = {
        "devise": str(entrees["devise"]),
        "investissement_initial": _nombre(_tracee(entrees["investissement_initial"], "investissement_initial"),
                                          "investissement_initial", 0),
        "tresorerie_disponible": _nombre(_tracee(entrees["tresorerie_disponible"], "tresorerie_disponible"),
                                         "tresorerie_disponible", 0),
        "couts_fixes": [],
        "scenarios": {},
    }
    couts = entrees["couts_fixes_mensuels"]
    if not isinstance(couts, list) or not couts:
        raise EntreeInvalide("couts_fixes_mensuels : liste non vide attendue")
    for i, ligne in enumerate(couts):
        nom = "couts_fixes_mensuels[%d]" % i
        montant = _nombre(_tracee(ligne, nom), nom, 0)
        debut = _nombre(ligne.get("a_partir_du_mois", 1), nom + ".a_partir_du_mois", 1, HORIZON)
        propre["couts_fixes"].append((str(ligne.get("libelle", "coût %d" % (i + 1))), montant, int(debut)))
    for s in SCENARIOS:
        bloc = entrees["scenarios"].get(s) if isinstance(entrees["scenarios"], dict) else None
        if not isinstance(bloc, dict):
            raise EntreeInvalide("scénario manquant : %s" % s)
        valeurs = {}
        for p in PARAMETRES:
            if p not in bloc:
                raise EntreeInvalide("%s.%s manquant" % (s, p))
            valeurs[p] = _tracee(bloc[p], "%s.%s" % (s, p))
        acquisition = valeurs["nouveaux_clients_par_mois"]
        if not isinstance(acquisition, list) or len(acquisition) != 3:
            raise EntreeInvalide("%s.nouveaux_clients_par_mois : 3 valeurs, une par année" % s)
        propre["scenarios"][s] = {
            "arpu_mensuel": _nombre(valeurs["arpu_mensuel"], s + ".arpu_mensuel", 0, mini_exclu=True),
            "marge_brute": _nombre(valeurs["marge_brute"], s + ".marge_brute (entre 0 et 1)", -1, 1),
            "cac": _nombre(valeurs["cac"], s + ".cac", 0, mini_exclu=True),
            "churn_mensuel": _nombre(valeurs["churn_mensuel"], s + ".churn_mensuel (entre 0 et 1)", 0, 1,
                                     mini_exclu=True),
            "nouveaux_clients_par_mois": [_nombre(v, s + ".nouveaux_clients_par_mois", 0) for v in acquisition],
        }
    return propre


def simuler(propre, sc):
    """Calcule les indicateurs d'un scénario."""
    marge_par_client = sc["arpu_mensuel"] * sc["marge_brute"]
    vie = min(1.0 / sc["churn_mensuel"], VIE_MAX_MOIS)
    ltv = marge_par_client * vie
    clients = 0.0
    tresorerie = propre["tresorerie_disponible"] - propre["investissement_initial"]
    creux = min(tresorerie, 0.0)
    cumul_flux = -propre["investissement_initial"]
    creux_flux = cumul_flux
    mois = []
    for m in range(1, HORIZON + 1):
        nouveaux = sc["nouveaux_clients_par_mois"][(m - 1) // 12]
        clients = clients * (1 - sc["churn_mensuel"]) + nouveaux
        revenu = clients * sc["arpu_mensuel"]
        fixes = sum(montant for _, montant, debut in propre["couts_fixes"] if m >= debut)
        resultat = revenu * sc["marge_brute"] - nouveaux * sc["cac"] - fixes
        tresorerie += resultat
        cumul_flux += resultat
        creux = min(creux, tresorerie)
        creux_flux = min(creux_flux, cumul_flux)
        mois.append({"mois": m, "clients": clients, "revenu": revenu, "resultat": resultat,
                     "tresorerie": tresorerie})
    point_mort = None
    for ligne in reversed(mois):  # premier mois à partir duquel le résultat reste positif ou nul
        if ligne["resultat"] < 0:
            break
        point_mort = ligne["mois"]
    return {
        "ltv": ltv,
        "ltv_cac": ltv / sc["cac"],
        "delai_retour_mois": sc["cac"] / marge_par_client if marge_par_client > 0 else None,
        "point_mort": point_mort,
        "besoin_total": -creux_flux,
        "financement_manquant": -creux,
        "revenus_annuels": [sum(x["revenu"] for x in mois[a:a + 12]) for a in (0, 12, 24)],
        "resultats_annuels": [sum(x["resultat"] for x in mois[a:a + 12]) for a in (0, 12, 24)],
        "clients_fin_annee": [mois[i]["clients"] for i in (11, 23, 35)],
        "mois": mois,
    }


def sensibilites(propre):
    base = propre["scenarios"]["central"]
    variantes = [
        ("Central", {}),
        ("Prix -10 %", {"arpu_mensuel": base["arpu_mensuel"] * 0.9}),
        ("Acquisition -20 %", {"nouveaux_clients_par_mois": [v * 0.8 for v in base["nouveaux_clients_par_mois"]]}),
        ("Churn x1,5", {"churn_mensuel": min(base["churn_mensuel"] * 1.5, 1.0)}),
        ("CAC +30 %", {"cac": base["cac"] * 1.3}),
    ]
    lignes = []
    for nom, changements in variantes:
        sc = copy.deepcopy(base)
        sc.update(changements)
        lignes.append((nom, simuler(propre, sc)))
    return lignes


def verdict(resultats):
    """Verdict calculé : (libellé, raisons)."""
    central, bas = resultats["central"], resultats["bas"]
    if central["ltv_cac"] < SEUIL_ELIMINATION:
        return "ÉLIMINÉ", ["LTV/CAC central de %.2f, inférieur à %g." % (central["ltv_cac"], SEUIL_ELIMINATION)]
    raisons = []
    if central["ltv_cac"] < SEUIL_CIBLE:
        raisons.append("LTV/CAC central de %.2f, sous le repère de %g." % (central["ltv_cac"], SEUIL_CIBLE))
    if bas["ltv_cac"] < SEUIL_ELIMINATION:
        raisons.append("LTV/CAC du scénario bas de %.2f : chaque client acquis détruit de la valeur."
                       % bas["ltv_cac"])
    if central["point_mort"] is None:
        raisons.append("Pas de point mort durable en %d mois dans le scénario central." % HORIZON)
    if central["financement_manquant"] > 0:
        raisons.append("La trésorerie disponible ne suffit pas dans le scénario central.")
    return ("SOUS CONDITIONS", raisons) if raisons else ("COHÉRENT", [])


def analyser(entrees):
    propre = valider(entrees)
    resultats = {s: simuler(propre, propre["scenarios"][s]) for s in SCENARIOS}
    libelle, raisons = verdict(resultats)
    return {"propre": propre, "scenarios": resultats, "sensibilites": sensibilites(propre),
            "verdict": libelle, "raisons": raisons}


def _montant(v, devise):
    return "{:,.0f}".format(round(v) + 0.0).replace(",", " ") + " " + devise


def _delai(v):
    return "jamais" if v is None else "%.1f mois" % v


def _mois(v):
    return "non atteint" if v is None else "mois %d" % v


def rapport(a):
    d = a["propre"]["devise"]
    L = ["# Calcul financier", "", "## Verdict calculé : %s" % a["verdict"], ""]
    L += ["- %s" % r for r in a["raisons"]] or ["- Tous les contrôles passent sur les entrées fournies."]
    L += ["", "## Scénarios", "", "| Indicateur | Bas | Central | Haut |", "|---|---:|---:|---:|"]

    def ligne(nom, f):
        L.append("| %s | %s |" % (nom, " | ".join(f(a["scenarios"][s]) for s in SCENARIOS)))

    ligne("LTV (vie plafonnée à %d mois)" % VIE_MAX_MOIS, lambda r: _montant(r["ltv"], d))
    ligne("LTV/CAC", lambda r: "%.2f" % r["ltv_cac"])
    ligne("Délai de retour du CAC", lambda r: _delai(r["delai_retour_mois"]))
    ligne("Point mort mensuel durable", lambda r: _mois(r["point_mort"]))
    for i in range(3):
        ligne("Clients fin d'année %d" % (i + 1), lambda r, i=i: "%.0f" % r["clients_fin_annee"][i])
        ligne("Revenu année %d" % (i + 1), lambda r, i=i: _montant(r["revenus_annuels"][i], d))
        ligne("Résultat année %d" % (i + 1), lambda r, i=i: _montant(r["resultats_annuels"][i], d))
    ligne("Besoin de trésorerie total", lambda r: _montant(r["besoin_total"], d))
    ligne("Financement manquant", lambda r: _montant(r["financement_manquant"], d))
    L += ["", "## Sensibilité du scénario central", "",
          "| Variante | LTV/CAC | Point mort | Besoin de trésorerie total |", "|---|---:|---:|---:|"]
    for nom, r in a["sensibilites"]:
        L.append("| %s | %.2f | %s | %s |" % (nom, r["ltv_cac"], _mois(r["point_mort"]),
                                              _montant(r["besoin_total"], d)))
    L += ["", "## Méthode et limites", "",
          "- Clients(m) = clients(m-1) × (1 - churn) + nouveaux clients ; revenu = clients × ARPU.",
          "- Résultat = revenu × marge brute - nouveaux clients × CAC - coûts fixes.",
          "- LTV = ARPU × marge brute × min(1 / churn, %d) ; sans actualisation." % VIE_MAX_MOIS,
          "- Hors TVA, impôt sur les sociétés, délais d'encaissement et paiement annuel.",
          "- La justesse du résultat dépend entièrement des entrées et de leur provenance."]
    return "\n".join(L) + "\n"


def main(argv=None):
    ap = argparse.ArgumentParser(description="Calcul financier du harnais")
    ap.add_argument("entrees")
    ap.add_argument("--out")
    args = ap.parse_args(argv)
    try:
        with open(args.entrees, encoding="utf-8") as f:
            a = analyser(json.load(f))
    except (OSError, ValueError, EntreeInvalide) as e:
        print("Entrées invalides : %s" % e, file=sys.stderr)
        return 2
    texte = rapport(a)
    if args.out:
        with open(args.out, "w", encoding="utf-8") as f:
            f.write(texte)
        print("Verdict : %s -> %s" % (a["verdict"], args.out))
    else:
        sys.stdout.write(texte)
    return {"COHÉRENT": 0, "SOUS CONDITIONS": 3, "ÉLIMINÉ": 4}[a["verdict"]]


if __name__ == "__main__":
    sys.exit(main())
