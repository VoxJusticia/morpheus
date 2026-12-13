@echo off
rem Lance l'interface graphique (Morpheus : moule de manchon, OpenCascade)
cd /d "%~dp0"
if not exist ".venv\Scripts\pythonw.exe" (
    echo Environnement Python introuvable : creer .venv puis installer requirements.txt
    pause
    exit /b 1
)
rem Morpheus.exe : lanceur au nom de l'appli (cree par "python -m morpheus.raccourci"), sinon pythonw
if exist ".venv\Scripts\Morpheus.exe" (
    start "" ".venv\Scripts\Morpheus.exe" -m morpheus %*
) else (
    start "" ".venv\Scripts\pythonw.exe" -m morpheus %*
)
