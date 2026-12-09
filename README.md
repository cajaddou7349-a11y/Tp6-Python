# TP Dataclasses : Livre et Film

Deux exercices pour maîtriser `@dataclass` : classes d'enregistrement immuables (`frozen=True`), optimisées en mémoire (`slots=True`), comparables, validées et sérialisables en JSON.

## Contenu

| Fichier | Description |
|---|---|
| `livre.py` | Exercice 1 : dataclass `Livre` (promo, JSON, tri par prix) |
| `test_livre.py` | Tests de l'exercice 1 |
| `film.py` | Exercice 2 : dataclass `Film` et collection `ListeFavoris` |
| `test_film.py` | Tests de l'exercice 2 |

## Prérequis

- **Python 3.10 ou plus récent** : l'option `slots=True` de `@dataclass` n'existe pas avant.
- Aucune bibliothèque externe.

## Exécution

```bash
python livre.py
python film.py
```

## Tests

Tous les tests (55) :

```bash
python -m unittest -v
```

Un seul fichier :

```bash
python -m unittest -v test_livre
python -m unittest -v test_film
```

## Exercice 1 : Livre

```python
@dataclass(frozen=True, slots=True)
class Livre:
    intitule: str
    ecrivain: str
    annee_parution: int
    tarif: float
```

| Élément | Rôle |
|---|---|
| `vers_json()` / `vers_dict()` | Sérialisation via `asdict`, accents conservés (`ensure_ascii=False`) |
| `depuis_json(texte)` / `depuis_dict(dict)` | Reconstitution d'un `Livre` ; refuse les champs manquants ou en trop |
| `appliquer_promo(tarif_reduit)` | Retourne un **nouveau** livre (via `dataclasses.replace`), l'original reste inchangé |
| Opérateurs `<`, `<=`, `>`, `>=` | Ordre naturel : tarif croissant |

Sortie de `vers_json()` pour `Livre("1984", "George Orwell", 1949, 9.90)` :

```json
{"intitule": "1984", "ecrivain": "George Orwell", "annee_parution": 1949, "tarif": 9.9}
```

## Exercice 2 : Film

```python
@dataclass(frozen=True, slots=True)
class Film:
    intitule: str
    metteur_en_scene: str
    annee_sortie: int
    evaluation: float   # de 0 à 10
```

| Élément | Rôle |
|---|---|
| `est_un_classique()` | Vrai si l'année de sortie est strictement inférieure à 2000 |
| `vers_json()` / `depuis_json()` | Sérialisation et chargement d'un film |
| Opérateurs `<`, `<=`, `>`, `>=` | Ordre naturel : note croissante |
| `ListeFavoris` | `ajouter`, `retirer`, `classement`, `vers_json`, `depuis_json`, plus `len`, `in` et l'itération ; pas de doublon |

## Choix de conception

- **Validation dans `__post_init__`** : types (`TypeError`) et valeurs (`ValueError`) sont contrôlés dès la création. Les booléens sont refusés comme entiers ou nombres (`True` est un `int` en Python), de même que `nan` et `inf`. La note d'un film doit être entre 0 et 10 inclus.
- **Normalisation en `float`** : un tarif ou une note entière (`9`) devient `9.0`. Comme l'objet est figé, cela passe par `object.__setattr__` dans `__post_init__`.
- **Ordre naturel** : `order=True` comparerait d'abord le premier champ (le titre). Les opérateurs sont donc écrits à la main pour trier par tarif (livres) ou par note (films). À valeur égale, le titre puis les autres champs départagent, ce qui donne un ordre total cohérent avec `==`.
- **Hachage** : `frozen=True` avec `eq=True` rend les objets hachables ; on peut les mettre dans un `set` ou s'en servir comme clés de dictionnaire.
- **Clés JSON** : elles suivent les noms de champs renommés (`intitule`, `ecrivain`...), pas ceux de l'énoncé (`titre`, `auteur`...).

## dataclass ou namedtuple ?

| | `@dataclass(frozen=True, slots=True)` | `namedtuple` |
|---|---|---|
| Immuable | Oui (`frozen=True`) | Oui, toujours |
| Mémoire | Faible (`slots=True`) | Faible |
| Validation à la création | Oui (`__post_init__`) | Non |
| Méthodes personnalisées | Naturelles, dans la classe | Possibles via une sous-classe |
| Valeurs par défaut | Oui | Oui (`defaults=`) |
| Comparaison | Par champs, sur le même type | Comme un tuple, par position (peut égaler un tuple ordinaire) |
| Dépaquetage et indexation (`a, b = x`, `x[0]`) | Non | Oui |
| Conversion en dictionnaire | `asdict()` | `_asdict()` |

Pour un objet métier avec des règles de validation, `@dataclass` est plus adapté ; `namedtuple` convient pour un simple enregistrement léger qu'on veut dépaqueter comme un tuple.

## Correspondance des noms avec l'énoncé

Les noms de classes (`Livre`, `Film`) sont ceux de l'énoncé. Le reste est renommé.

| Énoncé | Solution |
|---|---|
| `titre` | `intitule` |
| `auteur` | `ecrivain` |
| `annee` (livre) | `annee_parution` |
| `prix` | `tarif` |
| `to_json()` | `vers_json()` |
| `promo(prix_reduit)` | `appliquer_promo(tarif_reduit)` |
| chargement depuis JSON | `depuis_json(texte)` |
| `realisateur` | `metteur_en_scene` |
| `annee` (film) | `annee_sortie` |
| `note` | `evaluation` |
| `est_classique()` | `est_un_classique()` |
| `from_json(str)` | `depuis_json(texte)` |
| liste de favoris | `ListeFavoris` |

## Structure du projet

```
.
├── README.md
├── livre.py
├── test_livre.py
├── film.py
└── test_film.py
```
