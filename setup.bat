@echo off
setlocal
cd /d "%~dp0"

echo === Installation du Logiciel ATS ===

if not exist venv (
    echo Creation de l'environnement virtuel...
    python -m venv venv
)

call venv\Scripts\activate.bat

echo Installation des dependances...
pip install --upgrade pip >nul
pip install -r requirements.txt

echo.
echo Installation terminee. Lancez start.bat pour demarrer l'application.
pause
