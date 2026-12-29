@echo off
powershell -NoProfile -File "%~dp0PUBLISH-TO-GITHUB.ps1" %*
exit /b %errorlevel%
