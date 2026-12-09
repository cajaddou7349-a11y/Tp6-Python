"""Exercice 2 : classe Film (@dataclass immuable) et liste de favoris.

Nécessite Python 3.10 ou plus récent (option `slots=True`).
"""

import json
import math
from dataclasses import asdict, dataclass, fields

ANNEE_LIMITE_CLASSIQUE = 2000
NOTE_MIN = 0.0
NOTE_MAX = 10.0


def _verifier_texte(valeur, nom_champ):
    if not isinstance(valeur, str):
        raise TypeError(f"{nom_champ} doit être une chaîne de caractères.")
    if not valeur.strip():
        raise ValueError(f"{nom_champ} ne doit pas être vide.")


def _verifier_entier(valeur, nom_champ):
    if isinstance(valeur, bool) or not isinstance(valeur, int):
        raise TypeError(f"{nom_champ} doit être un entier.")


def _verifier_nombre(valeur, nom_champ):
    if isinstance(valeur, bool) or not isinstance(valeur, (int, float)):
        raise TypeError(f"{nom_champ} doit être un nombre.")
    if not math.isfinite(valeur):
        raise ValueError(f"{nom_champ} doit être un nombre fini.")


@dataclass(frozen=True, slots=True)
class Film:
    intitule: str
    metteur_en_scene: str
    annee_sortie: int
    evaluation: float  # de 0 à 10

    def __post_init__(self):
        _verifier_texte(self.intitule, "intitule")
        _verifier_texte(self.metteur_en_scene, "metteur_en_scene")
        _verifier_entier(self.annee_sortie, "annee_sortie")
        _verifier_nombre(self.evaluation, "evaluation")
        if not NOTE_MIN <= self.evaluation <= NOTE_MAX:
            raise ValueError(
                f"evaluation doit être comprise entre {NOTE_MIN:g} et {NOTE_MAX:g}."
            )
        object.__setattr__(self, "evaluation", float(self.evaluation))

    def est_un_classique(self):
        """Vrai si le film est sorti avant l'an 2000."""
        return self.annee_sortie < ANNEE_LIMITE_CLASSIQUE

    # --- sérialisation -----------------------------------------------------
    def vers_dict(self):
        return asdict(self)

    def vers_json(self):
        return json.dumps(self.vers_dict(), ensure_ascii=False)

    @classmethod
    def depuis_dict(cls, donnees):
        if not isinstance(donnees, dict):
            raise ValueError("Les données d'un film doivent être un dictionnaire.")
        attendus = {champ.name for champ in fields(cls)}
        if set(donnees) != attendus:
            raise ValueError(
                f"Champs attendus : {sorted(attendus)} ; reçus : {sorted(donnees)}."
            )
        return cls(**donnees)

    @classmethod
    def depuis_json(cls, texte):
        return cls.depuis_dict(json.loads(texte))

    # --- ordre naturel : note croissante (puis titre, pour un ordre total) ------
    def _cle_tri(self):
        return (self.evaluation, self.intitule, self.metteur_en_scene, self.annee_sortie)

    def __lt__(self, autre):
        if not isinstance(autre, Film):
            return NotImplemented
        return self._cle_tri() < autre._cle_tri()

    def __le__(self, autre):
        if not isinstance(autre, Film):
            return NotImplemented
        return self._cle_tri() <= autre._cle_tri()

    def __gt__(self, autre):
        if not isinstance(autre, Film):
            return NotImplemented
        return self._cle_tri() > autre._cle_tri()

    def __ge__(self, autre):
        if not isinstance(autre, Film):
            return NotImplemented
        return self._cle_tri() >= autre._cle_tri()


class ListeFavoris:
    """Collection de films favoris, sans doublon, sérialisable en JSON."""

    def __init__(self, films=()):
        self._films = []
        for film in films:
            self.ajouter(film)

    def ajouter(self, film):
        if not isinstance(film, Film):
            raise TypeError("Seuls des objets Film peuvent être ajoutés.")
        if film not in self._films:
            self._films.append(film)

    def retirer(self, film):
        try:
            self._films.remove(film)
        except ValueError:
            raise ValueError("Ce film n'est pas dans les favoris.") from None

    def classement(self):
        """Films triés par note croissante."""
        return sorted(self._films)

    def vers_json(self):
        return json.dumps([f.vers_dict() for f in self._films], ensure_ascii=False)

    @classmethod
    def depuis_json(cls, texte):
        donnees = json.loads(texte)
        if not isinstance(donnees, list):
            raise ValueError("Le JSON des favoris doit être une liste.")
        return cls(Film.depuis_dict(element) for element in donnees)

    def __len__(self):
        return len(self._films)

    def __iter__(self):
        return iter(self._films)

    def __contains__(self, film):
        return film in self._films


if __name__ == "__main__":
    inception = Film("Inception", "Christopher Nolan", 2010, 8.8)
    casablanca = Film("Casablanca", "Michael Curtiz", 1942, 8.5)
    print(inception.vers_json())
    print(casablanca.est_un_classique(), inception.est_un_classique())
    favoris = ListeFavoris([inception, casablanca])
    print(favoris.vers_json())
    print([f.intitule for f in favoris.classement()])