import dataclasses
import unittest

from Livre import Livre


class TestLivre(unittest.TestCase):
    def setUp(self):
        self.orwell = Livre("1984", "George Orwell", 1949, 9.90)
        self.hugo = Livre("Les Misérables", "Victor Hugo", 1862, 14.5)
        self.camus = Livre("L'Étranger", "Albert Camus", 1942, 9.90)

    # --- construction et sérialisation ---------------------------------------
    def test_champs(self):
        self.assertEqual(self.orwell.intitule, "1984")
        self.assertEqual(self.orwell.ecrivain, "George Orwell")
        self.assertEqual(self.orwell.annee_parution, 1949)
        self.assertEqual(self.orwell.tarif, 9.90)

    def test_tarif_entier_converti_en_float(self):
        livre = Livre("Gratuit", "Anonyme", 2000, 9)
        self.assertIsInstance(livre.tarif, float)
        self.assertEqual(livre.vers_json().count("9.0"), 1)

    def test_vers_json(self):
        self.assertEqual(
            self.orwell.vers_json(),
            '{"intitule": "1984", "ecrivain": "George Orwell", '
            '"annee_parution": 1949, "tarif": 9.9}',
        )

    def test_vers_json_conserve_les_accents(self):
        self.assertIn("Misérables", self.hugo.vers_json())

    def test_vers_dict(self):
        self.assertEqual(
            self.orwell.vers_dict(),
            {"intitule": "1984", "ecrivain": "George Orwell",
             "annee_parution": 1949, "tarif": 9.9},
        )

    def test_aller_retour_json(self):
        for livre in (self.orwell, self.hugo, self.camus):
            with self.subTest(livre=livre.intitule):
                self.assertEqual(Livre.depuis_json(livre.vers_json()), livre)

    def test_depuis_json_invalide(self):
        cas = [
            "pas du json",
            "",
            "[1, 2]",
            "null",
            '{"intitule": "x"}',
            '{"intitule": "x", "ecrivain": "y", "annee_parution": 1, "tarif": 1, "extra": 0}',
        ]
        for texte in cas:
            with self.subTest(texte=texte):
                with self.assertRaises(ValueError):
                    Livre.depuis_json(texte)

    def test_depuis_json_types_invalides(self):
        with self.assertRaises(TypeError):
            Livre.depuis_json(
                '{"intitule": "x", "ecrivain": "y", "annee_parution": "1949", "tarif": 1}'
            )
        with self.assertRaises(TypeError):
            Livre.depuis_json(None)

    # --- immuabilité et slots ---------------------------------------------------
    def test_immuable(self):
        with self.assertRaises(dataclasses.FrozenInstanceError):
            self.orwell.tarif = 1.0

    def test_impossible_d_ajouter_un_attribut(self):
        # Selon la version de Python, frozen+slots lève AttributeError ou TypeError
        with self.assertRaises((AttributeError, TypeError)):
            self.orwell.nouveau = "x"

    def test_slots_sans_dict(self):
        self.assertFalse(hasattr(self.orwell, "__dict__"))
        self.assertIn("tarif", Livre.__slots__)

    # --- égalité et hachage -----------------------------------------------------
    def test_egalite_par_valeurs(self):
        self.assertEqual(self.orwell, Livre("1984", "George Orwell", 1949, 9.90))
        self.assertNotEqual(self.orwell, self.camus)

    def test_egalite_avec_un_autre_type(self):
        self.assertFalse(self.orwell == ("1984", "George Orwell", 1949, 9.9))

    def test_hachable(self):
        doublon = Livre("1984", "George Orwell", 1949, 9.90)
        self.assertEqual(hash(self.orwell), hash(doublon))
        self.assertEqual(len({self.orwell, doublon, self.hugo}), 2)

    # --- promotion --------------------------------------------------------------
    def test_appliquer_promo_retourne_un_nouvel_objet(self):
        solde = self.orwell.appliquer_promo(6.5)
        self.assertEqual(solde.tarif, 6.5)
        self.assertEqual(solde.intitule, "1984")
        self.assertIsNot(solde, self.orwell)
        self.assertEqual(self.orwell.tarif, 9.90)  # original intact

    def test_appliquer_promo_invalide(self):
        for valeur in (-1, "5", None, float("nan")):
            with self.subTest(valeur=valeur):
                with self.assertRaises((TypeError, ValueError)):
                    self.orwell.appliquer_promo(valeur)

    # --- ordre naturel ----------------------------------------------------------
    def test_tri_par_tarif_croissant(self):
        self.assertEqual(sorted([self.hugo, self.orwell, self.camus]),
                         [self.orwell, self.camus, self.hugo])

    def test_comparaisons(self):
        self.assertTrue(self.orwell < self.hugo)
        self.assertTrue(self.hugo > self.camus)
        self.assertTrue(self.orwell <= self.orwell)
        self.assertTrue(self.hugo >= self.orwell)
        self.assertEqual(min(self.hugo, self.orwell), self.orwell)
        self.assertEqual(max(self.hugo, self.orwell), self.hugo)

    def test_tarif_egal_departage_par_intitule(self):
        self.assertTrue(self.orwell < self.camus)  # "1984" < "L'Étranger"
        self.assertFalse(self.orwell >= self.camus)

    def test_comparaison_avec_un_autre_type(self):
        with self.assertRaises(TypeError):
            self.orwell < 5

    # --- validation (cas limites) -------------------------------------------------
    def test_types_invalides(self):
        cas = [
            (None, "a", 1949, 9.9),
            (123, "a", 1949, 9.9),
            ("t", None, 1949, 9.9),
            ("t", ["a"], 1949, 9.9),
            ("t", "a", "1949", 9.9),
            ("t", "a", 1949.5, 9.9),
            ("t", "a", True, 9.9),
            ("t", "a", None, 9.9),
            ("t", "a", 1949, "9.9"),
            ("t", "a", 1949, None),
            ("t", "a", 1949, True),
        ]
        for arguments in cas:
            with self.subTest(arguments=arguments):
                with self.assertRaises(TypeError):
                    Livre(*arguments)

    def test_valeurs_invalides(self):
        cas = [
            ("", "a", 1949, 9.9),
            ("   ", "a", 1949, 9.9),
            ("t", "", 1949, 9.9),
            ("t", "  ", 1949, 9.9),
            ("t", "a", 1949, -0.01),
            ("t", "a", 1949, float("nan")),
            ("t", "a", 1949, float("inf")),
        ]
        for arguments in cas:
            with self.subTest(arguments=arguments):
                with self.assertRaises(ValueError):
                    Livre(*arguments)

    def test_tarif_zero_accepte(self):
        self.assertEqual(Livre("Offert", "Anonyme", 2020, 0).tarif, 0.0)


if __name__ == "__main__":
    unittest.main(verbosity=2)