"""Exercice 1 : catalogue de livres avec @dataclass(frozen=True, slots=True).

Nécessite Python 3.10 ou plus récent (option `slots=True`).
"""

import json
import math
from dataclasses import asdict, dataclass, fields, replace


def _verifier_texte(valeur, nom_champ):
    if not isinstance(valeur, str):
        raise TypeError(f"{nom_champ} doit être une chaîne de caractères.")
    if not valeur.strip():
        raise ValueError(f"{nom_champ} ne doit pas être vide.")


def _verifier_entier(valeur, nom_champ):
    # bool est une sous-classe de int : on l'exclut explicitement
    if isinstance(valeur, bool) or not isinstance(valeur, int):
        raise TypeError(f"{nom_champ} doit être un entier.")


def _verifier_nombre(valeur, nom_champ):
    if isinstance(valeur, bool) or not isinstance(valeur, (int, float)):
        raise TypeError(f"{nom_champ} doit être un nombre.")
    if not math.isfinite(valeur):
        raise ValueError(f"{nom_champ} doit être un nombre fini.")


@dataclass(frozen=True, slots=True)
class Livre:
    intitule: str
    ecrivain: str
    annee_parution: int
    tarif: float

    def __post_init__(self):
        _verifier_texte(self.intitule, "intitule")
        _verifier_texte(self.ecrivain, "ecrivain")
        _verifier_entier(self.annee_parution, "annee_parution")
        _verifier_nombre(self.tarif, "tarif")
        if self.tarif < 0:
            raise ValueError("tarif ne peut pas être négatif.")
        # Objet figé : on normalise via object.__setattr__ (9 devient 9.0)
        object.__setattr__(self, "tarif", float(self.tarif))

    # --- sérialisation -----------------------------------------------------
    def vers_dict(self):
        return asdict(self)

    def vers_json(self):
        return json.dumps(self.vers_dict(), ensure_ascii=False)

    @classmethod
    def depuis_dict(cls, donnees):
        if not isinstance(donnees, dict):
            raise ValueError("Les données d'un livre doivent être un dictionnaire.")
        attendus = {champ.name for champ in fields(cls)}
        if set(donnees) != attendus:
            raise ValueError(
                f"Champs attendus : {sorted(attendus)} ; reçus : {sorted(donnees)}."
            )
        return cls(**donnees)

    @classmethod
    def depuis_json(cls, texte):
        return cls.depuis_dict(json.loads(texte))

    # --- opération sans modification de l'original -----------------------------
    def appliquer_promo(self, tarif_reduit):
        """Retourne un NOUVEAU livre au tarif indiqué (l'original reste inchangé)."""
        return replace(self, tarif=tarif_reduit)

    # --- ordre naturel : tarif croissant (puis titre, pour un ordre total) ------
    def _cle_tri(self):
        return (self.tarif, self.intitule, self.ecrivain, self.annee_parution)

    def __lt__(self, autre):
        if not isinstance(autre, Livre):
            return NotImplemented
        return self._cle_tri() < autre._cle_tri()

    def __le__(self, autre):
        if not isinstance(autre, Livre):
            return NotImplemented
        return self._cle_tri() <= autre._cle_tri()

    def __gt__(self, autre):
        if not isinstance(autre, Livre):
            return NotImplemented
        return self._cle_tri() > autre._cle_tri()

    def __ge__(self, autre):
        if not isinstance(autre, Livre):
            return NotImplemented
        return self._cle_tri() >= autre._cle_tri()


if __name__ == "__main__":
    ouvrage = Livre("1984", "George Orwell", 1949, 9.90)
    print(ouvrage.vers_json())
    solde = ouvrage.appliquer_promo(6.5)
    print(solde, ouvrage.tarif)
    print(Livre.depuis_json(ouvrage.vers_json()) == ouvrage)