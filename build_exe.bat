@echo off
setlocal
cd /d "%~dp0"

if not exist venv (
    echo Lancez d'abord setup.bat pour installer l'environnement.
    exit /b 1
)

call venv\Scripts\activate.bat

pip show pyinstaller >nul 2>&1
if errorlevel 1 (
    echo Installation de PyInstaller...
    pip install pyinstaller -q
)

if not exist models\qwen2.5-7b-instruct-q4_k_m.gguf (
    echo ATTENTION : le modele IA local est absent de models\. L'exe sera construit sans IA
    echo ^(repli automatique sur le dictionnaire de mots-cles^). Lancez download_model.bat pour l'inclure.
    pause
)

echo === Construction de l'executable Logiciel ATS ===
pyinstaller ^
    --name "LogicielATS" ^
    --onedir ^
    --windowed ^
    --noconfirm ^
    --add-data "frontend;frontend" ^
    --add-data "models;models" ^
    --collect-all llama_cpp ^
    --collect-all webview ^
    desktop_main.py

echo.
echo Termine. L'executable se trouve dans dist\LogicielATS\LogicielATS.exe
pause
