"""Tests du site, lancés par GitHub Actions avant chaque déploiement.

Lancer sur son PC, depuis le dossier mon-site-web :
    python -m unittest discover -s tests -v
"""
import unittest
from html.parser import HTMLParser
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent


class LecteurPage(HTMLParser):
    """Récupère le titre, le message d'accueil et les fichiers utilisés."""

    def __init__(self):
        super().__init__()
        self.titre = ""
        self.message = ""
        self.fichiers = []
        self.zone = None

    def handle_starttag(self, balise, attributs):
        attributs = dict(attributs)
        if balise == "title":
            self.zone = "titre"
        elif balise == "h1" and attributs.get("id") == "message-accueil":
            self.zone = "message"

        lien = attributs.get("href") or attributs.get("src")
        if lien and not lien.startswith(("http", "#", "mailto:")):
            self.fichiers.append(lien)

    def handle_endtag(self, balise):
        if balise in ("title", "h1"):
            self.zone = None

    def handle_data(self, texte):
        if self.zone == "titre":
            self.titre += texte
        elif self.zone == "message":
            self.message += texte


class TestSite(unittest.TestCase):
    def setUp(self):
        self.page = LecteurPage()
        self.page.feed((RACINE / "index.html").read_text(encoding="utf-8"))

    def test_titre_present(self):
        self.assertTrue(self.page.titre.strip(), "La page n'a pas de titre")

    def test_message_accueil_non_vide(self):
        self.assertTrue(
            self.page.message.strip(), "Le message d'accueil est vide ou absent"
        )

    def test_fichiers_existent(self):
        for fichier in self.page.fichiers:
            self.assertTrue((RACINE / fichier).exists(), f"Fichier absent : {fichier}")


if __name__ == "__main__":
    unittest.main()
