"""Tests des routes Flask (client de test, sans serveur réel)."""
import pytest

from app import create_app


@pytest.fixture
def client():
    app = create_app(demo=False)
    app.config["TESTING"] = True
    return app.test_client()


def test_health(client):
    r = client.get("/health")
    assert r.status_code == 200
    assert r.get_json()["status"] == "ok"


def test_page_accueil(client):
    r = client.get("/")
    assert r.status_code == 200
    assert "Gestionnaire de notes" in r.get_data(as_text=True)


def test_api_ajout_et_liste(client):
    r = client.post("/api/notes", json={"etudiant": "Chahd", "matiere": "DevOps", "note": 18, "coefficient": 2})
    assert r.status_code == 201
    assert r.get_json()["id"] == 1
    assert len(client.get("/api/notes").get_json()) == 1


def test_api_ajout_invalide(client):
    r = client.post("/api/notes", json={"etudiant": "Chahd", "matiere": "DevOps", "note": 25})
    assert r.status_code == 400
    assert "error" in r.get_json()


def test_api_suppression(client):
    client.post("/api/notes", json={"etudiant": "A", "matiere": "M", "note": 10})
    assert client.delete("/api/notes/1").status_code == 200
    assert client.delete("/api/notes/1").status_code == 404


def test_api_bilan(client):
    client.post("/api/notes", json={"etudiant": "A", "matiere": "M1", "note": 12, "coefficient": 1})
    client.post("/api/notes", json={"etudiant": "A", "matiere": "M2", "note": 18, "coefficient": 2})
    bilan = client.get("/api/bilan").get_json()
    assert bilan == [{"etudiant": "A", "nb_notes": 2, "moyenne": 16.0,
                      "mention": "Très bien", "valide": True}]


def test_formulaire_ajout_redirige(client):
    r = client.post("/ajouter", data={"etudiant": "A", "matiere": "M", "note": "14"})
    assert r.status_code == 302
    assert len(client.get("/api/notes").get_json()) == 1


def test_formulaire_erreur_affichee(client):
    r = client.post("/ajouter", data={"etudiant": "", "matiere": "M", "note": "14"}, follow_redirects=True)
    assert "obligatoire" in r.get_data(as_text=True)
