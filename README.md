# Projet 2 — Pipeline CI/CD avec Jenkins et Docker

**Application : Gestionnaire de notes** (Flask). Elle permet d'ajouter et de supprimer des notes d'étudiants. Elle calcule la **moyenne pondérée par coefficient**, la **mention** et la **décision** (validé si la moyenne est ≥ 10).

Réalisé par : **Chahd El Haouari**, ENSA Fès, filière ILIA

---

## 1. Vue d'ensemble du pipeline

```
 git push ──► GitHub ──(Poll SCM ~2 min)──► Jenkins (macOS)
                                              │
  ┌───────────────────────────────────────────┴─────────────────────────────────────────┐
  │ 1 Checkout │ 2 Install │ 3 Pytest │ 4 Build │ 5 Push │ 6 Pull │ 7 Deploy │ 8 Vérif. │
  └─────────────────────────────────────────────────────────────────────────────────────┘
                                       │          │        ▲          │
                                       ▼          ▼        │          ▼
                         image chahd2005/gestion-notes:<BUILD>   conteneur gestion-notes
                                     Docker Hub ───────────┘      http://localhost:5050
```

| # | Étape | Ce qui est fait | En cas d'échec |
|---|---|---|---|
| 1 | Checkout GitHub | `checkout scm` récupère le dernier commit | arrêt |
| 2 | Installer les dépendances | venv Python + `pip install -r requirements-dev.txt` | arrêt |
| 3 | Tests unitaires | `pytest`, rapport JUnit publié dans Jenkins et couverture du code | **le pipeline s'arrête : rien n'est construit ni déployé** |
| 4 | Build image | `docker build`, taguée `:<BUILD_NUMBER>` et `:latest` → **artefact** | arrêt |
| 5 | Publier | `docker login` (credentials Jenkins) puis `docker push` sur Docker Hub | arrêt |
| 6 | Récupérer | suppression de l'image locale puis `docker pull` depuis Docker Hub | arrêt |
| 7 | Déployer | `docker rm -f` de l'ancien conteneur puis `docker run -d -p 5050:5000` | arrêt et affichage des logs |
| 8 | Vérifier | `curl /health` (avec plusieurs essais), contrôle de la **version déployée = numéro de build**, page d'accueil et API | build en échec |

> Le numéro de build Jenkins est injecté dans l'image (`--build-arg APP_VERSION`). On le voit dans l'application (badge « version N ») et dans `/health`. La vérification automatique prouve ainsi que c'est **la nouvelle version** qui tourne.

## 2. Arborescence

```
projet2-jenkins/
├── app.py               # routes Flask (pages + API REST)
├── notes.py             # logique métier : validation, moyenne pondérée, mention
├── templates/index.html # interface web
├── static/style.css
├── tests/
│   ├── test_notes.py    # tests unitaires de la logique métier
│   └── test_app.py      # tests des routes avec le client de test Flask
├── requirements.txt     # dépendances de l'application
├── requirements-dev.txt # + pytest, pytest-cov
├── pytest.ini
├── Dockerfile           # image de production (gunicorn, utilisateur non-root, healthcheck)
├── .dockerignore
└── Jenkinsfile          # pipeline déclaratif en 8 étapes
```

## 3. Application

| Route | Méthode | Rôle |
|---|---|---|
| `/` | GET | Interface web |
| `/health` | GET | `{"status":"ok","version":"<build>"}` |
| `/api/notes` | GET / POST | Lister / ajouter une note (`etudiant`, `matiere`, `note`, `coefficient`) |
| `/api/notes/<id>` | DELETE | Supprimer une note |
| `/api/bilan` | GET | Moyenne pondérée, mention et décision par étudiant |

Lancer en local sans Docker :
```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements-dev.txt
pytest                      # 30 tests
python app.py               # http://localhost:5000
```

## 4. Tests unitaires (Pytest)

**30 tests** répartis en deux fichiers, avec **96 %** de couverture du code :
- `test_notes.py` : moyenne simple et pondérée, liste vide, mentions avec les cas limites (16 ; 15,99 ; 10 ; 9,99), validation des entrées (champs vides, note hors de [0, 20], coefficient nul, virgule décimale), ajout, suppression et tri du bilan.
- `test_app.py` : `/health`, page d'accueil, API d'ajout, de liste, de suppression (404 si la note n'existe pas), données invalides (400), bilan, formulaire HTML et message d'erreur.

## 5. Configuration de Jenkins (macOS, Jenkins installé avec Homebrew)

Prérequis sur la machine : Docker Desktop démarré, `python3` et `git`.

1. **Plugins** (Gérer Jenkins → Plugins) : *Pipeline*, *Git*, *Credentials Binding*, *JUnit*. Ils font partie des plugins suggérés.
2. **Token Docker Hub** : hub.docker.com → Account settings → Personal access tokens → *Read & Write*.
3. **Credentials Jenkins** : Gérer Jenkins → Credentials → (global) → *Add Credentials*
   - Kind : *Username with password*
   - Username : `chahd2005`, Password : *le token Docker Hub*
   - **ID : `dockerhub-creds`**
4. **Créer le job** : Nouvel item → `gestion-notes-cicd` → *Pipeline*
   - Build Triggers : *Scrutation de l'outil de gestion de version* (Poll SCM). Elle est aussi définie dans le Jenkinsfile.
   - Pipeline : *Pipeline script from SCM* → Git → URL du dépôt GitHub → branche `*/main` → Script Path `Jenkinsfile`
5. **Lancer le build** avec *Lancer un build*. Ensuite, chaque `git push` déclenche le pipeline automatiquement.

> Jenkins écoute sur le port 8080, comme le frontend du Projet 1. Il ne faut pas les faire tourner en même temps : `brew services stop jenkins-lts` pendant les tests du Projet 1.

## 6. Déroulement et captures

### Code versionné sur GitHub
![GitHub](captures/01-github-repo.png)

### Configuration du job et des credentials
![Credentials](captures/02-jenkins-credentials.png)
![Job](captures/03-jenkins-job-config.png)

### Exécution du pipeline (Stage View)
![Stage view](captures/04-pipeline-stages.png)

### Logs : tests Pytest et couverture
![Pytest](captures/05-console-pytest.png)
![Test Result](captures/06-jenkins-test-result.png)

### Build, push et pull de l'image
![Build push](captures/07-console-build-push.png)
![Docker Hub](captures/08-dockerhub-repo.png)

### Déploiement et vérification automatique
![Vérification](captures/09-console-verification.png)
![Application](captures/10-app-deployee.png)

### Pipeline en échec si un test échoue
Quand on pousse un commit qui casse un test, le pipeline s'arrête à l'étape 3. L'image n'est ni construite ni publiée, et la version déjà en production continue de tourner.
![Échec](captures/11-pipeline-echec-test.png)

## 7. Commandes utiles
```bash
docker ps --filter name=gestion-notes
docker logs gestion-notes
curl http://localhost:5050/health
docker pull chahd2005/gestion-notes:latest
```
