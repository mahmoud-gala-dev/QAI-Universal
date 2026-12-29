@echo off
setlocal
set "PY=%CD%\.qa-intelligence\.venv\Scripts\python.exe"
if not exist "%PY%" (echo Install QAI into this project first. & exit /b 1)
"%PY%" "%CD%\.qa-intelligence\scripts\bootstrap_tools.py" --project "%CD%" %*
exit /b %errorlevel%
