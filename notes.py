"""
Logique métier du gestionnaire de notes (fonctions pures, faciles à tester).
"""
from __future__ import annotations

from dataclasses import dataclass, asdict
from itertools import count


class ValidationError(ValueError):
    """Donnée invalide envoyée par l'utilisateur."""


@dataclass
class Note:
    id: int
    etudiant: str
    matiere: str
    note: float
    coefficient: float = 1.0

    def to_dict(self) -> dict:
        return asdict(self)


def valider_note(data: dict) -> dict:
    """Vérifie et normalise une note reçue (formulaire ou JSON)."""
    if not isinstance(data, dict):
        raise ValidationError("Données invalides")

    etudiant = str(data.get("etudiant", "")).strip()
    matiere = str(data.get("matiere", "")).strip()
    if not etudiant:
        raise ValidationError("Le nom de l'étudiant est obligatoire")
    if not matiere:
        raise ValidationError("La matière est obligatoire")

    try:
        note = float(str(data.get("note", "")).replace(",", "."))
    except ValueError:
        raise ValidationError("La note doit être un nombre") from None
    if not 0 <= note <= 20:
        raise ValidationError("La note doit être comprise entre 0 et 20")

    coef_brut = data.get("coefficient", 1)
    try:
        coefficient = float(str(coef_brut if coef_brut not in ("", None) else 1).replace(",", "."))
    except ValueError:
        raise ValidationError("Le coefficient doit être un nombre") from None
    if coefficient <= 0:
        raise ValidationError("Le coefficient doit être strictement positif")

    return {"etudiant": etudiant, "matiere": matiere,
            "note": round(note, 2), "coefficient": coefficient}


def moyenne_ponderee(notes: list[Note]) -> float | None:
    """Moyenne pondérée par les coefficients, arrondie à 2 décimales."""
    total_coef = sum(n.coefficient for n in notes)
    if not notes or total_coef == 0:
        return None
    return round(sum(n.note * n.coefficient for n in notes) / total_coef, 2)


def mention(moyenne: float | None) -> str:
    """Mention correspondant à une moyenne sur 20."""
    if moyenne is None:
        return "—"
    if moyenne >= 16:
        return "Très bien"
    if moyenne >= 14:
        return "Bien"
    if moyenne >= 12:
        return "Assez bien"
    if moyenne >= 10:
        return "Passable"
    return "Ajourné"


class CarnetDeNotes:
    """Stockage en mémoire des notes."""

    def __init__(self):
        self._notes: dict[int, Note] = {}
        self._ids = count(1)

    def ajouter(self, data: dict) -> Note:
        propre = valider_note(data)
        note = Note(id=next(self._ids), **propre)
        self._notes[note.id] = note
        return note

    def supprimer(self, note_id: int) -> bool:
        return self._notes.pop(note_id, None) is not None

    def lister(self) -> list[Note]:
        return list(self._notes.values())

    def bilan(self) -> list[dict]:
        """Moyenne, mention et décision par étudiant, triés par moyenne."""
        par_etudiant: dict[str, list[Note]] = {}
        for n in self._notes.values():
            par_etudiant.setdefault(n.etudiant, []).append(n)
        resultat = []
        for etudiant, notes in par_etudiant.items():
            moy = moyenne_ponderee(notes)
            resultat.append({
                "etudiant": etudiant,
                "nb_notes": len(notes),
                "moyenne": moy,
                "mention": mention(moy),
                "valide": moy is not None and moy >= 10,
            })
        return sorted(resultat, key=lambda r: r["moyenne"] or 0, reverse=True)
