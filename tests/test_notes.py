"""Tests unitaires de la logique métier (notes.py)."""
import pytest

from notes import CarnetDeNotes, Note, ValidationError, mention, moyenne_ponderee, valider_note


# ---------------------------------------------------------------- moyenne
def test_moyenne_simple():
    notes = [Note(1, "A", "M1", 10), Note(2, "A", "M2", 14)]
    assert moyenne_ponderee(notes) == 12


def test_moyenne_ponderee_par_coefficients():
    notes = [Note(1, "A", "M1", 18, coefficient=3), Note(2, "A", "M2", 10, coefficient=1)]
    assert moyenne_ponderee(notes) == 16  # (54 + 10) / 4


def test_moyenne_liste_vide():
    assert moyenne_ponderee([]) is None


# ---------------------------------------------------------------- mention
@pytest.mark.parametrize("moy, attendu", [
    (19, "Très bien"), (16, "Très bien"),
    (15.99, "Bien"), (14, "Bien"),
    (12, "Assez bien"),
    (10, "Passable"),
    (9.99, "Ajourné"), (0, "Ajourné"),
    (None, "—"),
])
def test_mention(moy, attendu):
    assert mention(moy) == attendu


# ---------------------------------------------------------------- validation
def test_validation_ok_et_normalisation():
    d = valider_note({"etudiant": "  Chahd ", "matiere": "DevOps", "note": "15,5", "coefficient": ""})
    assert d == {"etudiant": "Chahd", "matiere": "DevOps", "note": 15.5, "coefficient": 1.0}


@pytest.mark.parametrize("data, message", [
    ({"matiere": "M", "note": 10}, "étudiant"),
    ({"etudiant": "A", "note": 10}, "matière"),
    ({"etudiant": "A", "matiere": "M", "note": "abc"}, "nombre"),
    ({"etudiant": "A", "matiere": "M", "note": 21}, "entre 0 et 20"),
    ({"etudiant": "A", "matiere": "M", "note": -1}, "entre 0 et 20"),
    ({"etudiant": "A", "matiere": "M", "note": 10, "coefficient": 0}, "positif"),
    (None, "invalides"),
])
def test_validation_erreurs(data, message):
    with pytest.raises(ValidationError, match=message):
        valider_note(data)


# ---------------------------------------------------------------- carnet
def test_carnet_ajout_suppression():
    c = CarnetDeNotes()
    n = c.ajouter({"etudiant": "A", "matiere": "M", "note": 12})
    assert n.id == 1 and len(c.lister()) == 1
    assert c.supprimer(1) is True
    assert c.supprimer(1) is False
    assert c.lister() == []


def test_carnet_bilan_trie_et_decision():
    c = CarnetDeNotes()
    c.ajouter({"etudiant": "Faible", "matiere": "M", "note": 8})
    c.ajouter({"etudiant": "Fort", "matiere": "M", "note": 17})
    bilan = c.bilan()
    assert [b["etudiant"] for b in bilan] == ["Fort", "Faible"]
    assert bilan[0]["valide"] is True and bilan[0]["mention"] == "Très bien"
    assert bilan[1]["valide"] is False and bilan[1]["mention"] == "Ajourné"
