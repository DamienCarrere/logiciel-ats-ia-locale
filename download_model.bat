@echo off
setlocal
cd /d "%~dp0"

if not exist models mkdir models

set MODEL_FILE=models\qwen2.5-7b-instruct-q4_k_m.gguf
set MODEL_URL=https://huggingface.co/bartowski/Qwen2.5-7B-Instruct-GGUF/resolve/main/Qwen2.5-7B-Instruct-Q4_K_M.gguf

if exist "%MODEL_FILE%" (
    echo Le modele est deja present dans %MODEL_FILE%.
    goto :end
)

echo Telechargement du modele IA local (~4.7 Go)...
curl -L -o "%MODEL_FILE%" "%MODEL_URL%"

if exist "%MODEL_FILE%" (
    echo Modele telecharge avec succes.
) else (
    echo Echec du telechargement. L'application fonctionnera quand meme, en mode degrade
    echo ^(dictionnaire de mots-cles au lieu de l'IA locale^).
)

:end
pause
