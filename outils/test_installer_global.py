import contextlib
import io
import json
import os
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import installer_global as ig

AGENTS = sorted(p.stem for p in (ig.SOURCE / ".claude/agents").glob("*.md"))


class Installation(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.cible = Path(self.tmp.name).resolve() / "config"
        self.addCleanup(self.tmp.cleanup)

    def texte(self, rel):
        return (self.cible / rel).read_text(encoding="utf-8")

    def test_une_seule_commande_et_agents_prefixes(self):
        ig.installer(self.cible)
        self.assertEqual([p.parent.name for p in self.cible.glob("skills/*/SKILL.md")], ["harnais"])
        self.assertEqual(sorted(p.stem for p in self.cible.glob("agents/*.md")), ["harnais-" + a for a in AGENTS])
        for a in AGENTS:
            entete = self.texte("agents/harnais-%s.md" % a).split("---")[1]
            self.assertIn("\nname: harnais-%s\n" % a, entete)
            self.assertIn("Réservé à la commande /harnais", entete)
            self.assertNotIn("skills:", entete)

    def test_en_tete_de_la_commande(self):
        ig.installer(self.cible)
        entete = self.texte("skills/harnais/SKILL.md").split("---")[1]
        for attendu in ("name: harnais", "disable-model-invocation: true", "disallowed-tools: Skill"):
            self.assertIn(attendu, entete)

    def test_trois_modes_et_budgets_express(self):
        ig.installer(self.cible)
        commande = self.texte("skills/harnais/SKILL.md")
        for attendu in ("**Express (par défaut)**", "## Mode express (par défaut)", "## Mode challenge", "# Mode complet",
                        "harnais-projets/<nouveau-slug>/", "réglé sur `sonnet`"):
            self.assertIn(attendu, commande)
        self.assertLess(commande.index("## Mode express (par défaut)"), commande.index("## Phase 1 :"))
        for a in AGENTS:
            if a != "acheteur-simule":
                self.assertIn("S'applique seulement quand la consigne commence par `MODE EXPRESS`",
                              self.texte("agents/harnais-%s.md" % a), a)
        # le CEO garde Fable dans sa définition : seul le mode express le remplace au lancement
        self.assertIn("model: claude-fable-5-2", self.texte("agents/harnais-ceo.md"))

    def test_aucune_reference_au_dossier_source(self):
        ig.installer(self.cible)
        for p in self.cible.rglob("*.md"):
            t = p.read_text(encoding="utf-8")
            self.assertNotIn("Applique `CLAUDE.md`", t, p)
            self.assertNotIn("harnais-startup/", t, p)
            self.assertIsNone(re.search(r"(?<!harnais-)projets/", t), p)
            for a in AGENTS:
                self.assertNotIn("`%s`" % a, t, p)

    def test_methodes_integrees_et_chemins_existants(self):
        ig.installer(self.cible)
        ceo = self.texte("agents/harnais-ceo.md")
        for m in ("business-developer", "business-model", "reunion-comite", "test-terrain"):
            self.assertIn("## Méthode `%s`" % m, ceo)
        exemple = (self.cible / "skills/harnais/outils/exemple_finance.json").as_posix()
        self.assertIn(exemple, ceo)
        self.assertIn("harnais-projets/<slug>/", ceo)
        orchestrateur = self.texte("skills/harnais/SKILL.md")
        for rel in re.findall(r"\$\{CLAUDE_SKILL_DIR\}/([\w./-]+)", orchestrateur):
            self.assertTrue((self.cible / "skills/harnais" / rel).is_file(), rel)

    def test_calcul_installe_fonctionne_depuis_un_autre_dossier(self):
        ig.installer(self.cible)
        outils = self.cible / "skills/harnais/outils"
        r = subprocess.run([sys.executable, str(outils / "calcul_financier.py"), str(outils / "exemple_finance.json")],
                           cwd=self.tmp.name, capture_output=True, text=True,
                           env=dict(os.environ, PYTHONDONTWRITEBYTECODE="1", PYTHONIOENCODING="utf-8"))
        self.assertEqual(r.returncode, 3, r.stderr)

    def test_reinstallation_sans_changement(self):
        premier = ig.installer(self.cible)
        self.assertEqual(ig.installer(self.cible), premier)

    def test_simulation_n_ecrit_rien(self):
        ig.installer(self.cible, simulation=True)
        self.assertFalse(self.cible.exists())

    def test_refuse_d_ecraser_un_fichier_etranger(self):
        autre = self.cible / "agents/harnais-dev.md"
        autre.parent.mkdir(parents=True)
        autre.write_text("à moi", encoding="utf-8")
        with self.assertRaises(ig.Erreur):
            ig.installer(self.cible)
        self.assertEqual(autre.read_text(encoding="utf-8"), "à moi")
        self.assertFalse((self.cible / "skills").exists())

    def test_refuse_d_ecraser_une_modification_manuelle(self):
        ig.installer(self.cible)
        p = self.cible / "agents/harnais-ceo.md"
        p.write_text("retouche", encoding="utf-8")
        with self.assertRaises(ig.Erreur):
            ig.installer(self.cible)
        self.assertEqual(p.read_text(encoding="utf-8"), "retouche")

    def test_desinstallation_ne_touche_pas_au_reste(self):
        autre = self.cible / "agents/mon-agent.md"
        autre.parent.mkdir(parents=True)
        autre.write_text("à moi", encoding="utf-8")
        ig.installer(self.cible)
        (self.cible / "agents/harnais-po.md").write_text("retouche", encoding="utf-8")
        _, gardes = ig.desinstaller(self.cible)
        self.assertEqual(gardes, ["agents/harnais-po.md"])
        self.assertEqual(sorted(p.name for p in (self.cible / "agents").iterdir()),
                         ["harnais-po.md", "mon-agent.md"])
        self.assertFalse((self.cible / "skills/harnais").exists())

    def test_source_modifiee_signalee(self):
        with self.assertRaises(ig.Erreur):
            ig.remplacer("texte", "absent", "x", "test")

    def test_commande(self):
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(ig.main(["--cible", str(self.cible)]), 0)
        manifeste = json.loads(self.texte(ig.MANIFESTE))["fichiers"]
        self.assertTrue(all((self.cible / r).is_file() for r in manifeste))


if __name__ == "__main__":
    unittest.main()
