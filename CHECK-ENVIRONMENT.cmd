@echo off
cd /d "%~dp0"
set "PY=%~dp0.qa-intelligence\.venv\Scripts\python.exe"
if not exist "%PY%" (echo Run INSTALL.cmd first. & exit /b 1)
"%PY%" .qa-intelligence\scripts\qai.py check
"%PY%" .qa-intelligence\scripts\browser_check.py
