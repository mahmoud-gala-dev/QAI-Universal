@echo off
setlocal
cd /d "%~dp0"
set "PY=%~dp0.qa-intelligence\.venv\Scripts\python.exe"
if not exist "%PY%" (echo Run INSTALL.cmd first. & exit /b 1)
if "%~1"=="" (
  echo Usage: START-QA.cmd .qa-intelligence\runs\RUN-ID
  echo Create a run: "%PY%" .qa-intelligence\scripts\qai.py new
  exit /b 1
)
"%PY%" .qa-intelligence\scripts\qai.py serve "%~1"
