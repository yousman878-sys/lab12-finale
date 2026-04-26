#!/bin/bash

# Startup script for Lab 12 Real Estate Portal

echo ""
echo "===================================="
echo " Lab 12 - Portail Immobilier"
echo " Gestion Semi-Structuree"
echo "===================================="
echo ""

# Check Python
if ! command -v python3 &> /dev/null; then
    echo "ERROR: Python 3 is not installed"
    echo "Please install Python from https://www.python.org/"
    exit 1
fi

echo "[+] Python trouvé"
echo "[+] Vérification des dépendances..."

# Install dependencies
echo "[+] Installation des dépendances..."
python3 -m pip install -r requirements.txt -q

# Run app
echo ""
echo "===================================="
echo "[+] Démarrage du serveur Flask..."
echo "[+] Application accessible à:"
echo "    http://localhost:5002"
echo ""
echo "[+] Appuyez sur Ctrl+C pour arrêter"
echo "===================================="
echo ""

python3 app.py
