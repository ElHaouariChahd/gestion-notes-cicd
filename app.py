"""
Projet 2 - Gestionnaire de notes (application Flask)
Déployée automatiquement par un pipeline Jenkins + Docker.
"""
import os

from flask import Flask, jsonify, redirect, render_template, request, url_for

from notes import CarnetDeNotes, ValidationError

APP_VERSION = os.getenv("APP_VERSION", "dev")

DONNEES_DEMO = [
    {"etudiant": "Chahd", "matiere": "DevOps", "note": 17, "coefficient": 2},
    {"etudiant": "Chahd", "matiere": "Big Data", "note": 15.5, "coefficient": 1.5},
    {"etudiant": "Yassine", "matiere": "DevOps", "note": 13, "coefficient": 2},
    {"etudiant": "Yassine", "matiere": "Big Data", "note": 11, "coefficient": 1.5},
    {"etudiant": "Salma", "matiere": "DevOps", "note": 9, "coefficient": 2},
    {"etudiant": "Salma", "matiere": "Big Data", "note": 8.5, "coefficient": 1.5},
]


def create_app(demo: bool = True) -> Flask:
    app = Flask(__name__)
    app.json.ensure_ascii = False
    carnet = CarnetDeNotes()
    if demo:
        for d in DONNEES_DEMO:
            carnet.ajouter(d)
    app.config["CARNET"] = carnet

    # ------------------------------------------------------------ Pages
    @app.get("/")
    def index():
        return render_template("index.html", notes=carnet.lister(),
                               bilan=carnet.bilan(), version=APP_VERSION,
                               erreur=request.args.get("erreur"))

    @app.post("/ajouter")
    def ajouter_formulaire():
        try:
            carnet.ajouter(request.form.to_dict())
        except ValidationError as exc:
            return redirect(url_for("index", erreur=str(exc)))
        return redirect(url_for("index"))

    @app.post("/supprimer/<int:note_id>")
    def supprimer_formulaire(note_id):
        carnet.supprimer(note_id)
        return redirect(url_for("index"))

    # ------------------------------------------------------------ API
    @app.get("/health")
    def health():
        return jsonify(status="ok", app="gestion-notes", version=APP_VERSION)

    @app.get("/api/notes")
    def api_lister():
        return jsonify([n.to_dict() for n in carnet.lister()])

    @app.post("/api/notes")
    def api_ajouter():
        try:
            note = carnet.ajouter(request.get_json(silent=True))
        except ValidationError as exc:
            return jsonify(error=str(exc)), 400
        return jsonify(note.to_dict()), 201

    @app.delete("/api/notes/<int:note_id>")
    def api_supprimer(note_id):
        if not carnet.supprimer(note_id):
            return jsonify(error="Note introuvable"), 404
        return jsonify(message=f"Note {note_id} supprimée")

    @app.get("/api/bilan")
    def api_bilan():
        return jsonify(carnet.bilan())

    return app


app = create_app()

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
