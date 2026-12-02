// =====================================================================
//  Projet 2 - Pipeline CI/CD : Flask + Pytest + Docker + Docker Hub
//  GitHub ─► Install ─► Tests ─► Build image ─► Push ─► Pull ─► Deploy ─► Vérification
// =====================================================================
pipeline {
    agent any

    options {
        skipDefaultCheckout(true)              // le checkout est fait dans l'étape 1
        buildDiscarder(logRotator(numToKeepStr: '10'))
        timeout(time: 20, unit: 'MINUTES')
        disableConcurrentBuilds()
    }

    triggers {
        pollSCM('H/2 * * * *')                 // vérifie GitHub toutes les ~2 minutes
    }

    environment {
        // Jenkins installé avec Homebrew sur macOS : ajout des chemins de docker/python
        PATH           = "${env.HOME}/.docker/bin:/usr/local/bin:/opt/homebrew/bin:/Applications/Docker.app/Contents/Resources/bin:${env.PATH}"
        DOCKERHUB_USER = 'chahd2005'
        IMAGE_NAME     = "${DOCKERHUB_USER}/gestion-notes"
        IMAGE_TAG      = "${BUILD_NUMBER}"
        CONTAINER_NAME = 'gestion-notes'
        APP_PORT       = '5050'                // 5000 est réservé par AirPlay sur macOS
    }

    stages {
        stage('1. Checkout GitHub') {
            steps {
                checkout scm
                sh 'git log -1 --pretty=format:"Commit %h - %s (%an)"'
            }
        }

        stage('2. Installer les dépendances') {
            steps {
                sh '''
                    python3 --version
                    python3 -m venv .venv
                    . .venv/bin/activate
                    pip install --quiet --upgrade pip
                    pip install --quiet -r requirements-dev.txt
                    pip list | grep -Ei "flask|pytest|gunicorn"
                '''
            }
        }

        stage('3. Tests unitaires (Pytest)') {
            steps {
                sh '''
                    . .venv/bin/activate
                    mkdir -p reports
                    pytest --junitxml=reports/junit.xml --cov=app --cov=notes --cov-report=term-missing
                '''
            }
            post {
                always { junit 'reports/junit.xml' }   // onglet "Test Result" dans Jenkins
            }
        }

        stage('4. Build image Docker (artefact)') {
            steps {
                sh '''
                    docker build --build-arg APP_VERSION=${IMAGE_TAG} \
                        -t ${IMAGE_NAME}:${IMAGE_TAG} \
                        -t ${IMAGE_NAME}:latest .
                    docker image ls ${IMAGE_NAME}
                '''
            }
        }

        stage('5. Publier sur Docker Hub') {
            steps {
                withCredentials([usernamePassword(credentialsId: 'dockerhub-creds',
                                                  usernameVariable: 'DH_USER',
                                                  passwordVariable: 'DH_TOKEN')]) {
                    sh '''
                        # Configuration Docker propre au build (évite le trousseau macOS)
                        export DOCKER_CONFIG="$WORKSPACE/.docker"
                        mkdir -p "$DOCKER_CONFIG" && echo '{}' > "$DOCKER_CONFIG/config.json"
                        echo "$DH_TOKEN" | docker login -u "$DH_USER" --password-stdin
                        docker push -q ${IMAGE_NAME}:${IMAGE_TAG}
                        docker push -q ${IMAGE_NAME}:latest
                        docker logout
                    '''
                }
            }
        }

        stage('6. Récupérer l\'image depuis Docker Hub') {
            steps {
                sh '''
                    # On supprime la copie locale pour prouver que l'image vient bien de Docker Hub
                    docker rm -f ${CONTAINER_NAME} 2>/dev/null || true
                    docker rmi ${IMAGE_NAME}:${IMAGE_TAG} ${IMAGE_NAME}:latest 2>/dev/null || true
                    export DOCKER_CONFIG="$WORKSPACE/.docker"
                    docker pull -q ${IMAGE_NAME}:${IMAGE_TAG}
                    docker image inspect ${IMAGE_NAME}:${IMAGE_TAG} --format 'Image {{index .RepoDigests 0}}'
                '''
            }
        }

        stage('7. Déployer le conteneur') {
            steps {
                sh '''
                    docker rm -f ${CONTAINER_NAME} 2>/dev/null || true
                    docker run -d --name ${CONTAINER_NAME} \
                        -p ${APP_PORT}:5000 \
                        --restart unless-stopped \
                        ${IMAGE_NAME}:${IMAGE_TAG}
                    docker ps --filter name=${CONTAINER_NAME}
                '''
            }
        }

        stage('8. Vérification automatique') {
            steps {
                sh '''
                    URL=http://localhost:${APP_PORT}
                    for i in $(seq 1 20); do
                        if curl -fsS $URL/health -o health.json; then break; fi
                        echo "Attente du démarrage ($i/20)..." ; sleep 2
                    done
                    echo "Réponse /health :" && cat health.json && echo
                    python3 - <<EOF
import json
d = json.load(open("health.json"))
assert d["status"] == "ok", d
assert d["version"] == "${IMAGE_TAG}", f"Mauvaise version déployée : {d}"
print("OK : version ${IMAGE_TAG} en ligne")
EOF
                    curl -fsS $URL/ | grep -q "Gestionnaire de notes" && echo "OK : page d'accueil"
                    curl -fsS -o /dev/null -w "OK : GET /api/bilan -> HTTP %{http_code}\\n" $URL/api/bilan
                '''
            }
        }
    }

    post {
        success {
            echo "✅ Déploiement réussi : http://localhost:${APP_PORT}  (image ${IMAGE_NAME}:${IMAGE_TAG})"
        }
        failure {
            echo '❌ Le pipeline a échoué.'
            sh 'docker logs --tail 50 ${CONTAINER_NAME} 2>/dev/null || true'
        }
        always {
            sh 'rm -rf .docker health.json'
            sh 'docker image prune -f >/dev/null 2>&1 || true'
        }
    }
}
