# run.ps1 — démarre l'application avec Waitress
# Usage: exécuter depuis le dossier racine du projet : .\run.ps1
# Assurez-vous que Waitress est installé : pip install waitress

waitress-serve --listen=*:5000 main:app
