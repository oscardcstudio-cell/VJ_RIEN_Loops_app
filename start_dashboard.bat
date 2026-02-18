@echo off
echo ============================================================
echo  Demarrage du Dashboard Resolume Video Finder
echo ============================================================
echo.
echo Lancement du serveur...
echo Une fois demarre, ouvre ton navigateur sur: http://localhost:8080
echo.
echo Appuie sur Ctrl+C pour arreter le serveur
echo ============================================================
echo.

cd /d "%~dp0"
python dashboard_server.py

pause
