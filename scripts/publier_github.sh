#!/bin/bash
# Versionne le Projet 2 avec Git et le publie sur GitHub (ElHaouariChahd/gestion-notes-cicd)
set -e
cd "$(dirname "$0")/.."
REPO="ElHaouariChahd/gestion-notes-cicd"
URL="https://github.com/$REPO.git"

# 1. Dépôt Git local
if [ ! -d .git ]; then
  git init -q -b main
  echo "✔ dépôt Git initialisé (branche main)"
fi
[ -z "$(git config user.name)" ]  && git config user.name  "Chahd El Haouari"
[ -z "$(git config user.email)" ] && git config user.email "elhaouari.chahd2022@gmail.com"

git add .
git diff --cached --quiet || git commit -q -m "Gestionnaire de notes : app Flask, tests Pytest, Dockerfile et Jenkinsfile"
git log --oneline | head -3

# 2. Dépôt GitHub
if command -v gh >/dev/null 2>&1 && gh auth status >/dev/null 2>&1; then
  if ! gh repo view "$REPO" >/dev/null 2>&1; then
    gh repo create "$REPO" --public \
      --description "Projet DevOps ENSA Fès - Pipeline CI/CD Jenkins + Docker (Flask, Pytest, Docker Hub)"
  fi
else
  echo
  echo "ℹ️  La commande gh n'est pas disponible/connectée."
  echo "   → Crée le dépôt PUBLIC vide « gestion-notes-cicd » sur https://github.com/new"
  echo "     (sans README ni .gitignore), puis appuie sur Entrée."
  read -r
fi

git remote get-url origin >/dev/null 2>&1 || git remote add origin "$URL"
git push -u origin main
echo
echo "✅ Code publié : https://github.com/$REPO"
