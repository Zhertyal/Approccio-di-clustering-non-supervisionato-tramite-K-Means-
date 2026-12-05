@echo off
REM ==========================================================
REM Avvia la dashboard con un semplice doppio click
REM ==========================================================

cd /d "%~dp0"

python.exe -m streamlit --version >nul 2>nul
if errorlevel 1 (
    echo.
    echo [ERRORE] Streamlit non e' installato. Per favore installalo con il comando:
    echo          pip install -r requirements.txt
    echo.
    pause
    exit /b 1
)

if not exist "code\dashboard.py" (
    echo.
    echo [ERRORE] Il file "code\dashboard.py" non e' stato trovato. Assicurati di eseguire questo script dalla cartella principale del progetto.
    echo.
    pause
    exit /b 1
)

echo Avvio della dashboard...
echo (per chiuderla, chiudi la finestra del terminale o premi CTRL+C)
echo.

python.exe -m streamlit run code\dashboard.py

pause

