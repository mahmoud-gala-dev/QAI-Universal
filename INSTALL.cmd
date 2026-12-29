@echo off
setlocal
where py >nul 2>&1
if errorlevel 1 (python "%~dp0install.py" %*) else (py -3 "%~dp0install.py" %*)
exit /b %errorlevel%
