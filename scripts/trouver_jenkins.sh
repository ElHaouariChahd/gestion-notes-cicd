#!/bin/bash
# Retrouve le dossier JENKINS_HOME et les noms d'utilisateurs (n'affiche AUCUN mot de passe)
echo "=== Service Jenkins ==="
brew services list 2>/dev/null | grep -i jenkins || echo "(aucun service brew jenkins)"
SVC=$(brew services list 2>/dev/null | awk '/jenkins/{print $1; exit}')

echo; echo "=== Dossiers JENKINS_HOME possibles ==="
CANDIDATS=("$HOME/.jenkins" "/Users/Shared/Jenkins/Home")
PLIST="$(brew --prefix 2>/dev/null)/opt/${SVC:-jenkins-lts}/homebrew.mxcl.${SVC:-jenkins-lts}.plist"
[ -f "$PLIST" ] && grep -A1 -i "JENKINS_HOME" "$PLIST" | grep -o '<string>[^<]*' | sed 's/<string>//' | while read -r d; do echo "  (plist) $d"; done
PROC_HOME=$(ps -ax -o command 2>/dev/null | grep -i '[j]enkins' | grep -o 'JENKINS_HOME=[^ ]*' | head -1 | cut -d= -f2)
[ -n "$PROC_HOME" ] && CANDIDATS+=("$PROC_HOME")
for d in "${CANDIDATS[@]}"; do
  [ -f "$d/config.xml" ] || continue
  echo "  ✔ $d"
  echo "      sécurité activée : $(grep -o '<useSecurity>[^<]*' "$d/config.xml" | cut -d'>' -f2)"
  echo "      royaume          : $(grep -o 'securityRealm class="[^"]*' "$d/config.xml" | cut -d'"' -f2)"
  if [ -f "$d/users/users.xml" ]; then
    echo "      utilisateurs     : $(grep -o '<string>[^<]*</string>' "$d/users/users.xml" | sed 's/<[^>]*>//g' | paste -sd ' ' -)"
  elif [ -d "$d/users" ]; then
    echo "      utilisateurs     : $(ls "$d/users" | sed 's/_[0-9]*$//' | paste -sd ' ' -)"
  else
    echo "      utilisateurs     : aucun dossier users/"
  fi
  [ -f "$d/secrets/initialAdminPassword" ] && echo "      mot de passe initial (utilisateur admin) : cat $d/secrets/initialAdminPassword"
done
echo; echo "=== Port d'écoute ==="
lsof -nP -iTCP -sTCP:LISTEN 2>/dev/null | grep -i java | awk '{print "  java écoute sur", $9}'
