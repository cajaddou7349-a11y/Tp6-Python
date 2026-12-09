import dataclasses
import unittest

from Film import Film, ListeFavoris


class TestFilm(unittest.TestCase):
    def setUp(self):
        self.casablanca = Film("Casablanca", "Michael Curtiz", 1942, 8.5)
        self.matrix = Film("The Matrix", "Lana et Lilly Wachowski", 1999, 8.7)
        self.inception = Film("Inception", "Christopher Nolan", 2010, 8.8)

    # --- construction et sérialisation ---------------------------------------
    def test_champs(self):
        self.assertEqual(self.inception.intitule, "Inception")
        self.assertEqual(self.inception.metteur_en_scene, "Christopher Nolan")
        self.assertEqual(self.inception.annee_sortie, 2010)
        self.assertEqual(self.inception.evaluation, 8.8)

    def test_evaluation_entiere_convertie_en_float(self):
        film = Film("Parfait", "Quelqu'un", 2001, 10)
        self.assertIsInstance(film.evaluation, float)

    def test_vers_json(self):
        self.assertEqual(
            self.inception.vers_json(),
            '{"intitule": "Inception", "metteur_en_scene": "Christopher Nolan", '
            '"annee_sortie": 2010, "evaluation": 8.8}',
        )

    def test_vers_json_conserve_les_accents(self):
        film = Film("Amélie", "Jean-Pierre Jeunet", 2001, 8.3)
        self.assertIn("Amélie", film.vers_json())

    def test_aller_retour_json(self):
        for film in (self.casablanca, self.matrix, self.inception):
            with self.subTest(film=film.intitule):
                self.assertEqual(Film.depuis_json(film.vers_json()), film)

    def test_depuis_json_invalide(self):
        cas = [
            "pas du json",
            "",
            "[]",
            "null",
            '{"intitule": "x"}',
            '{"intitule": "x", "metteur_en_scene": "y", "annee_sortie": 1, '
            '"evaluation": 5, "extra": 0}',
        ]
        for texte in cas:
            with self.subTest(texte=texte):
                with self.assertRaises(ValueError):
                    Film.depuis_json(texte)

    def test_depuis_json_valeurs_hors_limites(self):
        with self.assertRaises(ValueError):
            Film.depuis_json(
                '{"intitule": "x", "metteur_en_scene": "y", "annee_sortie": 2000, "evaluation": 11}'
            )

    def test_depuis_json_type_invalide(self):
        with self.assertRaises(TypeError):
            Film.depuis_json(None)

    # --- immuabilité, slots, hachage --------------------------------------------
    def test_immuable(self):
        with self.assertRaises(dataclasses.FrozenInstanceError):
            self.inception.evaluation = 1.0

    def test_slots_sans_dict(self):
        self.assertFalse(hasattr(self.inception, "__dict__"))

    def test_egalite_et_hash(self):
        copie = Film("Inception", "Christopher Nolan", 2010, 8.8)
        self.assertEqual(self.inception, copie)
        self.assertEqual(hash(self.inception), hash(copie))
        self.assertNotEqual(self.inception, self.matrix)
        self.assertEqual(len({self.inception, copie}), 1)

    # --- est_un_classique ----------------------------------------------------------
    def test_est_un_classique(self):
        self.assertTrue(self.casablanca.est_un_classique())
        self.assertTrue(self.matrix.est_un_classique())  # 1999
        self.assertFalse(self.inception.est_un_classique())

    def test_est_un_classique_a_la_limite(self):
        self.assertTrue(Film("A", "B", 1999, 5).est_un_classique())
        self.assertFalse(Film("A", "B", 2000, 5).est_un_classique())

    # --- ordre naturel ---------------------------------------------------------------
    def test_tri_par_evaluation_croissante(self):
        self.assertEqual(
            sorted([self.inception, self.casablanca, self.matrix]),
            [self.casablanca, self.matrix, self.inception],
        )

    def test_comparaisons(self):
        self.assertTrue(self.casablanca < self.inception)
        self.assertTrue(self.inception > self.matrix)
        self.assertTrue(self.matrix <= self.matrix)
        self.assertTrue(self.inception >= self.casablanca)
        self.assertEqual(max(self.casablanca, self.inception), self.inception)

    def test_note_egale_departage_par_intitule(self):
        a = Film("Alpha", "X", 2001, 7.0)
        b = Film("Beta", "X", 2001, 7.0)
        self.assertTrue(a < b)
        self.assertEqual(sorted([b, a]), [a, b])

    def test_comparaison_avec_un_autre_type(self):
        with self.assertRaises(TypeError):
            self.inception < 3.0

    # --- validation (cas limites) -------------------------------------------------------
    def test_note_aux_bornes_acceptee(self):
        self.assertEqual(Film("A", "B", 2000, 0).evaluation, 0.0)
        self.assertEqual(Film("A", "B", 2000, 10).evaluation, 10.0)

    def test_note_hors_bornes(self):
        for note in (-0.1, 10.1, -5, 100, float("nan"), float("inf"), float("-inf")):
            with self.subTest(note=note):
                with self.assertRaises(ValueError):
                    Film("A", "B", 2000, note)

    def test_types_invalides(self):
        cas = [
            (None, "B", 2000, 5),
            (42, "B", 2000, 5),
            ("A", None, 2000, 5),
            ("A", "B", "2000", 5),
            ("A", "B", 2000.0, 5),
            ("A", "B", None, 5),
            ("A", "B", True, 5),
            ("A", "B", 2000, "5"),
            ("A", "B", 2000, None),
            ("A", "B", 2000, True),
        ]
        for arguments in cas:
            with self.subTest(arguments=arguments):
                with self.assertRaises(TypeError):
                    Film(*arguments)

    def test_textes_vides(self):
        for arguments in (("", "B", 2000, 5), ("  ", "B", 2000, 5),
                          ("A", "", 2000, 5), ("A", "   ", 2000, 5)):
            with self.subTest(arguments=arguments):
                with self.assertRaises(ValueError):
                    Film(*arguments)


class TestListeFavoris(unittest.TestCase):
    def setUp(self):
        self.casablanca = Film("Casablanca", "Michael Curtiz", 1942, 8.5)
        self.inception = Film("Inception", "Christopher Nolan", 2010, 8.8)
        self.favoris = ListeFavoris([self.inception, self.casablanca])

    def test_longueur_et_appartenance(self):
        self.assertEqual(len(self.favoris), 2)
        self.assertIn(self.inception, self.favoris)
        self.assertEqual(len(ListeFavoris()), 0)

    def test_pas_de_doublon(self):
        self.favoris.ajouter(Film("Inception", "Christopher Nolan", 2010, 8.8))
        self.assertEqual(len(self.favoris), 2)

    def test_ajouter_un_objet_invalide(self):
        for valeur in (None, "Inception", {"intitule": "x"}):
            with self.subTest(valeur=valeur):
                with self.assertRaises(TypeError):
                    self.favoris.ajouter(valeur)

    def test_retirer(self):
        self.favoris.retirer(self.inception)
        self.assertNotIn(self.inception, self.favoris)
        self.assertEqual(len(self.favoris), 1)

    def test_retirer_un_film_absent(self):
        with self.assertRaises(ValueError):
            self.favoris.retirer(Film("Autre", "Quelqu'un", 2001, 5))

    def test_classement_par_note_croissante(self):
        self.assertEqual(self.favoris.classement(), [self.casablanca, self.inception])

    def test_iteration_conserve_l_ordre_d_ajout(self):
        self.assertEqual(list(self.favoris), [self.inception, self.casablanca])

    def test_json_liste_vide(self):
        self.assertEqual(ListeFavoris().vers_json(), "[]")
        self.assertEqual(len(ListeFavoris.depuis_json("[]")), 0)

    def test_aller_retour_json(self):
        restaure = ListeFavoris.depuis_json(self.favoris.vers_json())
        self.assertEqual(list(restaure), list(self.favoris))

    def test_json_accents(self):
        liste = ListeFavoris([Film("Amélie", "Jean-Pierre Jeunet", 2001, 8.3)])
        self.assertIn("Amélie", liste.vers_json())

    def test_depuis_json_invalide(self):
        cas = ["pas du json", "{}", "null", "[1, 2]",
               '[{"intitule": "x"}]']
        for texte in cas:
            with self.subTest(texte=texte):
                with self.assertRaises(ValueError):
                    ListeFavoris.depuis_json(texte)


if __name__ == "__main__":
    unittest.main(verbosity=2)