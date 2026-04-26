@echo off
REM Startup script for Lab 12 Real Estate Portal

echo.
echo ====================================
echo  Lab 12 - Portail Immobilier
echo  Gestion Semi-Structuree
echo ====================================
echo.

REM Check Python
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python is not installed
    echo Please install Python from https://www.python.org/
    pause
    exit /b 1
)

echo [+] Python trouvé
echo [+] Vérification des dépendances...

REM Install dependencies
echo [+] Installation des dépendances...
python -m pip install -r requirements.txt -q

REM Run app
echo.
echo ====================================
echo [+] Démarrage du serveur Flask...
echo [+] Application accessible à:
echo    http://localhost:5002
echo.
echo [+] Appuyez sur Ctrl+C pour arrêter
echo ====================================
echo.

python app.py

pause
