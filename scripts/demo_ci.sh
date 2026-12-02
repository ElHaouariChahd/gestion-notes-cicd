#!/bin/bash
# Démonstration de l'intégration continue : chaque "git push" est détecté par Jenkins
# (Poll SCM toutes les ~2 min) et déclenche automatiquement le pipeline.
#   1) commit d'amélioration          -> pipeline VERT  (nouvelle version déployée)
#   2) commit qui introduit un bug     -> pipeline ROUGE (arrêt à l'étape 3 Pytest, rien n'est déployé)
#   3) git revert du bug               -> pipeline VERT
set -e
cd "$(dirname "$0")/.."
ATTENTE=200   # secondes : délai de scrutation (2 min) + durée du build

attendre() {
  echo "⏳ Attente de Jenkins ($ATTENTE s) : Poll SCM va détecter le commit et lancer le pipeline..."
  for ((s=ATTENTE; s>0; s-=10)); do printf "\r   encore %3d s " "$s"; sleep 10; done; echo
}

echo "━━━ 1/3 : commit d'amélioration (logs docker push/pull plus lisibles) ━━━"
git add Jenkinsfile scripts/
git commit -m "CI : docker push/pull en mode silencieux pour des logs lisibles" || true
git push
attendre

echo "━━━ 2/3 : commit qui introduit un BUG (mention « Très bien » à partir de 16 exclu) ━━━"
sed -i '' 's/if moyenne >= 16:/if moyenne > 16:/' notes.py
git diff --stat
git commit -am "Mention Très bien : seuil strictement supérieur à 16 (bug volontaire)"
git push
attendre

echo "━━━ 3/3 : correction du bug avec git revert ━━━"
git revert --no-edit HEAD
git push
attendre

echo
git log --oneline | head -5
echo "✅ Démonstration terminée : regarde les builds dans Jenkins (vert, rouge, vert)."
