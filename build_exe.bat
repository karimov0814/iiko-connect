@echo off
chcp 65001 >nul
cd /d "%~dp0"
echo iiko Connect: Windows .exe yig'ish
where py >nul 2>nul && (set PY=py -3) || (set PY=python)
%PY% -m venv .build-venv || goto :err
.build-venv\Scripts\python -m pip install -r requirements.txt pyinstaller==6.22.3 || goto :err
.build-venv\Scripts\python -m unittest discover -s tests || goto :err
.build-venv\Scripts\python -m PyInstaller --noconfirm --clean --onefile --windowed --name iiko_connect --add-data "web;web" server.py || goto :err
echo.
echo Tayyor: dist\iiko_connect.exe
pause
exit /b 0
:err
echo.
echo Xato yuz berdi. Yuqoridagi xabarni tekshiring.
pause
exit /b 1
