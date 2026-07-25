@echo off
setlocal
cd /d "%~dp0"

if not exist venv (
    echo L'environnement n'est pas encore installe.
    call setup.bat
)

call venv\Scripts\activate.bat

start "" http://127.0.0.1:8000
uvicorn backend.main:app --host 127.0.0.1 --port 8000
