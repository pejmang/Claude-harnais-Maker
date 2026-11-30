import contextlib
import copy
import io
import json
import os
import unittest

import calcul_financier as c

ICI = os.path.dirname(os.path.abspath(__file__))
with open(os.path.join(ICI, "exemple_finance.json"), encoding="utf-8") as f:
    EXEMPLE = json.load(f)


def simple(churn=0.1, cac=100, marge=0.5, arpu=100, acquisition=(10, 0, 0), fixes=0, invest=0, treso=0):
    def t(v):
        return {"valeur": v, "statut": "HYPOTHÈSE", "justification": "test"}

    sc = {"arpu_mensuel": t(arpu), "marge_brute": t(marge), "cac": t(cac), "churn_mensuel": t(churn),
          "nouveaux_clients_par_mois": t(list(acquisition))}
    return {"devise": "EUR", "investissement_initial": t(invest), "tresorerie_disponible": t(treso),
            "couts_fixes_mensuels": [dict(t(fixes), libelle="fixe")],
            "scenarios": {s: copy.deepcopy(sc) for s in c.SCENARIOS}}


class Calculs(unittest.TestCase):
    def test_deux_premiers_mois_a_la_main(self):
        m = c.analyser(simple(fixes=200, invest=1000))["scenarios"]["central"]["mois"]
        # mois 1 : 10 clients, 1000 de revenu, 500 de marge - 1000 de CAC - 200 = -700
        self.assertAlmostEqual(m[0]["clients"], 10)
        self.assertAlmostEqual(m[0]["resultat"], -700)
        self.assertAlmostEqual(m[0]["tresorerie"], -1700)
        # mois 2 : 9 + 10 = 19 clients, 950 - 1000 - 200 = -250
        self.assertAlmostEqual(m[1]["clients"], 19)
        self.assertAlmostEqual(m[1]["resultat"], -250)

    def test_ltv_et_delai(self):
        r = c.analyser(simple())["scenarios"]["central"]
        self.assertAlmostEqual(r["ltv"], 500)
        self.assertAlmostEqual(r["ltv_cac"], 5)
        self.assertAlmostEqual(r["delai_retour_mois"], 2)

    def test_vie_plafonnee(self):
        r = c.analyser(simple(churn=0.001))["scenarios"]["central"]
        self.assertAlmostEqual(r["ltv"], 100 * 0.5 * c.VIE_MAX_MOIS)

    def test_marge_negative(self):
        a = c.analyser(simple(marge=-0.2))
        self.assertEqual(a["verdict"], "ÉLIMINÉ")
        self.assertIsNone(a["scenarios"]["central"]["delai_retour_mois"])

    def test_besoin_et_financement(self):
        sans = c.analyser(simple(fixes=200, invest=1000))["scenarios"]["central"]
        avec = c.analyser(simple(fixes=200, invest=1000, treso=10**9))["scenarios"]["central"]
        self.assertAlmostEqual(sans["besoin_total"], sans["financement_manquant"])
        self.assertAlmostEqual(avec["besoin_total"], sans["besoin_total"])
        self.assertEqual(avec["financement_manquant"], 0)


class Verdicts(unittest.TestCase):
    def test_elimine_sous_1(self):
        self.assertEqual(c.analyser(simple(cac=501))["verdict"], "ÉLIMINÉ")

    def test_sous_conditions_entre_1_et_3(self):
        self.assertEqual(c.analyser(simple(cac=500))["verdict"], "SOUS CONDITIONS")

    def test_coherent(self):
        a = c.analyser(simple(churn=0.02, cac=300, arpu=200, marge=0.8, acquisition=(5, 5, 5), fixes=1000,
                              treso=10**7))
        self.assertEqual((a["verdict"], a["raisons"]), ("COHÉRENT", []))

    def test_scenario_bas_signale(self):
        e = simple(treso=10**7)
        e["scenarios"]["bas"]["cac"]["valeur"] = 600
        a = c.analyser(e)
        self.assertEqual(a["verdict"], "SOUS CONDITIONS")
        self.assertIn("scénario bas", " ".join(a["raisons"]))


class Entrees(unittest.TestCase):
    def refuse(self, modifier):
        e = simple()
        modifier(e)
        with self.assertRaises(c.EntreeInvalide):
            c.analyser(e)

    def test_champ_manquant(self):
        self.refuse(lambda e: e["scenarios"]["central"].pop("cac"))

    def test_sans_provenance(self):
        self.refuse(lambda e: e["scenarios"]["bas"].update(cac=100))

    def test_source_sans_url(self):
        self.refuse(lambda e: e["scenarios"]["bas"]["cac"].update(statut="SOURCÉ"))

    def test_churn_nul(self):
        self.refuse(lambda e: e["scenarios"]["haut"]["churn_mensuel"].update(valeur=0))

    def test_marge_en_pourcentage(self):
        self.refuse(lambda e: e["scenarios"]["haut"]["marge_brute"].update(valeur=80))

    def test_valeur_non_numerique(self):
        self.refuse(lambda e: e["scenarios"]["haut"]["cac"].update(valeur=float("nan")))


class Commande(unittest.TestCase):
    def test_exemple_et_rapport(self):
        sortie = io.StringIO()
        with contextlib.redirect_stdout(sortie):
            code = c.main([os.path.join(ICI, "exemple_finance.json")])
        self.assertIn(code, (0, 3, 4))
        self.assertIn("Verdict calculé", sortie.getvalue())
        self.assertEqual(c.analyser(EXEMPLE)["propre"]["devise"], "EUR")

    def test_fichier_absent(self):
        with contextlib.redirect_stderr(io.StringIO()):
            self.assertEqual(c.main(["absent.json"]), 2)


if __name__ == "__main__":
    unittest.main()
