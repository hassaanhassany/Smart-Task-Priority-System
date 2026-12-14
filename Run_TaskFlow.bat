@echo off
cd /d "%~dp0"
where py >nul 2>nul
if errorlevel 1 (set "PY=python") else (set "PY=py -3")
%PY% -m pip show customtkinter >nul 2>nul
if errorlevel 1 %PY% -m pip install -r requirements.txt
%PY% app.py
if errorlevel 1 pause
