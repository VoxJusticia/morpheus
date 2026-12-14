@echo off
rem Lance l'interface graphique (Silicast : moule de manchon, OpenCascade)
cd /d "%~dp0"
if not exist ".venv\Scripts\pythonw.exe" (
    echo Environnement Python introuvable : creer .venv puis installer requirements.txt
    pause
    exit /b 1
)
start "" ".venv\Scripts\pythonw.exe" -m silicast %*
